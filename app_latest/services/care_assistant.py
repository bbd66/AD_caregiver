import re
from datetime import datetime, timedelta
from typing import Any, Dict, List, Sequence, Tuple

from db.care_store import CareStore, care_store
from schemas.care import (
    CareRecordDraft,
    CareRecordDraftRequest,
    Citation,
    CompanionChatRequest,
    CompanionChatResponse,
    KnowledgeAnswerResponse,
    KnowledgeQuestionRequest,
    SummaryRequest,
    SummaryResponse,
)
from services.deepseek import DeepseekService, deepseek_service


DISCLAIMER = "本助手只整理照护信息，不提供诊断、开药或替代医生的判断。"


class CareAssistantService:
    def __init__(self, store: CareStore = care_store, llm: DeepseekService = deepseek_service):
        self.store = store
        self.llm = llm

    async def draft_record(self, request: CareRecordDraftRequest) -> CareRecordDraft:
        reference_time = request.reference_time or datetime.now().astimezone()
        schema_description = """
请只返回 JSON 对象，字段必须完整：
{
  "occurred_at": "ISO 8601 日期时间。无法判断时使用 reference_time",
  "events": [{"category":"进食/饮水/睡眠/活动/情绪/就医/其他","description":"客观事实","occurred_at":"ISO 8601 或 null"}],
  "observations": [{"label":"观察项","value":"观察值"}],
  "tasks": [{"title":"可执行待办","due_at":"ISO 8601 或 null","assignee":null,"priority":"低/中/高"}],
  "handoff_note": "给下一位照护者的简短交接说明",
  "safety_flags": ["需要人工关注的风险提示，但不得诊断"],
  "confidence": 0.0
}
规则：
1. 区分已发生事实、否定事实和未来待办，不得把“没有跌倒”写成“发生跌倒”。
2. “已经完成/已经吃过”不得再次生成待办。
3. 不推断疾病，不给用药剂量，不编造未提及信息。
4. confidence 取 0 到 1。日期不明确时降低置信度。
""".strip()
        result = await self.llm.complete_json(
            [
                {
                    "role": "system",
                    "content": "你是照护记录整理器。你的输出供照护者人工确认，不能替代医生。\n" + schema_description,
                },
                {
                    "role": "user",
                    "content": (
                        f"reference_time={reference_time.isoformat()}\n"
                        f"care_recipient={request.care_recipient}\n"
                        f"raw_text={request.raw_text}"
                    ),
                },
            ]
        )
        result.update(
            {
                "user_id": request.user_id,
                "care_recipient": request.care_recipient,
                "raw_text": request.raw_text,
                "requires_confirmation": True,
            }
        )
        if not result.get("occurred_at"):
            result["occurred_at"] = reference_time
        return CareRecordDraft.model_validate(result)

    async def companion_chat(self, request: CompanionChatRequest) -> CompanionChatResponse:
        system_prompt = (
            f"你叫{request.digital_human_name}，是{request.persona}。"
            "你服务于阿尔茨海默病家庭照护场景，主要进行日常陪伴、情绪支持、"
            "生活提醒和简单交流。回复应温和、自然、简洁，通常不超过120个汉字。"
            "不得诊断疾病、不得开药、不得建议药物剂量，也不得声称自己是医生。"
            "遇到跌倒、昏迷、呼吸困难、走失等紧急情况，应建议立即联系家属、医生或急救服务。"
            "不得编造用户未提供的个人经历和健康事实。"
        )
        messages = [{"role": "system", "content": system_prompt}]
        messages.extend(message.model_dump() for message in request.history[-12:])
        messages.append({"role": "user", "content": request.user_input})
        reply = await self.llm.complete(messages, temperature=0.6, max_tokens=500)
        return CompanionChatResponse(
            reply=reply,
            digital_human_name=request.digital_human_name,
            disclaimer=DISCLAIMER,
        )

    async def generate_summary(self, request: SummaryRequest) -> SummaryResponse:
        end_at = request.end_at or datetime.now().astimezone()
        start_at = end_at - (timedelta(days=1) if request.period == "day" else timedelta(days=7))
        records = self.store.list_records(
            request.user_id, start_at.isoformat(), end_at.isoformat(), limit=200
        )
        tasks = [task for task in self.store.list_tasks(request.user_id) if task["status"] not in {"已完成", "已取消"}]
        if not records and not tasks:
            return SummaryResponse(
                period=request.period,
                start_at=start_at,
                end_at=end_at,
                summary="该时间范围内暂无已确认照护记录和未完成待办。",
                record_count=0,
                open_task_count=0,
                disclaimer=DISCLAIMER,
            )
        record_lines = []
        for item in records:
            events = "；".join(event["description"] for event in item["events"]) or item["raw_text"]
            record_lines.append(f"- {item['occurred_at']} {item['care_recipient']}：{events}。交接：{item['handoff_note']}")
        task_lines = [
            f"- {task['title']}（负责人：{task.get('assignee') or '未指定'}，截止：{task.get('due_at') or '未指定'}）"
            for task in tasks
        ]
        answer = await self.llm.complete(
            [
                {
                    "role": "system",
                    "content": (
                        "你是照护交接摘要助手。仅根据提供的已确认记录整理中文摘要。"
                        "按“关键情况、未完成事项、下一班关注点”三个短段落输出。"
                        "保持客观，不诊断、不开药、不新增事实。"
                    ),
                },
                {
                    "role": "user",
                    "content": "已确认记录：\n" + "\n".join(record_lines) + "\n未完成待办：\n" + ("\n".join(task_lines) or "无"),
                },
            ],
            temperature=0.1,
            max_tokens=1000,
        )
        return SummaryResponse(
            period=request.period,
            start_at=start_at,
            end_at=end_at,
            summary=answer,
            record_count=len(records),
            open_task_count=len(tasks),
            disclaimer=DISCLAIMER,
        )

    @staticmethod
    def _terms(text: str) -> List[str]:
        normalized = re.sub(r"\s+", "", text.lower())
        latin = re.findall(r"[a-z0-9]{2,}", normalized)
        chinese = re.findall(r"[\u4e00-\u9fff]", normalized)
        bigrams = ["".join(chinese[index:index + 2]) for index in range(max(0, len(chinese) - 1))]
        return list(dict.fromkeys(latin + bigrams))

    def retrieve_sources(self, user_id: int, question: str, top_k: int) -> List[Dict[str, Any]]:
        terms = self._terms(question)
        candidates: List[Tuple[int, Dict[str, Any]]] = []
        for source in self.store.list_sources(user_id):
            haystack = f"{source['title']}\n{source['content']}".lower()
            score = sum(haystack.count(term) for term in terms)
            if score > 0:
                candidates.append((score, source))
        candidates.sort(key=lambda item: (item[0], item[1]["id"]), reverse=True)
        return [source for _, source in candidates[:top_k]]

    async def answer_question(self, request: KnowledgeQuestionRequest) -> KnowledgeAnswerResponse:
        sources = self.retrieve_sources(request.user_id, request.question, request.top_k)
        if not sources:
            return KnowledgeAnswerResponse(
                answer="在团队整理的资料中没有找到足够依据。请补充资料，或向医生及专业照护人员咨询。",
                citations=[],
                grounded=False,
                disclaimer=DISCLAIMER,
            )
        citations: List[Citation] = []
        context_parts = []
        for index, source in enumerate(sources, start=1):
            marker = f"S{index}"
            excerpt = source["content"][:1800]
            context_parts.append(f"[{marker}] 标题：{source['title']}\n来源：{source['source_ref']}\n内容：{excerpt}")
            citations.append(
                Citation(
                    source_id=source["id"],
                    marker=marker,
                    title=source["title"],
                    source_ref=source["source_ref"],
                    excerpt=excerpt[:240],
                )
            )
        answer = await self.llm.complete(
            [
                {
                    "role": "system",
                    "content": (
                        "你是资料问答助手。只能使用给出的资料回答。每个关键结论后用 [S1] 形式标注来源。"
                        "资料不足时明确说不知道，不得用模型常识补充。涉及诊断、用药剂量或急症判断时，"
                        "说明不能提供医疗判断并建议联系医生或急救服务。"
                    ),
                },
                {
                    "role": "user",
                    "content": f"问题：{request.question}\n\n资料：\n" + "\n\n".join(context_parts),
                },
            ],
            temperature=0.1,
            max_tokens=900,
        )
        used = [citation for citation in citations if f"[{citation.marker}]" in answer]
        return KnowledgeAnswerResponse(
            answer=answer,
            citations=used or citations,
            grounded=True,
            disclaimer=DISCLAIMER,
        )


care_assistant_service = CareAssistantService()

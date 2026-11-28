import asyncio
from datetime import datetime

from db.care_store import CareStore
from schemas.care import CareRecordDraftRequest, CompanionChatRequest, KnowledgeQuestionRequest
from services.care_assistant import CareAssistantService


class NoCallLlm:
    async def complete(self, *args, **kwargs):
        raise AssertionError("No LLM call expected")


class FakeLlm:
    async def complete_json(self, *args, **kwargs):
        return {
            "occurred_at": "2026-11-15T09:00:00+08:00",
            "events": [{"category": "饮水", "description": "喝了一杯水", "occurred_at": None}],
            "observations": [],
            "tasks": [],
            "handoff_note": "继续关注饮水",
            "safety_flags": [],
            "confidence": 0.92,
        }

    async def complete(self, messages, **kwargs):
        return "应记录时间和后续待办。[S1]"


class RecordingLlm:
    def __init__(self):
        self.messages = []

    async def complete(self, messages, **kwargs):
        self.messages = messages
        return "我在这里陪着你。我们可以慢慢聊。"


def test_knowledge_answer_refuses_when_no_source_matches(tmp_path):
    store = CareStore(str(tmp_path / "care.db"))
    store.initialize()
    service = CareAssistantService(store=store, llm=NoCallLlm())
    sources = service.retrieve_sources(1, "完全无关的问题", 4)
    assert sources == []


def test_keyword_retrieval_returns_relevant_source(tmp_path):
    store = CareStore(str(tmp_path / "care.db"))
    store.initialize()
    store.create_source(
        {"user_id": 1, "title": "照护记录", "content": "填写照护记录时应写明时间和待办。", "source_ref": "操作说明"}
    )
    service = CareAssistantService(store=store, llm=NoCallLlm())
    sources = service.retrieve_sources(1, "怎样填写照护记录", 4)
    assert sources[0]["title"] == "照护记录"


def test_draft_requires_human_confirmation(tmp_path):
    store = CareStore(str(tmp_path / "care.db"))
    store.initialize()
    service = CareAssistantService(store=store, llm=FakeLlm())
    draft = asyncio.run(
        service.draft_record(
            CareRecordDraftRequest(
                user_id=1,
                care_recipient="奶奶",
                raw_text="今天上午喝了一杯水",
                reference_time=datetime.fromisoformat("2026-11-15T10:00:00+08:00"),
            )
        )
    )
    assert draft.requires_confirmation is True
    assert draft.events[0].category == "饮水"


def test_grounded_answer_returns_source_marker(tmp_path):
    store = CareStore(str(tmp_path / "care.db"))
    store.initialize()
    store.create_source(
        {"user_id": 1, "title": "照护记录", "content": "填写照护记录时应记录时间和后续待办。", "source_ref": "操作说明"}
    )
    service = CareAssistantService(store=store, llm=FakeLlm())
    answer = asyncio.run(
        service.answer_question(KnowledgeQuestionRequest(user_id=1, question="怎样填写照护记录"))
    )
    assert answer.grounded is True
    assert answer.citations[0].marker == "S1"


def test_companion_chat_keeps_history_and_medical_boundary(tmp_path):
    store = CareStore(str(tmp_path / "care.db"))
    store.initialize()
    llm = RecordingLlm()
    service = CareAssistantService(store=store, llm=llm)
    response = asyncio.run(
        service.companion_chat(
            CompanionChatRequest(
                digital_human_name="小伴",
                persona="温和、耐心的家庭陪伴者",
                user_input="今天有点累",
                history=[{"role": "user", "content": "你叫什么？"}, {"role": "assistant", "content": "我叫小伴。"}],
            )
        )
    )
    assert response.digital_human_name == "小伴"
    assert response.reply
    assert llm.messages[-1]["content"] == "今天有点累"
    assert "不得诊断疾病" in llm.messages[0]["content"]

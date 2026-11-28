from datetime import datetime
from typing import List, Optional

import httpx
from fastapi import APIRouter, HTTPException, Query

from core.config import settings
from db.care_store import care_store
from schemas.care import (
    ApiStatus,
    CareRecordConfirmRequest,
    CareRecordDraft,
    CareRecordDraftRequest,
    CareRecordResponse,
    CareTaskResponse,
    CareTaskUpdate,
    CompanionChatRequest,
    CompanionChatResponse,
    KnowledgeAnswerResponse,
    KnowledgeQuestionRequest,
    KnowledgeSourceCreate,
    KnowledgeSourceResponse,
    SummaryRequest,
    SummaryResponse,
)
from services.care_assistant import care_assistant_service
from services.deepseek import DeepSeekConfigurationError


router = APIRouter()


def _upstream_error(exc: Exception) -> HTTPException:
    if isinstance(exc, DeepSeekConfigurationError):
        return HTTPException(status_code=503, detail=str(exc))
    if isinstance(exc, httpx.HTTPStatusError):
        detail = f"DeepSeek API 返回 {exc.response.status_code}"
        try:
            api_detail = exc.response.json().get("error", {}).get("message")
            if api_detail:
                detail += f"：{api_detail}"
        except Exception:
            pass
        return HTTPException(status_code=502, detail=detail)
    if isinstance(exc, httpx.RequestError):
        return HTTPException(status_code=502, detail=f"无法连接 DeepSeek API：{exc}")
    return HTTPException(status_code=500, detail=str(exc))


@router.get("/status", response_model=ApiStatus)
async def care_status():
    configured = bool(settings.DEEPSEEK_API_KEY.strip()) and settings.DEEPSEEK_API_KEY != "your_deepseek_token_here"
    return {
        "status": "ok",
        "deepseek_configured": configured,
        "database_path": str(care_store.database_path),
    }


@router.post("/companion/chat", response_model=CompanionChatResponse)
async def companion_chat(request: CompanionChatRequest):
    try:
        return await care_assistant_service.companion_chat(request)
    except Exception as exc:
        raise _upstream_error(exc) from exc


@router.post("/records/draft", response_model=CareRecordDraft)
async def draft_record(request: CareRecordDraftRequest):
    try:
        return await care_assistant_service.draft_record(request)
    except Exception as exc:
        raise _upstream_error(exc) from exc


@router.post("/records/confirm", response_model=CareRecordResponse, status_code=201)
async def confirm_record(request: CareRecordConfirmRequest):
    payload = request.model_dump(mode="json")
    payload["requires_confirmation"] = False
    return care_store.create_record(payload)


@router.get("/records", response_model=List[CareRecordResponse])
async def list_records(
    user_id: int = 1,
    start_at: Optional[datetime] = None,
    end_at: Optional[datetime] = None,
    limit: int = Query(default=100, ge=1, le=500),
):
    return care_store.list_records(
        user_id,
        start_at.isoformat() if start_at else None,
        end_at.isoformat() if end_at else None,
        limit,
    )


@router.get("/tasks", response_model=List[CareTaskResponse])
async def list_tasks(user_id: int = 1, status: Optional[str] = None):
    return care_store.list_tasks(user_id, status)


@router.patch("/tasks/{task_id}", response_model=CareTaskResponse)
async def update_task(task_id: int, request: CareTaskUpdate):
    try:
        return care_store.update_task(task_id, request.model_dump(exclude_unset=True, mode="json"))
    except KeyError as exc:
        raise HTTPException(status_code=404, detail="待办不存在") from exc


@router.post("/summaries", response_model=SummaryResponse)
async def generate_summary(request: SummaryRequest):
    try:
        return await care_assistant_service.generate_summary(request)
    except Exception as exc:
        raise _upstream_error(exc) from exc


@router.post("/sources", response_model=KnowledgeSourceResponse, status_code=201)
async def create_source(request: KnowledgeSourceCreate):
    return care_store.create_source(request.model_dump())


@router.get("/sources", response_model=List[KnowledgeSourceResponse])
async def list_sources(user_id: int = 1):
    return care_store.list_sources(user_id)


@router.post("/ask", response_model=KnowledgeAnswerResponse)
async def ask_knowledge_base(request: KnowledgeQuestionRequest):
    try:
        return await care_assistant_service.answer_question(request)
    except Exception as exc:
        raise _upstream_error(exc) from exc

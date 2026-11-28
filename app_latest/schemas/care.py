from datetime import datetime
from typing import List, Literal, Optional

from pydantic import BaseModel, Field, field_validator


class CareEvent(BaseModel):
    category: str = Field(..., description="进食、饮水、睡眠、活动、情绪、就医或其他")
    description: str
    occurred_at: Optional[datetime] = None


class CareObservation(BaseModel):
    label: str
    value: str


class CareTaskDraft(BaseModel):
    title: str
    due_at: Optional[datetime] = None
    assignee: Optional[str] = None
    priority: Literal["低", "中", "高"] = "中"


class CareRecordDraftRequest(BaseModel):
    user_id: int = 1
    care_recipient: str = "家人"
    raw_text: str = Field(..., min_length=2, max_length=5000)
    reference_time: Optional[datetime] = None


class CareRecordDraft(BaseModel):
    user_id: int
    care_recipient: str
    raw_text: str
    occurred_at: datetime
    events: List[CareEvent] = Field(default_factory=list)
    observations: List[CareObservation] = Field(default_factory=list)
    tasks: List[CareTaskDraft] = Field(default_factory=list)
    handoff_note: str = ""
    safety_flags: List[str] = Field(default_factory=list)
    confidence: float = Field(default=0.0, ge=0.0, le=1.0)
    requires_confirmation: bool = True


class CareRecordConfirmRequest(CareRecordDraft):
    confirmed_by: str = Field(default="照护者", min_length=1, max_length=50)


class CareRecordResponse(CareRecordDraft):
    id: int
    confirmed: bool
    confirmed_by: str
    created_at: datetime
    updated_at: datetime


class CareTaskResponse(BaseModel):
    id: int
    record_id: int
    user_id: int
    title: str
    due_at: Optional[datetime] = None
    assignee: Optional[str] = None
    priority: Literal["低", "中", "高"] = "中"
    status: Literal["待办", "进行中", "已完成", "已取消"] = "待办"
    created_at: datetime
    updated_at: datetime


class CareTaskUpdate(BaseModel):
    title: Optional[str] = Field(default=None, min_length=1, max_length=200)
    due_at: Optional[datetime] = None
    assignee: Optional[str] = Field(default=None, max_length=50)
    priority: Optional[Literal["低", "中", "高"]] = None
    status: Optional[Literal["待办", "进行中", "已完成", "已取消"]] = None


class SummaryRequest(BaseModel):
    user_id: int = 1
    period: Literal["day", "week"] = "day"
    end_at: Optional[datetime] = None


class SummaryResponse(BaseModel):
    period: Literal["day", "week"]
    start_at: datetime
    end_at: datetime
    summary: str
    record_count: int
    open_task_count: int
    disclaimer: str


class KnowledgeSourceCreate(BaseModel):
    user_id: int = 1
    title: str = Field(..., min_length=1, max_length=200)
    content: str = Field(..., min_length=10, max_length=50000)
    source_ref: str = Field(default="团队整理资料", max_length=500)


class KnowledgeSourceResponse(KnowledgeSourceCreate):
    id: int
    created_at: datetime


class KnowledgeQuestionRequest(BaseModel):
    user_id: int = 1
    question: str = Field(..., min_length=2, max_length=1000)
    top_k: int = Field(default=4, ge=1, le=8)


class Citation(BaseModel):
    source_id: int
    marker: str
    title: str
    source_ref: str
    excerpt: str


class KnowledgeAnswerResponse(BaseModel):
    answer: str
    citations: List[Citation]
    grounded: bool
    disclaimer: str


class ApiStatus(BaseModel):
    status: str
    deepseek_configured: bool
    database_path: str


class CompanionMessage(BaseModel):
    role: Literal["user", "assistant"]
    content: str = Field(..., min_length=1, max_length=2000)


class CompanionChatRequest(BaseModel):
    digital_human_name: str = Field(default="小伴", min_length=1, max_length=30)
    persona: str = Field(default="温和、耐心的家庭陪伴者", min_length=1, max_length=200)
    user_input: str = Field(..., min_length=1, max_length=2000)
    history: List[CompanionMessage] = Field(default_factory=list, max_length=12)


class CompanionChatResponse(BaseModel):
    reply: str
    digital_human_name: str
    disclaimer: str

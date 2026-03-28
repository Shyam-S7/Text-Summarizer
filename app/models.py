from pydantic import BaseModel
from typing import Optional
from datetime import datetime


class SummarizeRequest(BaseModel):
    text: str


class SummarizeResponse(BaseModel):
    summary: str
    original_length: int
    summary_length: int


class SaveSummaryRequest(BaseModel):
    summary: str
    input_type: str  # "text", "pdf", "image"
    original_text: Optional[str] = None


class SaveSummaryResponse(BaseModel):
    id: str
    message: str
    timestamp: str


class SummaryItem(BaseModel):
    id: str
    summary: str
    input_type: str
    timestamp: str
    original_text: Optional[str] = None


class SummariesResponse(BaseModel):
    summaries: list[SummaryItem]
    total: int


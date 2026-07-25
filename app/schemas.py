from typing import Optional, List, Any
from pydantic import BaseModel, EmailStr


class UserCreate(BaseModel):
    email: EmailStr
    full_name: str
    password: str


class UserLogin(BaseModel):
    email: EmailStr
    password: str


class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"
    full_name: str
    role: str


class DocInput(BaseModel):
    """A single document supplied by the client: pasted text and/or a
    base64-encoded file (image or PDF)."""

    text: Optional[str] = None
    file_base64: Optional[str] = None
    file_media_type: Optional[str] = None  # e.g. "application/pdf", "image/png"

    def is_empty(self) -> bool:
        return not (self.text and self.text.strip()) and not self.file_base64


class CheckRunRequest(BaseModel):
    draft: DocInput
    invoice: Optional[DocInput] = None
    containers: Optional[DocInput] = None
    previous: Optional[DocInput] = None


class ResultRow(BaseModel):
    field: str
    value_a: Optional[str] = None
    value_b: Optional[str] = None
    status: str  # match | mismatch | warning
    flag: str


class ResultCategory(BaseModel):
    title: str
    note: Optional[str] = None
    rows: List[ResultRow] = []
    empty_message: Optional[str] = None


class CheckRunResponse(BaseModel):
    id: int
    verdict: str
    error_count: int
    warning_count: int
    categories: List[ResultCategory]
    created_at: str


class CheckRunSummary(BaseModel):
    id: int
    created_at: str
    verdict: str
    error_count: int
    warning_count: int
    draft_bl_number: Optional[str] = None
    user_full_name: Optional[str] = None

    class Config:
        from_attributes = True

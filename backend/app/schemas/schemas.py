"""Pydantic schemas for request/response validation."""
from datetime import datetime
from typing import Optional, List
from pydantic import BaseModel, EmailStr, Field, ConfigDict


# ====================== USER SCHEMAS ======================

class UserBase(BaseModel):
    email: EmailStr
    full_name: str


class UserCreate(UserBase):
    password: str = Field(..., min_length=8)


class UserLogin(BaseModel):
    email: EmailStr
    password: str


class UserResponse(UserBase):
    id: str
    is_active: bool
    is_verified: bool
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class UserWithToken(UserResponse):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"


# ====================== CALENDAR SCHEMAS ======================

class CalendarBase(BaseModel):
    name: str
    description: Optional[str] = None
    color: str = "#3B82F6"
    is_public: bool = False


class CalendarCreate(CalendarBase):
    pass


class CalendarUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    color: Optional[str] = None
    is_public: Optional[bool] = None


class CalendarResponse(CalendarBase):
    id: str
    user_id: str
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


# ====================== EVENT SCHEMAS ======================

class AttendeeBase(BaseModel):
    email: str
    name: Optional[str] = None
    status: str = "pending"  # pending, accepted, declined


class EventBase(BaseModel):
    title: str
    description: Optional[str] = None
    event_type: str = "personal"
    start_time: datetime
    end_time: datetime
    location: Optional[str] = None
    is_all_day: bool = False
    reminder_minutes: int = 15


class EventCreate(EventBase):
    calendar_id: str
    recurrence_rule: Optional[str] = None
    recurrence_end: Optional[datetime] = None
    attendees: Optional[List[AttendeeBase]] = None
    max_attendees: Optional[int] = None


class EventUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    event_type: Optional[str] = None
    start_time: Optional[datetime] = None
    end_time: Optional[datetime] = None
    location: Optional[str] = None
    is_all_day: Optional[bool] = None
    reminder_minutes: Optional[int] = None
    status: Optional[str] = None
    is_cancelled: Optional[bool] = None


class EventResponse(EventBase):
    id: str
    calendar_id: str
    user_id: str
    is_recurring: bool
    is_cancelled: bool
    status: str
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


class EventDetailResponse(EventResponse):
    attendees: Optional[List[AttendeeBase]] = None
    max_attendees: Optional[int] = None


# ====================== DOCUMENT SCHEMAS ======================

class DocumentBase(BaseModel):
    title: str
    description: Optional[str] = None


class DocumentUpload(DocumentBase):
    is_encrypted: bool = True


class DocumentUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    is_public: Optional[bool] = None


class DocumentSummary(BaseModel):
    summary: str
    key_points: Optional[List[str]] = None
    sentiment: Optional[str] = None
    entities: Optional[List[str]] = None


class DocumentResponse(DocumentBase):
    id: str
    user_id: str
    file_name: str
    file_type: str
    file_size: int
    is_encrypted: bool
    is_public: bool
    summary: Optional[str] = None
    sentiment: Optional[str] = None
    upload_date: datetime
    access_count: int

    model_config = ConfigDict(from_attributes=True)


class DocumentDetailResponse(DocumentResponse):
    extracted_text: Optional[str] = None
    key_points: Optional[List[str]] = None
    entities: Optional[List[str]] = None
    shared_with: Optional[List[str]] = None
    last_accessed: Optional[datetime] = None


# ====================== FILE SHARING SCHEMAS ======================

class SharedFileCreate(BaseModel):
    shared_with: str
    access_type: str = "view"  # view, download, edit
    expiration_date: Optional[datetime] = None
    password_protected: bool = False
    password: Optional[str] = None


class SharedFileResponse(BaseModel):
    id: str
    share_link: str
    access_type: str
    expiration_date: Optional[datetime] = None
    is_active: bool
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class ShareAccessRequest(BaseModel):
    password: Optional[str] = None


# ====================== ACTIVITY LOG SCHEMAS ======================

class ActivityLogResponse(BaseModel):
    id: str
    user_id: str
    action: str
    entity_type: str
    entity_id: Optional[str] = None
    details: Optional[str] = None
    ip_address: Optional[str] = None
    status: str
    timestamp: datetime

    model_config = ConfigDict(from_attributes=True)


# ====================== TOKEN SCHEMAS ======================

class Token(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"


class TokenPayload(BaseModel):
    sub: str
    exp: int
    iat: int

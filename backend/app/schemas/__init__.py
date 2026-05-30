from pydantic import BaseModel, EmailStr, Field, field_validator, model_validator
from typing import Optional, List, Any
from datetime import datetime
from app.models.user import UserRole, CircleDirection, CircleStatus, ApplicationStatus, ContentType, NewsType


# ─── User Schemas ─────────────────────────────────────────────────────────────

class UserBase(BaseModel):
    full_name: str = Field(..., min_length=2, max_length=255)
    email: EmailStr
    phone: Optional[str] = None
    age: Optional[int] = Field(None, ge=5, le=100)


class UserCreate(UserBase):
    password: str = Field(..., min_length=6)


class UserUpdate(BaseModel):
    full_name: Optional[str] = Field(None, min_length=2, max_length=255)
    email: Optional[EmailStr] = None
    phone: Optional[str] = None
    age: Optional[int] = Field(None, ge=5, le=100)
    avatar: Optional[str] = None
    password: Optional[str] = Field(None, min_length=6)
    role: Optional[UserRole] = None


class UserRoleUpdate(BaseModel):
    role: UserRole


class UserResponse(BaseModel):
    id: int
    full_name: str
    email: str
    phone: Optional[str] = None
    age: Optional[int] = None
    role: UserRole
    avatar: Optional[str] = None
    is_active: bool
    created_at: datetime

    model_config = {"from_attributes": True}


class UserPublic(BaseModel):
    id: int
    full_name: str
    role: UserRole
    avatar: Optional[str] = None

    model_config = {"from_attributes": True}


# ─── Auth Schemas ─────────────────────────────────────────────────────────────

class LoginRequest(BaseModel):
    email: EmailStr
    password: str


class TokenResponse(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"
    user: UserResponse


class RefreshRequest(BaseModel):
    refresh_token: str


# ─── Circle Schemas ───────────────────────────────────────────────────────────

class ScheduleItem(BaseModel):
    day: str
    time: str


class CircleBase(BaseModel):
    name: str = Field(..., min_length=2, max_length=255)
    description: Optional[str] = None
    direction: CircleDirection
    age_min: Optional[int] = Field(None, ge=4)
    age_max: Optional[int] = Field(None, le=25)
    room: Optional[str] = None
    total_slots: int = Field(20, ge=1, le=500)
    status: CircleStatus = CircleStatus.OPEN
    schedule: Optional[List[ScheduleItem]] = None


class CircleCreate(CircleBase):
    teacher_id: Optional[int] = None


class CircleUpdate(BaseModel):
    name: Optional[str] = None
    description: Optional[str] = None
    direction: Optional[CircleDirection] = None
    age_min: Optional[int] = None
    age_max: Optional[int] = None
    teacher_id: Optional[int] = None
    room: Optional[str] = None
    total_slots: Optional[int] = None
    status: Optional[CircleStatus] = None
    schedule: Optional[List[ScheduleItem]] = None
    image_url: Optional[str] = None


class CircleResponse(CircleBase):
    id: int
    teacher_id: Optional[int] = None
    teacher: Optional[UserPublic] = None
    image_url: Optional[str] = None
    enrolled_count: int = 0
    is_active: bool
    created_at: datetime

    model_config = {"from_attributes": True}


# ─── Application Schemas ──────────────────────────────────────────────────────

class ApplicationCreate(BaseModel):
    circle_id: int
    student_name: str = Field(..., min_length=2)
    student_age: int = Field(..., ge=4, le=25)
    contact_phone: Optional[str] = None
    contact_email: Optional[EmailStr] = None
    comment: Optional[str] = None


class ApplicationStatusUpdate(BaseModel):
    status: ApplicationStatus
    admin_comment: Optional[str] = None


class ApplicationResponse(BaseModel):
    id: int
    user_id: int
    circle_id: int
    student_name: str
    student_age: int
    contact_phone: Optional[str] = None
    contact_email: Optional[str] = None
    comment: Optional[str] = None
    status: ApplicationStatus
    admin_comment: Optional[str] = None
    circle: Optional[CircleResponse] = None
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


# ─── Content Schemas ──────────────────────────────────────────────────────────

class ContentCreate(BaseModel):
    title: str = Field(..., min_length=2)
    description: Optional[str] = None
    content: Optional[str] = None       # text/homework body
    type: ContentType = ContentType.TEXT
    file_url: Optional[str] = None
    url: Optional[str] = None           # external link
    circle_id: Optional[int] = None
    is_public: bool = False


class ContentUpdate(BaseModel):
    title: Optional[str] = None
    description: Optional[str] = None
    content: Optional[str] = None
    type: Optional[ContentType] = None
    file_url: Optional[str] = None
    url: Optional[str] = None
    circle_id: Optional[int] = None
    is_public: Optional[bool] = None


class CircleSimple(BaseModel):
    id: int
    name: str

    model_config = {"from_attributes": True}


class ContentResponse(BaseModel):
    id: int
    title: str
    description: Optional[str] = None
    content: Optional[str] = None
    type: ContentType
    file_url: Optional[str] = None
    url: Optional[str] = None
    circle_id: Optional[int] = None
    circle: Optional[CircleSimple] = None
    author_id: Optional[int] = None
    is_public: bool = False
    created_at: datetime

    model_config = {"from_attributes": True}


# ─── News Schemas ─────────────────────────────────────────────────────────────

class NewsCreate(BaseModel):
    title: str = Field(..., min_length=2)
    content: str
    type: NewsType = NewsType.NEWS
    image_url: Optional[str] = None
    is_published: bool = True
    is_pinned: bool = False
    published_at: Optional[datetime] = None


class NewsUpdate(BaseModel):
    title: Optional[str] = None
    content: Optional[str] = None
    type: Optional[NewsType] = None
    image_url: Optional[str] = None
    is_published: Optional[bool] = None
    is_pinned: Optional[bool] = None
    published_at: Optional[datetime] = None


class NewsResponse(BaseModel):
    id: int
    title: str
    content: str
    type: NewsType
    image_url: Optional[str] = None
    is_published: bool
    is_pinned: bool
    published_at: datetime
    created_at: datetime

    model_config = {"from_attributes": True}


# ─── Pagination ───────────────────────────────────────────────────────────────

class PaginatedResponse(BaseModel):
    items: List[Any]
    total: int
    page: int
    size: int
    pages: int

from datetime import datetime
from typing import Optional
from pydantic import BaseModel, field_validator
import re


# ──── Auth ────

class UserRegister(BaseModel):
    username: str
    email: str
    password: str
    display_name: Optional[str] = None

    @field_validator("username")
    @classmethod
    def validate_username(cls, v: str) -> str:
        if len(v) < 3 or len(v) > 50:
            raise ValueError("Username must be 3-50 characters")
        if not re.match(r"^[a-zA-Z0-9_]+$", v):
            raise ValueError("Username can only contain letters, numbers, underscore")
        return v

    @field_validator("email")
    @classmethod
    def validate_email(cls, v: str) -> str:
        pattern = r"^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$"
        if not re.match(pattern, v):
            raise ValueError("Invalid email format")
        return v

    @field_validator("password")
    @classmethod
    def validate_password(cls, v: str) -> str:
        if len(v) < 6:
            raise ValueError("Password must be at least 6 characters")
        return v


class UserLogin(BaseModel):
    username: str
    password: str


class UserResponse(BaseModel):
    id: str
    username: str
    email: str
    display_name: Optional[str] = None
    avatar_url: Optional[str] = None
    created_at: datetime

    model_config = {"from_attributes": True}


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user: UserResponse


class UserUpdate(BaseModel):
    display_name: Optional[str] = None
    email: Optional[str] = None
    avatar_url: Optional[str] = None


# ──── Drawing Point ────

class DrawingPointCreate(BaseModel):
    offset_x: float
    offset_y: float
    stroke_width: float = 3.0
    color: str = "#000000"
    is_eraser: bool = False
    is_separator: bool = False
    sort_order: int = 0


class DrawingPointResponse(BaseModel):
    id: int
    offset_x: float
    offset_y: float
    stroke_width: float
    color: str
    is_eraser: bool
    is_separator: bool
    sort_order: int

    model_config = {"from_attributes": True}


# ──── Text Item ────

class TextItemCreate(BaseModel):
    offset_x: float
    offset_y: float
    text: str
    color: str = "#000000"
    font_size: float = 24
    is_emoji: bool = False
    sort_order: int = 0


class TextItemResponse(BaseModel):
    id: int
    offset_x: float
    offset_y: float
    text: str
    color: str
    font_size: float
    is_emoji: bool
    sort_order: int

    model_config = {"from_attributes": True}


# ──── Drawing ────

class DrawingCreate(BaseModel):
    name: str
    canvas_width: float = 0
    canvas_height: float = 0
    background_color: str = "#FFFFFF"
    is_public: bool = False
    points: list[DrawingPointCreate] = []
    text_items: list[TextItemCreate] = []


class DrawingUpdate(BaseModel):
    name: Optional[str] = None
    canvas_width: Optional[float] = None
    canvas_height: Optional[float] = None
    background_color: Optional[str] = None
    is_public: Optional[bool] = None
    points: Optional[list[DrawingPointCreate]] = None
    text_items: Optional[list[TextItemCreate]] = None


class DrawingListItem(BaseModel):
    id: str
    name: str
    thumbnail_url: Optional[str] = None
    canvas_width: float
    canvas_height: float
    is_public: bool
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class DrawingDetail(BaseModel):
    id: str
    user_id: str
    name: str
    thumbnail_url: Optional[str] = None
    canvas_width: float
    canvas_height: float
    background_color: str
    is_public: bool
    created_at: datetime
    updated_at: datetime
    points: list[DrawingPointResponse] = []
    text_items: list[TextItemResponse] = []

    model_config = {"from_attributes": True}


# ──── Generic ────

class MessageResponse(BaseModel):
    message: str


class PaginatedResponse(BaseModel):
    items: list
    total: int
    page: int
    page_size: int
    total_pages: int

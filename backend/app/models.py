import uuid
from datetime import datetime
from sqlalchemy import (
    Column,
    String,
    DateTime,
    Float,
    Boolean,
    Integer,
    Text,
    ForeignKey,
)
from sqlalchemy.orm import relationship
from app.database import Base


def generate_uuid():
    return str(uuid.uuid4())


class User(Base):
    __tablename__ = "users"

    id = Column(String(36), primary_key=True, default=generate_uuid)
    username = Column(String(100), unique=True, nullable=False, index=True)
    email = Column(String(255), unique=True, nullable=False, index=True)
    hashed_password = Column(String(255), nullable=False)
    display_name = Column(String(100), nullable=True)
    avatar_url = Column(String(500), nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    drawings = relationship("Drawing", back_populates="user", cascade="all, delete-orphan")


class Drawing(Base):
    __tablename__ = "drawings"

    id = Column(String(36), primary_key=True, default=generate_uuid)
    user_id = Column(String(36), ForeignKey("users.id", ondelete="CASCADE"), nullable=False, index=True)
    name = Column(String(255), nullable=False)
    thumbnail_url = Column(String(500), nullable=True)
    canvas_width = Column(Float, default=0)
    canvas_height = Column(Float, default=0)
    background_color = Column(String(20), default="#FFFFFF")
    is_public = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    user = relationship("User", back_populates="drawings")
    points = relationship("DrawingPoint", back_populates="drawing", cascade="all, delete-orphan")
    text_items = relationship("TextItem", back_populates="drawing", cascade="all, delete-orphan")


class DrawingPoint(Base):
    __tablename__ = "drawing_points"

    id = Column(Integer, primary_key=True, autoincrement=True)
    drawing_id = Column(String(36), ForeignKey("drawings.id", ondelete="CASCADE"), nullable=False, index=True)
    offset_x = Column(Float, nullable=False)
    offset_y = Column(Float, nullable=False)
    stroke_width = Column(Float, default=3.0)
    color = Column(String(20), nullable=False, default="#000000")
    is_eraser = Column(Boolean, default=False)
    is_separator = Column(Boolean, default=False)
    sort_order = Column(Integer, nullable=False, default=0)

    drawing = relationship("Drawing", back_populates="points")


class TextItem(Base):
    __tablename__ = "text_items"

    id = Column(Integer, primary_key=True, autoincrement=True)
    drawing_id = Column(String(36), ForeignKey("drawings.id", ondelete="CASCADE"), nullable=False, index=True)
    offset_x = Column(Float, nullable=False)
    offset_y = Column(Float, nullable=False)
    text = Column(Text, nullable=False)
    color = Column(String(20), nullable=False, default="#000000")
    font_size = Column(Float, default=24)
    is_emoji = Column(Boolean, default=False)
    sort_order = Column(Integer, nullable=False, default=0)

    drawing = relationship("Drawing", back_populates="text_items")

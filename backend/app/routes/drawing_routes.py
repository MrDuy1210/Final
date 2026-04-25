import os
import math
from fastapi import APIRouter, Depends, HTTPException, status, UploadFile, File, Query
from sqlalchemy.orm import Session
from app.database import get_db
from app.models import User, Drawing, DrawingPoint, TextItem
from app.schemas import (
    DrawingCreate,
    DrawingUpdate,
    DrawingDetail,
    DrawingListItem,
    MessageResponse,
)
from app.auth import get_current_user
from app.config import settings

router = APIRouter(prefix="/drawings", tags=["Drawings"])


@router.get("", response_model=dict)
def list_drawings(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    search: str = Query("", max_length=100),
    sort_by: str = Query("updated_at", pattern="^(created_at|updated_at|name)$"),
    sort_order: str = Query("desc", pattern="^(asc|desc)$"),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    query = db.query(Drawing).filter(Drawing.user_id == current_user.id)

    if search:
        query = query.filter(Drawing.name.ilike(f"%{search}%"))

    order_col = getattr(Drawing, sort_by)
    if sort_order == "desc":
        query = query.order_by(order_col.desc())
    else:
        query = query.order_by(order_col.asc())

    total = query.count()
    total_pages = math.ceil(total / page_size) if total > 0 else 1
    items = query.offset((page - 1) * page_size).limit(page_size).all()

    return {
        "items": [DrawingListItem.model_validate(d) for d in items],
        "total": total,
        "page": page,
        "page_size": page_size,
        "total_pages": total_pages,
    }


@router.post("", response_model=DrawingDetail, status_code=status.HTTP_201_CREATED)
def create_drawing(
    data: DrawingCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    drawing = Drawing(
        user_id=current_user.id,
        name=data.name,
        canvas_width=data.canvas_width,
        canvas_height=data.canvas_height,
        background_color=data.background_color,
        is_public=data.is_public,
    )
    db.add(drawing)
    db.flush()

    for i, p in enumerate(data.points):
        point = DrawingPoint(
            drawing_id=drawing.id,
            offset_x=p.offset_x,
            offset_y=p.offset_y,
            stroke_width=p.stroke_width,
            color=p.color,
            is_eraser=p.is_eraser,
            is_separator=p.is_separator,
            sort_order=i,
        )
        db.add(point)

    for i, t in enumerate(data.text_items):
        text_item = TextItem(
            drawing_id=drawing.id,
            offset_x=t.offset_x,
            offset_y=t.offset_y,
            text=t.text,
            color=t.color,
            font_size=t.font_size,
            is_emoji=t.is_emoji,
            sort_order=i,
        )
        db.add(text_item)

    db.commit()
    db.refresh(drawing)
    return DrawingDetail.model_validate(drawing)


@router.get("/{drawing_id}", response_model=DrawingDetail)
def get_drawing(
    drawing_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    drawing = db.query(Drawing).filter(
        Drawing.id == drawing_id,
        Drawing.user_id == current_user.id,
    ).first()
    if not drawing:
        raise HTTPException(status_code=404, detail="Khong tim thay buc tranh")
    return DrawingDetail.model_validate(drawing)


@router.put("/{drawing_id}", response_model=DrawingDetail)
def update_drawing(
    drawing_id: str,
    data: DrawingUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    drawing = db.query(Drawing).filter(
        Drawing.id == drawing_id,
        Drawing.user_id == current_user.id,
    ).first()
    if not drawing:
        raise HTTPException(status_code=404, detail="Khong tim thay buc tranh")

    if data.name is not None:
        drawing.name = data.name
    if data.canvas_width is not None:
        drawing.canvas_width = data.canvas_width
    if data.canvas_height is not None:
        drawing.canvas_height = data.canvas_height
    if data.background_color is not None:
        drawing.background_color = data.background_color
    if data.is_public is not None:
        drawing.is_public = data.is_public

    if data.points is not None:
        db.query(DrawingPoint).filter(DrawingPoint.drawing_id == drawing_id).delete()
        for i, p in enumerate(data.points):
            point = DrawingPoint(
                drawing_id=drawing.id,
                offset_x=p.offset_x,
                offset_y=p.offset_y,
                stroke_width=p.stroke_width,
                color=p.color,
                is_eraser=p.is_eraser,
                is_separator=p.is_separator,
                sort_order=i,
            )
            db.add(point)

    if data.text_items is not None:
        db.query(TextItem).filter(TextItem.drawing_id == drawing_id).delete()
        for i, t in enumerate(data.text_items):
            text_item = TextItem(
                drawing_id=drawing.id,
                offset_x=t.offset_x,
                offset_y=t.offset_y,
                text=t.text,
                color=t.color,
                font_size=t.font_size,
                is_emoji=t.is_emoji,
                sort_order=i,
            )
            db.add(text_item)

    db.commit()
    db.refresh(drawing)
    return DrawingDetail.model_validate(drawing)


@router.delete("/{drawing_id}", response_model=MessageResponse)
def delete_drawing(
    drawing_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    drawing = db.query(Drawing).filter(
        Drawing.id == drawing_id,
        Drawing.user_id == current_user.id,
    ).first()
    if not drawing:
        raise HTTPException(status_code=404, detail="Khong tim thay buc tranh")

    # Delete thumbnail file if exists
    if drawing.thumbnail_url:
        thumb_path = os.path.join(settings.UPLOAD_DIR, drawing.thumbnail_url)
        if os.path.exists(thumb_path):
            os.remove(thumb_path)

    db.delete(drawing)
    db.commit()
    return MessageResponse(message="Da xoa buc tranh thanh cong")


@router.post("/{drawing_id}/thumbnail", response_model=DrawingDetail)
def upload_thumbnail(
    drawing_id: str,
    file: UploadFile = File(...),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    drawing = db.query(Drawing).filter(
        Drawing.id == drawing_id,
        Drawing.user_id == current_user.id,
    ).first()
    if not drawing:
        raise HTTPException(status_code=404, detail="Khong tim thay buc tranh")

    if file.content_type not in ["image/png", "image/jpeg", "image/webp"]:
        raise HTTPException(status_code=400, detail="Chi chap nhan file anh PNG, JPEG, WebP")

    # Limit file size to 10MB
    content = file.file.read()
    if len(content) > 10 * 1024 * 1024:
        raise HTTPException(status_code=400, detail="File qua lon (toi da 10MB)")

    upload_dir = os.path.join(settings.UPLOAD_DIR, "thumbnails", current_user.id)
    os.makedirs(upload_dir, exist_ok=True)

    ext = file.filename.split(".")[-1] if "." in file.filename else "png"
    filename = f"{drawing_id}.{ext}"
    filepath = os.path.join(upload_dir, filename)

    with open(filepath, "wb") as f:
        f.write(content)

    drawing.thumbnail_url = f"thumbnails/{current_user.id}/{filename}"
    db.commit()
    db.refresh(drawing)
    return DrawingDetail.model_validate(drawing)


@router.post("/{drawing_id}/duplicate", response_model=DrawingDetail, status_code=status.HTTP_201_CREATED)
def duplicate_drawing(
    drawing_id: str,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
):
    original = db.query(Drawing).filter(
        Drawing.id == drawing_id,
        Drawing.user_id == current_user.id,
    ).first()
    if not original:
        raise HTTPException(status_code=404, detail="Khong tim thay buc tranh")

    new_drawing = Drawing(
        user_id=current_user.id,
        name=f"{original.name} (ban sao)",
        canvas_width=original.canvas_width,
        canvas_height=original.canvas_height,
        background_color=original.background_color,
        is_public=False,
    )
    db.add(new_drawing)
    db.flush()

    for p in original.points:
        new_point = DrawingPoint(
            drawing_id=new_drawing.id,
            offset_x=p.offset_x,
            offset_y=p.offset_y,
            stroke_width=p.stroke_width,
            color=p.color,
            is_eraser=p.is_eraser,
            is_separator=p.is_separator,
            sort_order=p.sort_order,
        )
        db.add(new_point)

    for t in original.text_items:
        new_text = TextItem(
            drawing_id=new_drawing.id,
            offset_x=t.offset_x,
            offset_y=t.offset_y,
            text=t.text,
            color=t.color,
            font_size=t.font_size,
            is_emoji=t.is_emoji,
            sort_order=t.sort_order,
        )
        db.add(new_text)

    db.commit()
    db.refresh(new_drawing)
    return DrawingDetail.model_validate(new_drawing)

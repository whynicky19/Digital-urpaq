from fastapi import APIRouter, Depends, HTTPException, Query, UploadFile, File
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from sqlalchemy.orm import selectinload
from typing import Optional
import aiofiles, os, uuid
from app.db.session import get_db
from app.models.user import User, Content, ContentType, Circle, UserRole
from app.core.deps import get_current_user, get_current_user_optional
from app.schemas import ContentCreate, ContentUpdate, ContentResponse
from app.core.config import settings

router = APIRouter(prefix="/content", tags=["Content"])


@router.get("/")
async def list_content(
    page: int = Query(1, ge=1),
    size: int = Query(20, ge=1, le=100),
    limit: int = Query(0, ge=0),
    circle_id: Optional[int] = Query(None),
    content_type: Optional[ContentType] = Query(None),
    current_user: Optional[User] = Depends(get_current_user_optional),
    db: AsyncSession = Depends(get_db),
):
    query = select(Content).options(
        selectinload(Content.circle),
        selectinload(Content.author),
    )

    # Students/guests see only public content or their enrolled circles
    if not current_user or current_user.role == UserRole.GUEST:
        query = query.where(Content.is_public == True)
    elif current_user.role == UserRole.STUDENT:
        query = query.where(
            (Content.is_public == True) |
            (Content.circle_id.in_(
                select(Circle.id).join(
                    select(Content).where(Content.circle_id.isnot(None)).subquery()
                )
            ))
        )

    if circle_id:
        query = query.where(Content.circle_id == circle_id)
    if content_type:
        query = query.where(Content.type == content_type)

    query = query.order_by(Content.created_at.desc())

    actual_size = limit if limit > 0 else size
    total = (await db.execute(select(func.count()).select_from(query.subquery()))).scalar()
    items = (await db.execute(query.offset((page - 1) * actual_size).limit(actual_size))).scalars().all()

    return {
        "items": [ContentResponse.model_validate(c) for c in items],
        "total": total,
        "page": page,
        "size": actual_size,
        "pages": (total + actual_size - 1) // actual_size if actual_size else 1,
    }


@router.post("/", response_model=ContentResponse, status_code=201)
async def create_content(
    data: ContentCreate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    if current_user.role not in (UserRole.TEACHER, UserRole.ADMIN):
        raise HTTPException(status_code=403, detail="Only teachers and admins can create content")

    item = Content(author_id=current_user.id, **data.model_dump())
    db.add(item)
    await db.flush()
    result = await db.execute(
        select(Content).options(selectinload(Content.circle), selectinload(Content.author))
        .where(Content.id == item.id)
    )
    return ContentResponse.model_validate(result.scalar_one())


@router.get("/{content_id}", response_model=ContentResponse)
async def get_content(content_id: int, db: AsyncSession = Depends(get_db)):
    result = await db.execute(
        select(Content).options(selectinload(Content.circle), selectinload(Content.author))
        .where(Content.id == content_id)
    )
    item = result.scalar_one_or_none()
    if not item:
        raise HTTPException(status_code=404, detail="Content not found")
    return item


@router.put("/{content_id}", response_model=ContentResponse)
async def update_content(
    content_id: int,
    data: ContentUpdate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(select(Content).where(Content.id == content_id))
    item = result.scalar_one_or_none()
    if not item:
        raise HTTPException(status_code=404, detail="Content not found")
    if current_user.role != UserRole.ADMIN and item.author_id != current_user.id:
        raise HTTPException(status_code=403, detail="Access denied")

    for field, value in data.model_dump(exclude_none=True).items():
        setattr(item, field, value)
    await db.flush()
    result2 = await db.execute(
        select(Content).options(selectinload(Content.circle), selectinload(Content.author))
        .where(Content.id == content_id)
    )
    return ContentResponse.model_validate(result2.scalar_one())


@router.delete("/{content_id}", status_code=204)
async def delete_content(
    content_id: int,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(select(Content).where(Content.id == content_id))
    item = result.scalar_one_or_none()
    if not item:
        raise HTTPException(status_code=404, detail="Content not found")
    if current_user.role != UserRole.ADMIN and item.author_id != current_user.id:
        raise HTTPException(status_code=403, detail="Access denied")
    await db.delete(item)


@router.post("/upload")
async def upload_file(
    file: UploadFile = File(...),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    if current_user.role not in (UserRole.TEACHER, UserRole.ADMIN):
        raise HTTPException(status_code=403, detail="Access denied")

    ext = (file.filename or "file").split(".")[-1].lower()
    filename = f"{uuid.uuid4().hex}.{ext}"
    path = os.path.join(settings.UPLOAD_DIR, "content", filename)
    os.makedirs(os.path.dirname(path), exist_ok=True)

    async with aiofiles.open(path, "wb") as f:
        await f.write(await file.read())

    return {"url": f"/uploads/content/{filename}"}

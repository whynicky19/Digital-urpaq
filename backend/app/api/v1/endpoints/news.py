from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from typing import Optional
from datetime import datetime
from app.db.session import get_db
from app.models.user import User, News, NewsType, UserRole
from app.core.deps import get_current_user, get_current_user_optional, require_admin
from app.schemas import NewsCreate, NewsUpdate, NewsResponse

router = APIRouter(prefix="/news", tags=["News"])


def strip_tz(dt: Optional[datetime]) -> Optional[datetime]:
    """Убираем timezone info — БД хранит TIMESTAMP WITHOUT TIME ZONE."""
    if dt is None:
        return None
    return dt.replace(tzinfo=None)


@router.get("/")
async def list_news(
    page: int = Query(1, ge=1),
    size: int = Query(10, ge=1, le=100),
    limit: int = Query(0, ge=0),
    news_type: Optional[NewsType] = Query(None, alias="type"),
    is_pinned: Optional[bool] = Query(None),
    db: AsyncSession = Depends(get_db),
    _: Optional[User] = Depends(get_current_user_optional),
):
    query = select(News).where(News.is_published == True)

    if news_type:
        query = query.where(News.type == news_type)
    if is_pinned is not None:
        query = query.where(News.is_pinned == is_pinned)

    query = query.order_by(News.is_pinned.desc(), News.published_at.desc())

    actual_size = limit if limit > 0 else size
    total = (await db.execute(select(func.count()).select_from(query.subquery()))).scalar()
    items = (await db.execute(query.offset((page - 1) * actual_size).limit(actual_size))).scalars().all()

    return {
        "items": [NewsResponse.model_validate(n) for n in items],
        "total": total,
        "page": page,
        "size": actual_size,
    }


@router.get("/{news_id}", response_model=NewsResponse)
async def get_news(news_id: int, db: AsyncSession = Depends(get_db)):
    result = await db.execute(select(News).where(News.id == news_id, News.is_published == True))
    item = result.scalar_one_or_none()
    if not item:
        raise HTTPException(status_code=404, detail="News not found")
    return item


@router.post("/", response_model=NewsResponse, status_code=201)
async def create_news(
    data: NewsCreate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    if current_user.role not in (UserRole.TEACHER, UserRole.ADMIN):
        raise HTTPException(status_code=403, detail="Access denied")

    payload = data.model_dump()
    # Убираем timezone — PostgreSQL TIMESTAMP WITHOUT TIME ZONE не принимает aware datetime
    payload["published_at"] = strip_tz(payload.get("published_at")) or datetime.utcnow()

    item = News(author_id=current_user.id, **payload)
    db.add(item)
    await db.flush()
    await db.refresh(item)
    return NewsResponse.model_validate(item)


@router.put("/{news_id}", response_model=NewsResponse)
async def update_news(
    news_id: int,
    data: NewsUpdate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(select(News).where(News.id == news_id))
    item = result.scalar_one_or_none()
    if not item:
        raise HTTPException(status_code=404, detail="News not found")
    if current_user.role not in (UserRole.TEACHER, UserRole.ADMIN):
        raise HTTPException(status_code=403, detail="Access denied")

    update_data = data.model_dump(exclude_none=True)
    if "published_at" in update_data:
        update_data["published_at"] = strip_tz(update_data["published_at"])

    for field, value in update_data.items():
        setattr(item, field, value)

    await db.flush()
    await db.refresh(item)
    return NewsResponse.model_validate(item)


@router.delete("/{news_id}", status_code=204)
async def delete_news(
    news_id: int,
    _: User = Depends(require_admin),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(select(News).where(News.id == news_id))
    item = result.scalar_one_or_none()
    if not item:
        raise HTTPException(status_code=404, detail="News not found")
    await db.delete(item)
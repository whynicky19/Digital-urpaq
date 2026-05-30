from fastapi import APIRouter, Depends, HTTPException, Query, UploadFile, File
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from sqlalchemy.orm import selectinload
from typing import Optional
import aiofiles, os, uuid
from app.db.session import get_db
from app.models.user import User, Circle, Enrollment, CircleDirection, CircleStatus
from app.core.deps import get_current_user, get_current_user_optional, require_admin
from app.schemas import CircleCreate, CircleUpdate, CircleResponse
from app.core.config import settings

router = APIRouter(prefix="/circles", tags=["Circles"])


def circle_to_response(circle: Circle) -> dict:
    enrolled_count = len([e for e in (circle.enrollments or []) if e.is_active])
    data = CircleResponse.model_validate(circle).model_dump()
    data["enrolled_count"] = enrolled_count
    return data


@router.get("/")
async def list_circles(
    page: int = Query(1, ge=1),
    size: int = Query(12, ge=1, le=100),
    search: str = Query(""),
    direction: Optional[CircleDirection] = Query(None),
    status: Optional[CircleStatus] = Query(None),
    age: Optional[int] = Query(None),
    db: AsyncSession = Depends(get_db),
    _: Optional[User] = Depends(get_current_user_optional),
):
    query = (
        select(Circle)
        .options(selectinload(Circle.teacher), selectinload(Circle.enrollments))
        .where(Circle.is_active == True)
    )
    if search:
        query = query.where(Circle.name.ilike(f"%{search}%"))
    if direction:
        query = query.where(Circle.direction == direction)
    if status:
        query = query.where(Circle.status == status)
    if age:
        query = query.where((Circle.age_min <= age) | (Circle.age_min == None))
        query = query.where((Circle.age_max >= age) | (Circle.age_max == None))

    count_q = select(func.count()).select_from(query.subquery())
    total = (await db.execute(count_q)).scalar()
    circles = (await db.execute(query.order_by(Circle.id.desc()).offset((page - 1) * size).limit(size))).scalars().all()

    return {
        "items": [circle_to_response(c) for c in circles],
        "total": total,
        "page": page,
        "size": size,
        "pages": (total + size - 1) // size if size else 1,
    }


@router.get("/my")
async def get_my_circles(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Circles for current user: teaching circles for teachers, enrolled for students."""
    if current_user.role in ("teacher", "admin"):
        result = await db.execute(
            select(Circle)
            .options(selectinload(Circle.teacher), selectinload(Circle.enrollments))
            .where(Circle.teacher_id == current_user.id, Circle.is_active == True)
        )
    else:
        result = await db.execute(
            select(Circle)
            .join(Enrollment, (Enrollment.circle_id == Circle.id) & (Enrollment.user_id == current_user.id) & (Enrollment.is_active == True))
            .options(selectinload(Circle.teacher), selectinload(Circle.enrollments))
            .where(Circle.is_active == True)
        )
    circles = result.scalars().all()
    return {"items": [circle_to_response(c) for c in circles], "total": len(circles)}


@router.get("/{circle_id}")
async def get_circle(circle_id: int, db: AsyncSession = Depends(get_db)):
    result = await db.execute(
        select(Circle)
        .options(selectinload(Circle.teacher), selectinload(Circle.enrollments))
        .where(Circle.id == circle_id, Circle.is_active == True)
    )
    circle = result.scalar_one_or_none()
    if not circle:
        raise HTTPException(status_code=404, detail="Circle not found")
    return circle_to_response(circle)


@router.post("/", status_code=201)
async def create_circle(
    data: CircleCreate,
    _: User = Depends(require_admin),
    db: AsyncSession = Depends(get_db),
):
    circle = Circle(**data.model_dump())
    db.add(circle)
    await db.flush()
    # Reload with relationships
    result = await db.execute(
        select(Circle)
        .options(selectinload(Circle.teacher), selectinload(Circle.enrollments))
        .where(Circle.id == circle.id)
    )
    circle = result.scalar_one()
    return circle_to_response(circle)


@router.put("/{circle_id}")
async def update_circle(
    circle_id: int,
    data: CircleUpdate,
    _: User = Depends(require_admin),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(select(Circle).where(Circle.id == circle_id))
    circle = result.scalar_one_or_none()
    if not circle:
        raise HTTPException(status_code=404, detail="Circle not found")

    update_data = data.model_dump(exclude_none=True)
    for field, value in update_data.items():
        setattr(circle, field, value)

    await db.flush()
    result2 = await db.execute(
        select(Circle)
        .options(selectinload(Circle.teacher), selectinload(Circle.enrollments))
        .where(Circle.id == circle_id)
    )
    circle = result2.scalar_one()
    return circle_to_response(circle)


@router.delete("/{circle_id}", status_code=204)
async def delete_circle(
    circle_id: int,
    _: User = Depends(require_admin),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(select(Circle).where(Circle.id == circle_id))
    circle = result.scalar_one_or_none()
    if not circle:
        raise HTTPException(status_code=404, detail="Circle not found")
    circle.is_active = False
    await db.flush()


@router.post("/{circle_id}/upload-image")
async def upload_circle_image(
    circle_id: int,
    file: UploadFile = File(...),
    _: User = Depends(require_admin),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(select(Circle).where(Circle.id == circle_id))
    circle = result.scalar_one_or_none()
    if not circle:
        raise HTTPException(status_code=404, detail="Circle not found")

    ext = (file.filename or "file").split(".")[-1].lower()
    if ext not in ["jpg", "jpeg", "png", "webp"]:
        raise HTTPException(status_code=400, detail="Only jpg, png, webp allowed")

    filename = f"circle_{circle_id}_{uuid.uuid4().hex}.{ext}"
    path = os.path.join(settings.UPLOAD_DIR, "circles", filename)
    os.makedirs(os.path.dirname(path), exist_ok=True)

    async with aiofiles.open(path, "wb") as f:
        await f.write(await file.read())

    circle.image_url = f"/uploads/circles/{filename}"
    await db.flush()
    return {"image_url": circle.image_url}

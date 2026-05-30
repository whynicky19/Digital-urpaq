from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from sqlalchemy.orm import selectinload
from typing import Optional
from app.db.session import get_db
from app.models.user import User, Application, ApplicationStatus, Circle, UserRole
from app.core.deps import get_current_user, require_admin
from app.schemas import ApplicationCreate, ApplicationStatusUpdate, ApplicationResponse

router = APIRouter(prefix="/applications", tags=["Applications"])


@router.get("/")
async def list_applications(
    page: int = Query(1, ge=1),
    size: int = Query(20, ge=1, le=100),
    status: Optional[ApplicationStatus] = None,
    circle_id: Optional[int] = None,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    query = select(Application).options(
        selectinload(Application.circle).selectinload(Circle.teacher),
        selectinload(Application.circle).selectinload(Circle.enrollments),
    )
    
    # Non-admins see only their own applications
    if current_user.role != UserRole.ADMIN:
        query = query.where(Application.user_id == current_user.id)
    
    if status:
        query = query.where(Application.status == status)
    if circle_id:
        query = query.where(Application.circle_id == circle_id)
    
    query = query.order_by(Application.created_at.desc())
    
    total = (await db.execute(select(func.count()).select_from(query.subquery()))).scalar()
    apps = (await db.execute(query.offset((page - 1) * size).limit(size))).scalars().all()
    
    return {
        "items": [ApplicationResponse.model_validate(a) for a in apps],
        "total": total,
        "page": page,
        "size": size,
        "pages": (total + size - 1) // size,
    }


@router.post("/", response_model=ApplicationResponse, status_code=201)
async def create_application(
    data: ApplicationCreate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    # Check circle exists and is open
    result = await db.execute(select(Circle).where(Circle.id == data.circle_id))
    circle = result.scalar_one_or_none()
    if not circle or not circle.is_active:
        raise HTTPException(status_code=404, detail="Circle not found")
    if circle.status != "open":
        raise HTTPException(status_code=400, detail="Circle is not accepting applications")
    
    # Check duplicate
    existing = await db.execute(
        select(Application).where(
            Application.user_id == current_user.id,
            Application.circle_id == data.circle_id,
            Application.status.in_(["new", "pending", "approved"]),
        )
    )
    if existing.scalar_one_or_none():
        raise HTTPException(status_code=400, detail="Application already submitted")
    
    app = Application(user_id=current_user.id, **data.model_dump())
    db.add(app)
    await db.flush()
    
    result2 = await db.execute(
        select(Application)
        .options(
            selectinload(Application.circle).selectinload(Circle.teacher),
            selectinload(Application.circle).selectinload(Circle.enrollments),
        )
        .where(Application.id == app.id)
    )
    return ApplicationResponse.model_validate(result2.scalar_one())


@router.get("/my")
async def get_my_applications(
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    """Get current user's applications."""
    query = (
        select(Application)
        .options(
            selectinload(Application.circle).selectinload(Circle.teacher),
            selectinload(Application.circle).selectinload(Circle.enrollments),
        )
        .where(Application.user_id == current_user.id)
        .order_by(Application.created_at.desc())
    )
    apps = (await db.execute(query)).scalars().all()
    return {"items": [ApplicationResponse.model_validate(a) for a in apps], "total": len(apps)}


@router.get("/{app_id}", response_model=ApplicationResponse)
async def get_application(
    app_id: int,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(
        select(Application)
        .options(
            selectinload(Application.circle).selectinload(Circle.teacher),
            selectinload(Application.circle).selectinload(Circle.enrollments),
        )
        .where(Application.id == app_id)
    )
    app = result.scalar_one_or_none()
    if not app:
        raise HTTPException(status_code=404, detail="Application not found")
    if current_user.role != UserRole.ADMIN and app.user_id != current_user.id:
        raise HTTPException(status_code=403, detail="Access denied")
    return app


@router.patch("/{app_id}/status", response_model=ApplicationResponse)
async def update_status(
    app_id: int,
    data: ApplicationStatusUpdate,
    _: User = Depends(require_admin),
    db: AsyncSession = Depends(get_db),
):
    result = await db.execute(
        select(Application)
        .options(
            selectinload(Application.circle).selectinload(Circle.teacher),
            selectinload(Application.circle).selectinload(Circle.enrollments),
        )
        .where(Application.id == app_id)
    )
    app = result.scalar_one_or_none()
    if not app:
        raise HTTPException(status_code=404, detail="Application not found")
    
    app.status = data.status
    if data.admin_comment:
        app.admin_comment = data.admin_comment
    
    await db.flush()
    await db.refresh(app)
    return app

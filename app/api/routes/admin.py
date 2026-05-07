from fastapi import APIRouter, Request, Depends
from fastapi.templating import Jinja2Templates
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy import func
from app.database.engine import get_db
from app.database.models import User, Conversion

router = APIRouter(prefix="/admin", tags=["admin"])
templates = Jinja2Templates(directory="app/api/templates")

@router.get("/")
async def admin_dashboard(request: Request, db: AsyncSession = Depends(get_db)):
    # Basic stats
    total_users = await db.scalar(select(func.count(User.id)))
    total_conversions = await db.scalar(select(func.count(Conversion.id)))
    
    recent_conversions = await db.execute(
        select(Conversion).order_by(Conversion.created_at.desc()).limit(10)
    )
    
    return templates.TemplateResponse("dashboard.html", {
        "request": request,
        "total_users": total_users,
        "total_conversions": total_conversions,
        "recent_conversions": recent_conversions.scalars().all()
    })

@router.get("/users")
async def admin_users(request: Request, db: AsyncSession = Depends(get_db)):
    users = await db.execute(select(User).order_by(User.created_at.desc()).limit(50))
    return templates.TemplateResponse("users.html", {
        "request": request,
        "users": users.scalars().all()
    })

@router.get("/conversions")
async def admin_conversions(request: Request, db: AsyncSession = Depends(get_db)):
    conversions = await db.execute(select(Conversion).order_by(Conversion.created_at.desc()).limit(50))
    return templates.TemplateResponse("conversions.html", {
        "request": request,
        "conversions": conversions.scalars().all()
    })

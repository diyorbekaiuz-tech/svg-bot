from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy import func
from app.database.engine import get_db
from app.database.models import Conversion, User

router = APIRouter(prefix="/api/stats", tags=["stats"])

@router.get("/summary")
async def get_summary_stats(db: AsyncSession = Depends(get_db)):
    users_count = await db.scalar(select(func.count(User.id)))
    conversions_count = await db.scalar(select(func.count(Conversion.id)))
    premium_users = await db.scalar(select(func.count(User.id)).where(User.is_premium == True))
    
    # Mode stats
    modes_result = await db.execute(
        select(Conversion.mode, func.count(Conversion.id))
        .group_by(Conversion.mode)
    )
    modes = {mode: count for mode, count in modes_result.all()}

    return {
        "total_users": users_count,
        "premium_users": premium_users,
        "total_conversions": conversions_count,
        "conversions_by_mode": modes
    }

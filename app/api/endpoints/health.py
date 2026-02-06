from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session
from typing import List
from app.database.session import get_db
from app.schemas.health_check import HealthCheckResponse
from app.models.health_check import HealthCheckResult

router = APIRouter(prefix="/health-checks", tags=["health-checks"])


@router.get("/{monitor_id}", response_model=List[HealthCheckResponse])
async def get_health_check_history(
    monitor_id: str,
    limit: int = 50,
    db: Session = Depends(get_db)
):
    """Get recent health check results for a monitor"""
    results = db.query(HealthCheckResult)\
        .filter(HealthCheckResult.monitor_id == monitor_id)\
        .order_by(HealthCheckResult.checked_at.desc())\
        .limit(limit)\
        .all()
    
    return results
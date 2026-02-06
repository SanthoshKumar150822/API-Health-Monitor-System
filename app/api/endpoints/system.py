from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import func
from app.database.session import get_db
from app.models.monitor import Monitor
from app.models.health_check import HealthCheckResult
from app.services.notification_service import NotificationService

router = APIRouter(prefix="/system", tags=["system"])


@router.get("/stats")
async def get_system_stats(db: Session = Depends(get_db)):
    """Get system statistics"""
    
    total_monitors = db.query(Monitor).count()
    active_monitors = db.query(Monitor).filter(Monitor.is_active == True).count()
    
    healthy_monitors = db.query(Monitor).filter(
        Monitor.current_status == "healthy",
        Monitor.is_active == True
    ).count()
    
    unhealthy_monitors = db.query(Monitor).filter(
        Monitor.current_status == "unhealthy",
        Monitor.is_active == True
    ).count()
    
    total_checks = db.query(HealthCheckResult).count()
    
    return {
        "total_monitors": total_monitors,
        "active_monitors": active_monitors,
        "healthy_monitors": healthy_monitors,
        "unhealthy_monitors": unhealthy_monitors,
        "total_checks_performed": total_checks,
    }


@router.post("/notifications/test")
async def test_notification(email: str):
    """Send a test notification"""
    service = NotificationService()
    result = service.send_test_notification(email)
    return result
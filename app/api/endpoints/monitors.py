from fastapi import APIRouter, Depends, HTTPException, status, Request
from sqlalchemy.orm import Session
from typing import List
from app.database.session import get_db
from app.api.auth import verify_api_key
from app.schemas.monitor import (
    MonitorCreate, 
    MonitorUpdate, 
    MonitorResponse,
    MonitorStatusResponse
)
from app.services.monitor_service import MonitorService
from app.main import limiter

router = APIRouter(prefix="/monitors", tags=["monitors"])


@router.post("/", response_model=MonitorResponse, status_code=status.HTTP_201_CREATED, dependencies=[Depends(verify_api_key)])
@limiter.limit("10/minute")
async def create_monitor(
    request: Request,
    monitor: MonitorCreate,
    db: Session = Depends(get_db)
):
    """Create a new API monitor"""
    service = MonitorService(db)
    return service.create_monitor(monitor)


@router.get("/", response_model=List[MonitorResponse])
async def list_monitors(
    skip: int = 0,
    limit: int = 100,
    user_email: str = None,
    db: Session = Depends(get_db)
):
    """List all monitors, optionally filter by user email"""
    service = MonitorService(db)
    return service.get_monitors(skip=skip, limit=limit, user_email=user_email)


@router.get("/{monitor_id}", response_model=MonitorResponse)
async def get_monitor(
    monitor_id: str,
    db: Session = Depends(get_db)
):
    """Get a specific monitor by ID"""
    service = MonitorService(db)
    monitor = service.get_monitor(monitor_id)
    if not monitor:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Monitor {monitor_id} not found"
        )
    return monitor


@router.put("/{monitor_id}", response_model=MonitorResponse, dependencies=[Depends(verify_api_key)])
async def update_monitor(
    monitor_id: str,
    monitor_update: MonitorUpdate,
    db: Session = Depends(get_db)
):
    """Update a monitor"""
    service = MonitorService(db)
    monitor = service.update_monitor(monitor_id, monitor_update)
    if not monitor:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Monitor {monitor_id} not found"
        )
    return monitor


@router.delete("/{monitor_id}", status_code=status.HTTP_204_NO_CONTENT, dependencies=[Depends(verify_api_key)])
async def delete_monitor(
    monitor_id: str,
    db: Session = Depends(get_db)
):
    """Delete a monitor"""
    service = MonitorService(db)
    success = service.delete_monitor(monitor_id)
    if not success:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Monitor {monitor_id} not found"
        )
    return None


@router.get("/{monitor_id}/status", response_model=MonitorStatusResponse)
async def get_monitor_status(
    monitor_id: str,
    db: Session = Depends(get_db)
):
    """Get current health status of a monitor"""
    service = MonitorService(db)
    monitor = service.get_monitor(monitor_id)
    if not monitor:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Monitor {monitor_id} not found"
        )
    return MonitorStatusResponse(
        monitor_id=monitor.id,
        name=monitor.name,
        current_status=monitor.current_status,
        last_check_at=monitor.last_check_at,
        consecutive_failures=monitor.consecutive_failures
    )
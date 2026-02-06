from sqlalchemy.orm import Session
from app.models.monitor import Monitor
from app.schemas.monitor import MonitorCreate, MonitorUpdate
from typing import List, Optional


class MonitorService:
    def __init__(self, db: Session):
        self.db = db
    
    def create_monitor(self, monitor_data: MonitorCreate) -> Monitor:
        """Create a new monitor"""
        monitor = Monitor(**monitor_data.model_dump())
        self.db.add(monitor)
        self.db.commit()
        self.db.refresh(monitor)
        return monitor
    
    def get_monitors(
        self, 
        skip: int = 0, 
        limit: int = 100,
        user_email: Optional[str] = None
    ) -> List[Monitor]:
        """Get all monitors with optional filtering"""
        query = self.db.query(Monitor)
        
        if user_email:
            query = query.filter(Monitor.user_email == user_email)
        
        return query.offset(skip).limit(limit).all()
    
    def get_monitor(self, monitor_id: str) -> Optional[Monitor]:
        """Get a specific monitor"""
        return self.db.query(Monitor).filter(Monitor.id == monitor_id).first()
    
    def update_monitor(
        self, 
        monitor_id: str, 
        monitor_update: MonitorUpdate
    ) -> Optional[Monitor]:
        """Update a monitor"""
        monitor = self.get_monitor(monitor_id)
        if not monitor:
            return None
        
        update_data = monitor_update.model_dump(exclude_unset=True)
        for field, value in update_data.items():
            setattr(monitor, field, value)
        
        self.db.commit()
        self.db.refresh(monitor)
        return monitor
    
    def delete_monitor(self, monitor_id: str) -> bool:
        """Delete a monitor"""
        monitor = self.get_monitor(monitor_id)
        if not monitor:
            return False
        
        self.db.delete(monitor)
        self.db.commit()
        return True
    
    def get_active_monitors_due_for_check(self) -> List[Monitor]:
        """Get monitors that need to be checked (used by worker)"""
        from sqlalchemy import or_
        from datetime import datetime, timedelta
        
        now = datetime.utcnow()
        
        # Get monitors that:
        # 1. Are active
        # 2. Haven't been checked yet OR last check + interval has passed
        monitors = self.db.query(Monitor).filter(
            Monitor.is_active == True,
            or_(
                Monitor.last_check_at == None,
                Monitor.last_check_at + func.make_interval(secs=Monitor.check_interval) <= now
            )
        ).all()
        
        return monitors
from sqlalchemy import Column, String, Integer, DateTime, Text, ForeignKey, Float
from sqlalchemy.sql import func
from app.database.base import Base
import uuid


class HealthCheckResult(Base):
    __tablename__ = "health_check_results"
    
    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    monitor_id = Column(String, ForeignKey("monitors.id", ondelete="CASCADE"), nullable=False)
    
    # Check result
    status = Column(String(20), nullable=False)  # healthy, unhealthy
    status_code = Column(Integer, nullable=True)
    response_time_ms = Column(Float, nullable=True)
    error_message = Column(Text, nullable=True)
    
    # Timestamp
    checked_at = Column(DateTime, server_default=func.now())
    
    def __repr__(self):
        return f"<HealthCheck {self.monitor_id} - {self.status}>"
from sqlalchemy import Column, String, Integer, Boolean, DateTime, Text
from sqlalchemy.sql import func
from app.database.base import Base
import uuid


class Monitor(Base):
    __tablename__ = "monitors"
    
    id = Column(String, primary_key=True, default=lambda: str(uuid.uuid4()))
    name = Column(String(255), nullable=False)
    endpoint_url = Column(Text, nullable=False)
    http_method = Column(String(10), default="GET")
    
    # Check configuration
    check_interval = Column(Integer, default=60)  # seconds
    timeout = Column(Integer, default=10)  # seconds
    expected_status_code = Column(Integer, default=200)
    expected_response_body = Column(Text, nullable=True)
    
    # Headers (stored as JSON string)
    headers = Column(Text, nullable=True)
    
    # User info
    user_email = Column(String(255), nullable=False)
    
    # Status
    is_active = Column(Boolean, default=True)
    current_status = Column(String(20), default="unknown")  # healthy, unhealthy, unknown
    last_check_at = Column(DateTime, nullable=True)
    consecutive_failures = Column(Integer, default=0)
    
    # Timestamps
    created_at = Column(DateTime, server_default=func.now())
    updated_at = Column(DateTime, server_default=func.now(), onupdate=func.now())
    
    def __repr__(self):
        return f"<Monitor {self.name} - {self.endpoint_url}>"
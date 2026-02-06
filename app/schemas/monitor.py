from pydantic import BaseModel, HttpUrl, EmailStr, Field
from typing import Optional
from datetime import datetime


class MonitorBase(BaseModel):
    name: str = Field(..., min_length=1, max_length=255)
    endpoint_url: str
    http_method: str = "GET"
    check_interval: int = Field(60, ge=30, le=3600)  # 30s to 1hr
    timeout: int = Field(10, ge=5, le=60)
    expected_status_code: int = Field(200, ge=100, le=599)
    expected_response_body: Optional[str] = None
    headers: Optional[str] = None
    user_email: EmailStr


class MonitorCreate(MonitorBase):
    pass


class MonitorUpdate(BaseModel):
    name: Optional[str] = None
    endpoint_url: Optional[str] = None
    http_method: Optional[str] = None
    check_interval: Optional[int] = Field(None, ge=30, le=3600)
    timeout: Optional[int] = Field(None, ge=5, le=60)
    expected_status_code: Optional[int] = Field(None, ge=100, le=599)
    expected_response_body: Optional[str] = None
    headers: Optional[str] = None
    is_active: Optional[bool] = None


class MonitorResponse(MonitorBase):
    id: str
    is_active: bool
    current_status: str
    last_check_at: Optional[datetime]
    consecutive_failures: int
    created_at: datetime
    updated_at: datetime
    
    class Config:
        from_attributes = True


class MonitorStatusResponse(BaseModel):
    monitor_id: str
    name: str
    current_status: str
    last_check_at: Optional[datetime]
    consecutive_failures: int
    
    class Config:
        from_attributes = True
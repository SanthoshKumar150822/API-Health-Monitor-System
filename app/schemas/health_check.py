from pydantic import BaseModel
from typing import Optional
from datetime import datetime


class HealthCheckResponse(BaseModel):
    id: str
    monitor_id: str
    status: str
    status_code: Optional[int]
    response_time_ms: Optional[float]
    error_message: Optional[str]
    checked_at: datetime
    
    class Config:
        from_attributes = True
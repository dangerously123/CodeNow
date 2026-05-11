from typing import Optional, Dict
from pydantic import BaseModel
from datetime import datetime

class PortSwitchLogCreate(BaseModel):
    user_id: Optional[int] = None
    user_name: Optional[str] = None
    user_role: Optional[str] = None
    source_port: str
    target_port: str
    success: bool = True
    error_message: Optional[str] = None
    device_info: Optional[Dict] = None

class PortSwitchLogResponse(BaseModel):
    id: int
    user_id: Optional[int]
    user_name: Optional[str]
    user_role: Optional[str]
    source_port: str
    target_port: str
    success: bool
    error_message: Optional[str]
    device_info: Optional[Dict]
    created_at: datetime
    
    class Config:
        orm_mode = True
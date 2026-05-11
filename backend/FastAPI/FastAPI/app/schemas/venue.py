from typing import Optional, List
from pydantic import BaseModel
from datetime import time, datetime


class VenueBase(BaseModel):
    """场馆基础模型"""
    name: str
    type: str
    address: Optional[str] = None
    phone: Optional[str] = None
    description: Optional[str] = None
    capacity: int = 0


class VenueCreate(VenueBase):
    """创建场馆模型"""
    open_time_mon: Optional[time] = None
    close_time_mon: Optional[time] = None
    open_time_tue: Optional[time] = None
    close_time_tue: Optional[time] = None
    open_time_wed: Optional[time] = None
    close_time_wed: Optional[time] = None
    open_time_thu: Optional[time] = None
    close_time_thu: Optional[time] = None
    open_time_fri: Optional[time] = None
    close_time_fri: Optional[time] = None
    open_time_sat: Optional[time] = None
    close_time_sat: Optional[time] = None
    open_time_sun: Optional[time] = None
    close_time_sun: Optional[time] = None


class VenueUpdate(VenueBase):
    """更新场馆模型"""
    type: str
    open_time_mon: Optional[time] = None
    close_time_mon: Optional[time] = None
    open_time_tue: Optional[time] = None
    close_time_tue: Optional[time] = None
    open_time_wed: Optional[time] = None
    close_time_wed: Optional[time] = None
    open_time_thu: Optional[time] = None
    close_time_thu: Optional[time] = None
    open_time_fri: Optional[time] = None
    close_time_fri: Optional[time] = None
    open_time_sat: Optional[time] = None
    close_time_sat: Optional[time] = None
    open_time_sun: Optional[time] = None
    close_time_sun: Optional[time] = None


class VenueResponse(VenueBase):
    """场馆响应模型"""
    id: int
    open_time_mon: Optional[time] = None
    close_time_mon: Optional[time] = None
    open_time_tue: Optional[time] = None
    close_time_tue: Optional[time] = None
    open_time_wed: Optional[time] = None
    close_time_wed: Optional[time] = None
    open_time_thu: Optional[time] = None
    close_time_thu: Optional[time] = None
    open_time_fri: Optional[time] = None
    close_time_fri: Optional[time] = None
    open_time_sat: Optional[time] = None
    close_time_sat: Optional[time] = None
    open_time_sun: Optional[time] = None
    close_time_sun: Optional[time] = None
    is_active: bool
    created_at: datetime
    updated_at: Optional[datetime] = None

    class Config:
        from_attributes = True


class VenueStats(BaseModel):
    """场馆统计模型"""
    venue_id: int
    venue_name: str
    today_reservations: int
    week_reservations: int
    month_reservations: int
    total_capacity: int


class VenueFacilityBase(BaseModel):
    """场馆设施基础模型"""
    name: str
    description: Optional[str] = None


class VenueFacilityCreate(VenueFacilityBase):
    """创建场馆设施模型"""
    venue_id: int


class VenueFacilityUpdate(VenueFacilityBase):
    """更新场馆设施模型"""
    is_active: Optional[bool] = None


class VenueFacility(VenueFacilityBase):
    """场馆设施模型"""
    id: int
    venue_id: int
    is_active: bool
    created_at: datetime

    class Config:
        from_attributes = True

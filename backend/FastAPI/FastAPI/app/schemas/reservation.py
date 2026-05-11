from pydantic import BaseModel, Field, EmailStr, field_validator
from datetime import date, time, datetime
from typing import Optional, List, Union
import re


class ReservationBase(BaseModel):
    user_name: str = Field(..., description="用户姓名")
    contact_phone: str = Field(..., description="联系方式")
    service_type: str = Field(..., description="服务类型: pingpong, badminton, barber, basketball, football, swimming, tennis, gym, table_tennis, beauty, massage, laundry, reading, meeting, activity, classroom, music, dance, zixishi")
    service_name: Optional[str] = Field(None, description="服务名称，若未提供则根据服务类型自动填充")
    reservation_date: date = Field(..., description="预约日期")
    reservation_time: str = Field(..., description="预约时间，格式: HH:MM")
    service_duration: Optional[Union[float, int]] = Field(None, description="服务时长(小时)，默认为1小时")
    special_request: Optional[str] = Field(None, description="特殊需求描述")
    
    @field_validator('reservation_time')
    @classmethod
    def validate_reservation_time(cls, v):
        # 接受 HH:MM 或 HH:MM:SS 格式
        hhmm_pattern = re.compile(r'^\d{2}:\d{2}$')
        hhmms_pattern = re.compile(r'^\d{2}:\d{2}:\d{2}$')
        
        if hhmms_pattern.match(v):
            return v[:5]
        elif hhmm_pattern.match(v):
            return v
        else:
            raise ValueError(f"Invalid time format: {v}. Expected HH:MM or HH:MM:SS")
    
    @field_validator('service_duration')
    @classmethod
    def validate_service_duration(cls, v):
        # 如果为 None，返回默认值 1.0 小时
        if v is None:
            return 1.0
        # 确保转换为 float
        return float(v)


class ReservationCreate(ReservationBase):
    pass


class ReservationCreateBatch(BaseModel):
    reservations: List[ReservationCreate] = Field(..., description="批量预约列表")


class ReservationUpdate(BaseModel):
    status: Optional[str] = Field(None, description="预约状态: pending, confirmed, cancelled")
    user_name: Optional[str] = Field(None, description="用户姓名")
    contact_phone: Optional[str] = Field(None, description="联系方式")
    special_request: Optional[str] = Field(None, description="特殊需求描述")


class ReservationInDB(ReservationBase):
    id: int
    status: str
    user_id: int
    created_at: datetime
    updated_at: Optional[datetime]

    class Config:
        from_attributes = True


class ReservationResponse(ReservationInDB):
    pass


class ReservationQueryParams(BaseModel):
    user_id: Optional[int] = Field(None, description="用户ID")
    start_date: Optional[date] = Field(None, description="开始日期")
    end_date: Optional[date] = Field(None, description="结束日期")
    service_type: Optional[str] = Field(None, description="服务类型")
    status: Optional[str] = Field(None, description="预约状态")
    skip: int = Field(0, ge=0, description="跳过记录数")
    limit: int = Field(100, ge=1, le=1000, description="返回记录数")

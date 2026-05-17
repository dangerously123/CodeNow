from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any
from datetime import datetime


class ReportItem(BaseModel):
    name: str = Field(..., description="检测项目名称")
    result: str = Field(..., description="检测结果")


class FoodSafetyReportCreate(BaseModel):
    operator: Optional[str] = Field(None, description="操作人")
    operation_time: Optional[datetime] = Field(None, description="操作时间")
    image: Optional[str] = Field(None, description="图片URL")


class FoodSafetyReportResponse(BaseModel):
    id: int
    operator: Optional[str] = None
    operation_time: Optional[datetime] = None
    image: Optional[str] = None
    created_at: datetime
    updated_at: Optional[datetime] = None
    
    model_config = {"from_attributes": True}


class FoodSampleRecordCreate(BaseModel):
    operator: Optional[str] = Field(None, description="操作人")
    operation_time: Optional[datetime] = Field(None, description="操作时间")
    image: Optional[str] = Field(None, description="图片URL")


class FoodSampleRecordResponse(BaseModel):
    id: int
    operator: Optional[str] = None
    operation_time: Optional[datetime] = None
    image: Optional[str] = None
    created_at: datetime
    updated_at: Optional[datetime] = None
    
    model_config = {"from_attributes": True}


class FoodTraceRecordCreate(BaseModel):
    operator: Optional[str] = Field(None, description="操作人")
    operation_time: Optional[datetime] = Field(None, description="操作时间")
    image: Optional[str] = Field(None, description="图片URL")


class FoodTraceRecordResponse(BaseModel):
    id: int
    operator: Optional[str] = None
    operation_time: Optional[datetime] = None
    image: Optional[str] = None
    created_at: datetime
    updated_at: Optional[datetime] = None
    
    model_config = {"from_attributes": True}


class ImportResponse(BaseModel):
    success: bool
    success_count: int
    failed_count: int
    message: Optional[str] = None
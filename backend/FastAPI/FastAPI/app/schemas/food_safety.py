from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any
from datetime import datetime


class ReportItem(BaseModel):
    name: str = Field(..., description="检测项目名称")
    result: str = Field(..., description="检测结果")


class FoodSafetyReportCreate(BaseModel):
    title: str = Field(..., description="报告标题")
    report_date: datetime = Field(..., description="检测日期")
    status: str = Field("合格", description="检测状态")
    items: Optional[List[ReportItem]] = Field(None, description="检测项目列表")


class FoodSafetyReportResponse(BaseModel):
    id: int
    title: str
    report_date: datetime
    status: str
    items: Optional[List[Dict[str, str]]] = None
    created_at: datetime
    updated_at: Optional[datetime] = None
    
    model_config = {"from_attributes": True}


class FoodSampleRecordCreate(BaseModel):
    food_name: str = Field(..., description="食品名称")
    sample_time: datetime = Field(..., description="留样时间")
    storage_location: str = Field(..., description="存放位置")
    expiry_time: datetime = Field(..., description="有效期至")
    operator: str = Field(..., description="操作人")


class FoodSampleRecordResponse(BaseModel):
    id: int
    food_name: str
    sample_time: datetime
    storage_location: str
    expiry_time: datetime
    operator: str
    created_at: datetime
    updated_at: Optional[datetime] = None
    
    model_config = {"from_attributes": True}


class FoodTraceRecordCreate(BaseModel):
    food_name: str = Field(..., description="食材名称")
    origin: str = Field(..., description="产地")
    supplier: str = Field(..., description="供应商")
    batch: str = Field(..., description="批次号")
    arrival_date: datetime = Field(..., description="到货日期")
    certificate: Optional[str] = Field("已上传", description="证书状态")
    certificate_url: Optional[str] = Field(None, description="证书文件URL")


class FoodTraceRecordResponse(BaseModel):
    id: int
    food_name: str
    origin: str
    supplier: str
    batch: str
    arrival_date: datetime
    certificate: Optional[str]
    certificate_url: Optional[str]
    created_at: datetime
    updated_at: Optional[datetime] = None
    
    model_config = {"from_attributes": True}


class ImportResponse(BaseModel):
    success: bool
    success_count: int
    failed_count: int
    message: Optional[str] = None
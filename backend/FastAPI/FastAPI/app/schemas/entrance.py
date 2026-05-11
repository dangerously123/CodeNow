from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime


class EntranceBase(BaseModel):
    name: str = Field(..., description="入口名称")
    code: str = Field(..., description="入口编码")
    type: str = Field("gate", description="入口类型(gate/unit/other)")
    sort_order: int = Field(0, description="排序序号")
    description: Optional[str] = Field(None, description="入口描述")


class EntranceCreate(EntranceBase):
    pass


class EntranceUpdate(EntranceBase):
    name: Optional[str] = Field(None, description="入口名称")
    code: Optional[str] = Field(None, description="入口编码")
    type: Optional[str] = Field(None, description="入口类型")
    sort_order: Optional[int] = Field(None, description="排序序号")
    description: Optional[str] = Field(None, description="入口描述")


class EntranceResponse(BaseModel):
    id: int
    name: str
    code: str
    type: str
    sort_order: int
    description: Optional[str]
    created_at: datetime
    updated_at: Optional[datetime]
    
    class Config:
        from_attributes = True

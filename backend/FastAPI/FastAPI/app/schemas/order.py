from pydantic import BaseModel, Field
from typing import List, Optional
from datetime import datetime
from app.models.order import OrderStatus, CommentType
from app.models.user import UserRole, UserStatus


class UserBase(BaseModel):
    username: str
    role: str
    is_active: bool


class UserResponse(UserBase):
    id: int
    email: Optional[str] = None
    nickname: Optional[str] = None
    phone: Optional[str] = None
    avatar_url: Optional[str] = None
    created_at: datetime
    updated_at: Optional[datetime] = None
    binding_completed: bool
    status: str
    
    class Config:
        from_attributes = True


class TokenResponse(BaseModel):
    access_token: str
    token_type: str
    user: UserResponse
    redirect_url: str


class WorkOrderBase(BaseModel):
    title: str = Field(..., min_length=1, max_length=200)
    description: Optional[str] = Field(None, max_length=500)
    images: Optional[List[str]] = []


class WorkOrderCreate(WorkOrderBase):
    # 添加经纬度字段，设为必填并验证范围
    latitude: float = Field(..., ge=-90, le=90, description="纬度，范围-90至90")
    longitude: float = Field(..., ge=-180, le=180, description="经度，范围-180至180")


class WorkOrderUpdate(BaseModel):
    title: Optional[str] = Field(None, min_length=1, max_length=200)
    description: Optional[str] = Field(None, min_length=1)
    images: Optional[List[str]] = None


class WorkOrderResponse(WorkOrderBase):
    id: int
    reporter_id: int
    assigned_to: Optional[int] = None
    status: OrderStatus
    reject_reason: Optional[str] = None
    # 添加经纬度字段
    latitude: float
    longitude: float
    created_at: datetime
    updated_at: Optional[datetime] = None
    
    class Config:
        from_attributes = True


class CommentBase(BaseModel):
    content: str = Field(..., min_length=1)
    images: Optional[List[str]] = []


class CommentCreate(CommentBase):
    pass


class CommentResponse(CommentBase):
    id: int
    order_id: int
    sender_id: int
    type: CommentType
    created_at: datetime
    
    class Config:
        from_attributes = True


class ReviewBase(BaseModel):
    rating: int = Field(..., ge=1, le=5)
    comment: Optional[str] = None


class ReviewCreate(ReviewBase):
    pass


class ReviewResponse(ReviewBase):
    id: int
    order_id: int
    created_at: datetime
    
    class Config:
        from_attributes = True


class StatusUpdate(BaseModel):
    status: OrderStatus
    reject_reason: Optional[str] = None

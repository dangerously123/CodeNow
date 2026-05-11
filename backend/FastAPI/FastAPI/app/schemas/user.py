from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime
from app.models.user import UserRole, UserStatus


class UserBase(BaseModel):
    nickname: Optional[str] = None
    avatar_url: Optional[str] = None
    phone: Optional[str] = None


class UserCreate(UserBase):
    openid: str
    unionid: Optional[str] = None


class UserUpdate(BaseModel):
    nickname: Optional[str] = None
    username: Optional[str] = None
    role: Optional[str] = None
    avatar_url: Optional[str] = None
    phone: Optional[str] = None
    house_number: Optional[str] = None
    employee_number: Optional[str] = None
    building: Optional[str] = None
    unit: Optional[str] = None
    room: Optional[str] = None


class UserBindInfo(BaseModel):
    phone: str = Field(..., min_length=11, max_length=11, description="手机号")
    house_number: Optional[str] = Field(None, description="户号")
    employee_number: Optional[str] = Field(None, description="工号")
    building: Optional[str] = Field(None, description="楼栋")
    unit: Optional[str] = Field(None, description="单元")
    room: Optional[str] = Field(None, description="房间号")


class UserResponse(UserBase):
    id: int
    openid: str
    unionid: Optional[str] = None
    role: UserRole
    status: UserStatus
    house_number: Optional[str] = None
    employee_number: Optional[str] = None
    building: Optional[str] = None
    unit: Optional[str] = None
    room: Optional[str] = None
    is_first_login: bool
    binding_completed: bool
    subscribe_notifications: bool
    created_at: datetime
    last_login_at: Optional[datetime] = None
    redirect_path: Optional[str] = None
    
    class Config:
        from_attributes = True


class UserProfileResponse(UserResponse):
    pass


class WechatLoginRequest(BaseModel):
    code: str = Field(..., description="微信登录临时凭证")


class WechatOneClickLoginRequest(BaseModel):
    """微信一键登录请求"""
    code: str = Field(..., description="微信登录临时凭证")
    nickname: Optional[str] = Field(None, description="微信用户昵称")
    avatar_url: Optional[str] = Field(None, description="微信用户头像URL")


class WechatLoginResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    expires_in: int
    user: UserResponse
    is_first_login: bool
    binding_completed: bool


class TokenPayload(BaseModel):
    sub: Optional[int] = None
    openid: Optional[str] = None
    exp: Optional[datetime] = None

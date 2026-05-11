from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any
from datetime import datetime
from app.models.notification import NotificationType, NotificationStatus


class NotificationCreate(BaseModel):
    user_id: int = Field(..., description="接收用户ID")
    type: NotificationType = Field(..., description="通知类型")
    title: str = Field(..., max_length=200, description="通知标题")
    content: str = Field(..., description="通知内容")
    business_type: Optional[str] = Field(None, description="业务类型")
    business_id: Optional[int] = Field(None, description="业务ID")
    extra_data: Optional[Dict[str, Any]] = Field(None, description="扩展数据")
    template_id: Optional[str] = Field(None, description="微信模板ID")


class NotificationResponse(BaseModel):
    id: int
    type: NotificationType
    title: str
    content: str
    business_type: Optional[str] = None
    business_id: Optional[int] = None
    extra_data: Optional[Dict[str, Any]] = None
    status: NotificationStatus
    read_at: Optional[datetime] = None
    wechat_sent: bool
    created_at: datetime
    
    class Config:
        from_attributes = True


class NotificationListResponse(BaseModel):
    id: int
    type: NotificationType
    title: str
    status: NotificationStatus
    created_at: datetime
    
    class Config:
        from_attributes = True


class NotificationUnreadCount(BaseModel):
    total: int
    by_type: Dict[str, int]


class NotificationMarkRead(BaseModel):
    notification_ids: Optional[List[int]] = Field(None, description="要标记为已读的通知ID列表，为空则标记所有")


class WechatSubscribeRequest(BaseModel):
    subscribe: bool = Field(..., description="是否订阅微信通知")

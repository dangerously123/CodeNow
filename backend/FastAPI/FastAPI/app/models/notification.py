from sqlalchemy import Column, Integer, String, DateTime, Enum, Text, ForeignKey, Boolean, JSON
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from app.db.database import Base
import enum


class NotificationType(str, enum.Enum):
    feedback_update = "feedback_update"      # 报修进度更新
    appointment = "appointment"              # 预约成功/提醒
    order_status = "order_status"            # 订单状态变更
    system_notice = "system_notice"          # 系统公告
    

class NotificationStatus(str, enum.Enum):
    unread = "unread"                        # 未读
    read = "read"                            # 已读
    deleted = "deleted"                      # 已删除


class Notification(Base):
    __tablename__ = "notifications"
    
    id = Column(Integer, primary_key=True, index=True)
    
    # 接收用户
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, comment="接收用户ID")
    user = relationship("User", lazy="selectin")
    
    # 通知类型和内容
    type = Column(Enum(NotificationType), nullable=False, comment="通知类型")
    title = Column(String(200), nullable=False, comment="通知标题")
    content = Column(Text, nullable=False, comment="通知内容")
    
    # 关联业务
    business_type = Column(String(50), nullable=True, comment="业务类型")
    business_id = Column(Integer, nullable=True, comment="业务ID")
    
    # 扩展数据
    extra_data = Column(JSON, nullable=True, comment="扩展数据")
    
    # 微信订阅消息
    template_id = Column(String(100), nullable=True, comment="微信模板ID")
    wechat_message_id = Column(String(100), nullable=True, comment="微信消息ID")
    wechat_sent = Column(Boolean, default=False, comment="是否已发送微信通知")
    wechat_sent_at = Column(DateTime(timezone=True), nullable=True, comment="微信通知发送时间")
    
    # 状态
    status = Column(Enum(NotificationStatus), default=NotificationStatus.unread, comment="通知状态")
    read_at = Column(DateTime(timezone=True), nullable=True, comment="阅读时间")
    
    # 时间戳
    created_at = Column(DateTime(timezone=True), server_default=func.now(), comment="创建时间")
    
    def __repr__(self):
        return f"<Notification(id={self.id}, user_id={self.user_id}, type={self.type})>"

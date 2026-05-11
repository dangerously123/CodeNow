from sqlalchemy import Column, Integer, String, DateTime, Text, Boolean, Enum, ForeignKey
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from app.db.database import Base
import enum


class AnnouncementStatus(str, enum.Enum):
    draft = "draft"                # 草稿
    published = "published"        # 已发布
    archived = "archived"          # 已归档


class Announcement(Base):
    __tablename__ = "announcements"
    
    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(200), nullable=False, comment="公告标题")
    content = Column(Text, nullable=False, comment="公告内容")
    summary = Column(String(500), nullable=True, comment="摘要")
    images = Column(String(2000), nullable=True, comment="图片URL，用逗号分隔")
    
    # 发布信息
    author_id = Column(Integer, ForeignKey("users.id"), nullable=False, comment="发布人ID")
    author = relationship("User", lazy="selectin")
    
    # 状态
    status = Column(Enum(AnnouncementStatus), default=AnnouncementStatus.published, comment="状态")
    is_top = Column(Boolean, default=False, comment="是否置顶")
    whitelist_only = Column(Boolean, default=False, comment="是否仅白名单用户可见")
    
    # 时间
    published_at = Column(DateTime(timezone=True), server_default=func.now(), comment="发布时间")
    created_at = Column(DateTime(timezone=True), server_default=func.now(), comment="创建时间")
    updated_at = Column(DateTime(timezone=True), onupdate=func.now(), comment="更新时间")
    
    def __repr__(self):
        return f"<Announcement(id={self.id}, title={self.title})>"

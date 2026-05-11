from sqlalchemy import Column, Integer, String, DateTime, Boolean, ForeignKey
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship
from app.db.database import Base


class Whitelist(Base):
    __tablename__ = "whitelist"
    
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=True, comment="用户ID（可为空）")
    phone = Column(String(20), nullable=False, comment="手机号（必填）")
    status = Column(String(20), default="pending", comment="状态：pending/active")
    created_at = Column(DateTime(timezone=True), server_default=func.now(), comment="创建时间")
    created_by = Column(Integer, ForeignKey("users.id"), nullable=True, comment="创建人ID")
    
    user = relationship("User", foreign_keys=[user_id], lazy="selectin")
    creator = relationship("User", foreign_keys=[created_by], lazy="selectin")
    
    def __repr__(self):
        return f"<Whitelist(id={self.id}, user_id={self.user_id}, phone={self.phone}, status={self.status})>"


class SystemSettings(Base):
    __tablename__ = "system_settings"
    
    id = Column(Integer, primary_key=True, index=True)
    key = Column(String(50), unique=True, nullable=False, comment="配置键名")
    value = Column(String(500), nullable=False, comment="配置值")
    description = Column(String(200), nullable=True, comment="配置说明")
    created_at = Column(DateTime(timezone=True), server_default=func.now(), comment="创建时间")
    updated_at = Column(DateTime(timezone=True), onupdate=func.now(), comment="更新时间")
    
    def __repr__(self):
        return f"<SystemSettings(key={self.key}, value={self.value})>"
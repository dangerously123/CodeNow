from sqlalchemy import Column, Integer, String, Boolean, DateTime, Text, JSON
from sqlalchemy.sql import func
from app.db.database import Base

class PortSwitchLog(Base):
    """端口切换日志模型"""
    __tablename__ = "port_switch_logs"
    
    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    user_id = Column(Integer, index=True, nullable=True, comment="用户ID")
    user_name = Column(String(100), nullable=True, comment="用户名")
    user_role = Column(String(50), nullable=True, comment="用户角色")
    source_port = Column(String(50), nullable=False, comment="源端口")
    target_port = Column(String(50), nullable=False, comment="目标端口")
    success = Column(Boolean, default=True, comment="是否成功")
    error_message = Column(Text, nullable=True, comment="错误信息")
    device_info = Column(JSON, nullable=True, comment="设备信息")
    created_at = Column(DateTime(timezone=True), server_default=func.now(), comment="创建时间")
    
    def __repr__(self):
        return f"<PortSwitchLog(id={self.id}, user_id={self.user_id}, source={self.source_port}, target={self.target_port})>"
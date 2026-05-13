from sqlalchemy import Column, Integer, String, DateTime, Text, JSON, Enum, ForeignKey
from sqlalchemy.sql import func
from app.db.database import Base
import enum


class LogAction(str, enum.Enum):
    """操作类型枚举"""
    CREATE = "create"      # 创建
    UPDATE = "update"      # 更新
    DELETE = "delete"      # 删除
    ASSIGN_ROLE = "assign_role"  # 分配角色
    CHANGE_ROLE = "change_role"  # 变更角色
    LOGIN = "login"        # 登录
    LOGOUT = "logout"      # 退出
    ACCESS = "access"      # 访问


class AuditLog(Base):
    """操作日志模型"""
    __tablename__ = "audit_logs"
    
    id = Column(Integer, primary_key=True, index=True)
    
    # 操作人
    user_id = Column(Integer, ForeignKey("users.id"), nullable=True, comment="操作人ID")
    username = Column(String(100), nullable=True, comment="操作人姓名")
    
    # 操作信息（匹配数据库schema）
    action = Column(String(100), nullable=False, comment="操作类型")
    module = Column(String(50), nullable=True, comment="操作模块")
    target_id = Column(Integer, nullable=True, comment="操作目标ID")
    target_name = Column(String(200), nullable=True, comment="操作目标名称")
    
    # 操作详情
    detail = Column(JSON, nullable=True, comment="操作详情")
    ip_address = Column(String(50), nullable=True, comment="IP地址")
    
    # 时间戳
    created_at = Column(DateTime(timezone=True), server_default=func.now(), comment="创建时间")
    
    def __repr__(self):
        return f"<AuditLog(id={self.id}, action={self.action}, module={self.module}, target_id={self.target_id})>"

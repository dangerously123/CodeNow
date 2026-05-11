from sqlalchemy import Column, Integer, String, DateTime, Text, JSON, Enum, ForeignKey, Boolean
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
    username = Column(String(50), nullable=True, comment="操作人用户名")
    
    # 操作信息
    action = Column(Enum(LogAction), nullable=False, comment="操作类型")
    resource_type = Column(String(50), nullable=False, comment="资源类型")
    resource_id = Column(Integer, nullable=True, comment="资源ID")
    resource_name = Column(String(100), nullable=True, comment="资源名称")
    
    # 操作详情
    old_value = Column(JSON, nullable=True, comment="旧值")
    new_value = Column(JSON, nullable=True, comment="新值")
    ip_address = Column(String(50), nullable=True, comment="IP地址")
    user_agent = Column(Text, nullable=True, comment="用户代理")
    
    # 操作结果
    success = Column(Boolean, default=True, comment="操作是否成功")
    error_message = Column(Text, nullable=True, comment="错误信息")
    
    # 时间戳
    created_at = Column(DateTime(timezone=True), server_default=func.now(), comment="操作时间")
    
    def __repr__(self):
        return f"<AuditLog(id={self.id}, action={self.action}, resource_type={self.resource_type}, resource_id={self.resource_id})>"

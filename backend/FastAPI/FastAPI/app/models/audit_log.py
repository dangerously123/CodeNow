from sqlalchemy import Column, Integer, String, DateTime, Text, JSON, Enum, ForeignKey
from sqlalchemy.sql import func
from app.db.database import Base
import enum


class LogAction(str, enum.Enum):
    """操作类型枚举"""
    CREATE = "CREATE"      # 创建
    UPDATE = "UPDATE"      # 更新
    DELETE = "DELETE"      # 删除
    ASSIGN_ROLE = "ASSIGN_ROLE"  # 分配角色
    CHANGE_ROLE = "CHANGE_ROLE"  # 变更角色
    LOGIN = "LOGIN"        # 登录
    LOGOUT = "LOGOUT"      # 退出
    ACCESS = "ACCESS"      # 访问


class AuditLog(Base):
    """操作日志模型"""
    __tablename__ = "audit_logs"
    
    id = Column(Integer, primary_key=True, index=True)
    
    # 操作人
    user_id = Column(Integer, ForeignKey("users.id"), nullable=True, comment="操作人ID")
    username = Column(String(50), nullable=True, comment="操作人姓名")
    
    # 操作信息（匹配数据库schema）
    action = Column(Enum(LogAction), nullable=False, comment="操作类型")
    module = Column(String(50), nullable=True, comment="操作模块")
    resource_type = Column(String(50), nullable=True, comment="资源类型")
    resource_id = Column(Integer, nullable=True, comment="资源ID")
    resource_name = Column(String(100), nullable=True, comment="资源名称")
    
    # 操作详情
    old_value = Column(JSON, nullable=True, comment="变更前值")
    new_value = Column(JSON, nullable=True, comment="变更后值")
    ip_address = Column(String(50), nullable=True, comment="IP地址")
    user_agent = Column(Text, nullable=True, comment="用户代理")
    success = Column(Integer, nullable=True, comment="是否成功")
    error_message = Column(Text, nullable=True, comment="错误信息")
    
    # 时间戳
    created_at = Column(DateTime(timezone=True), server_default=func.now(), comment="创建时间")
    
    def __repr__(self):
        return f"<AuditLog(id={self.id}, action={self.action}, module={self.module}, resource_id={self.resource_id})>"

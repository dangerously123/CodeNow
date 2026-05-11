from sqlalchemy import Column, Integer, String, Text, JSON, DateTime, Boolean, Enum
from sqlalchemy.sql import func
from app.db.database import Base
import enum


class Permission(str, enum.Enum):
    """权限枚举 - 基于权限矩阵设计"""
    
    # 首页仪表盘
    DASHBOARD_VIEW = "dashboard_view"          # 数据概览
    
    # 工单管理
    TICKET_VIEW = "ticket_view"                # 工单列表
    TICKET_ASSIGN = "ticket_assign"            # 派单操作
    TICKET_TRACK = "ticket_track"              # 工单跟踪
    
    # 预约管理
    RESERVATION_VIEW = "reservation_view"      # 预约列表
    RESERVATION_CONFIRM = "reservation_confirm" # 预约确认
    RESERVATION_RESOURCE = "reservation_resource" # 资源管理
    
    # 客户服务
    FEEDBACK_VIEW = "feedback_view"            # 问题反馈
    COMPLAINT_HANDLE = "complaint_handle"      # 投诉处理
    
    # 账号管理
    USER_MANAGE = "user_manage"                # 用户列表
    ROLE_MANAGE = "role_manage"                # 角色管理
    PERMISSION_MANAGE = "permission_manage"    # 权限配置
    WHITELIST_MANAGE = "whitelist_manage"      # 白名单管理
    
    # 系统配置
    SYSTEM_SETTINGS = "system_settings"        # 参数设置
    ANNOUNCEMENT_MANAGE = "announcement_manage" # 公告管理
    DATA_BACKUP = "data_backup"                # 数据备份
    
    # 数据统计
    STATISTICS_TICKET = "statistics_ticket"    # 工单统计
    STATISTICS_USER = "statistics_user"        # 用户统计
    STATISTICS_OPERATION = "statistics_operation" # 运营报表
    
    # 操作日志
    LOG_QUERY = "log_query"                    # 日志查询
    AUDIT_TRACK = "audit_track"                # 审计追踪
    
    # 订单管理（后厨专属）
    ORDER_VIEW = "order_view"                  # 订单列表
    ORDER_HANDLE = "order_handle"              # 订单处理
    ORDER_STATISTICS = "order_statistics"      # 订单统计
    
    # 菜单管理（后厨专属）
    DISH_MANAGE = "dish_manage"                # 菜品管理
    CATEGORY_MANAGE = "category_manage"        # 分类管理
    PRICE_ADJUST = "price_adjust"              # 价格调整
    
    # 库存管理（后厨专属）
    INVENTORY_VIEW = "inventory_view"          # 库存查询
    INVENTORY_REPLENISH = "inventory_replenish" # 补货提醒
    PURCHASE_APPLY = "purchase_apply"          # 采购申请
    
    # 食品安全（后厨专属）
    SAFETY_INSPECTION = "safety_inspection"    # 检测记录
    SAMPLE_MANAGE = "sample_manage"            # 留样管理


class Role(Base):
    """角色模型"""
    __tablename__ = "roles"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(50), unique=True, nullable=False, comment="角色名称")
    code = Column(String(50), nullable=False, comment="角色代码")
    description = Column(Text, nullable=True, comment="角色描述")
    
    # 权限列表
    permissions = Column(JSON, nullable=False, default=list, comment="权限列表")
    
    # 小程序端口映射
    miniprogram_port = Column(String(100), nullable=True, comment="小程序端口")
    
    # 状态
    is_active = Column(Boolean, default=True, comment="是否活跃")
    
    # 时间戳
    created_at = Column(DateTime(timezone=True), server_default=func.now(), comment="创建时间")
    updated_at = Column(DateTime(timezone=True), onupdate=func.now(), comment="更新时间")
    
    def __repr__(self):
        return f"<Role(id={self.id}, name={self.name}, code={self.code})>"

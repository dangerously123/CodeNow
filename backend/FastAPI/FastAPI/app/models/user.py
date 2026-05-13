from sqlalchemy import Column, Integer, String, DateTime, Enum, Boolean, Text
from sqlalchemy.sql import func
from app.db.database import Base
import enum


class UserRole(str, enum.Enum):
    resident = "resident"      # 普通住户
    staff_maintenance = "staff_maintenance"  # 工作人员（维修）
    staff_venue = "staff_venue"              # 工作人员（场馆）
    staff_restaurant = "staff_restaurant"    # 工作人员（餐厅）
    manager = "manager"        # 管理人员
    admin = "admin"            # 系统管理员
    reception = "reception"    # 总台/前台接待
    kitchen = "kitchen"        # 后厨人员
    director = "director"      # 主任/科长
    
    @classmethod
    def _missing_(cls, value):
        # 当遇到未知值时，返回一个默认值
        return cls.staff_maintenance


class UserStatus(str, enum.Enum):
    active = "active"          # 正常
    inactive = "inactive"      # 未激活
    suspended = "suspended"    # 已停用


class User(Base):
    __tablename__ = "users"
    
    id = Column(Integer, primary_key=True, index=True)
    openid = Column(String(100), unique=True, index=True, nullable=True, comment="微信OpenID")
    unionid = Column(String(100), unique=True, index=True, nullable=True, comment="微信UnionID")
    
    # 用户名密码登录
    username = Column(String(50), unique=True, index=True, nullable=True, comment="用户名")
    password_hash = Column(String(255), nullable=True, comment="密码哈希")
    
    # 基本信息
    nickname = Column(String(100), nullable=True, comment="昵称")
    avatar_url = Column(String(500), nullable=True, comment="头像URL")
    phone = Column(String(20), unique=True, index=True, nullable=True, comment="手机号")
    email = Column(String(100), unique=True, index=True, nullable=True, comment="邮箱")
    
    # 身份绑定信息
    house_number = Column(String(50), nullable=True, comment="户号")
    employee_number = Column(String(50), nullable=True, comment="工号")
    building = Column(String(50), nullable=True, comment="楼栋")
    unit = Column(String(20), nullable=True, comment="单元")
    room = Column(String(20), nullable=True, comment="房间号")
    
    # 角色和状态
    role = Column(String(50), default=UserRole.resident, comment="用户角色")
    status = Column(String(50), default=UserStatus.inactive, comment="用户状态")
    
    # 首次登录标记
    is_first_login = Column(Boolean, default=True, comment="是否首次登录")
    binding_completed = Column(Boolean, default=False, comment="是否完成绑定")
    
    # 微信订阅消息
    subscribe_notifications = Column(Boolean, default=True, comment="是否订阅通知")
    
    # 时间戳
    created_at = Column(DateTime(timezone=True), server_default=func.now(), comment="创建时间")
    updated_at = Column(DateTime(timezone=True), onupdate=func.now(), comment="更新时间")
    last_login_at = Column(DateTime(timezone=True), nullable=True, comment="最后登录时间")
    
    # 活跃状态
    is_active = Column(Boolean, default=True, comment="是否活跃")
    
    def __repr__(self):
        return f"<User(id={self.id}, openid={self.openid}, username={self.username}, email={self.email}, role={self.role})>"

from sqlalchemy import Column, Integer, String, Text, DateTime, Boolean, Time
from sqlalchemy.sql import func
from app.db.database import Base


class Venue(Base):
    """场馆模型"""
    __tablename__ = "venues"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False, comment="场馆名称")
    venue_type = Column(String(50), nullable=False, comment="场馆类型")
    address = Column(String(200), nullable=True, comment="地址")
    phone = Column(String(20), nullable=True, comment="联系电话")
    description = Column(Text, nullable=True, comment="场馆描述")
    capacity = Column(Integer, default=0, comment="容纳人数")
    
    # 开放时间
    open_time_mon = Column(Time, nullable=True, comment="周一开放时间")
    close_time_mon = Column(Time, nullable=True, comment="周一关闭时间")
    open_time_tue = Column(Time, nullable=True, comment="周二开放时间")
    close_time_tue = Column(Time, nullable=True, comment="周二关闭时间")
    open_time_wed = Column(Time, nullable=True, comment="周三开放时间")
    close_time_wed = Column(Time, nullable=True, comment="周三关闭时间")
    open_time_thu = Column(Time, nullable=True, comment="周四开放时间")
    close_time_thu = Column(Time, nullable=True, comment="周四关闭时间")
    open_time_fri = Column(Time, nullable=True, comment="周五开放时间")
    close_time_fri = Column(Time, nullable=True, comment="周五关闭时间")
    open_time_sat = Column(Time, nullable=True, comment="周六开放时间")
    close_time_sat = Column(Time, nullable=True, comment="周六关闭时间")
    open_time_sun = Column(Time, nullable=True, comment="周日开放时间")
    close_time_sun = Column(Time, nullable=True, comment="周日关闭时间")
    
    # 状态
    is_active = Column(Boolean, default=True, comment="是否启用")
    
    # 时间戳
    created_at = Column(DateTime(timezone=True), server_default=func.now(), comment="创建时间")
    updated_at = Column(DateTime(timezone=True), onupdate=func.now(), comment="更新时间")


class VenueFacility(Base):
    """场馆设施模型"""
    __tablename__ = "venue_facilities"

    id = Column(Integer, primary_key=True, index=True)
    venue_id = Column(Integer, nullable=False, comment="场馆ID")
    name = Column(String(100), nullable=False, comment="设施名称")
    description = Column(Text, nullable=True, comment="设施描述")
    is_active = Column(Boolean, default=True, comment="是否可用")
    created_at = Column(DateTime(timezone=True), server_default=func.now(), comment="创建时间")

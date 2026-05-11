from sqlalchemy import Column, Integer, String, Text, Boolean, DateTime, DECIMAL
from sqlalchemy.sql import func
from app.db.database import Base

class VenueType(Base):
    """场景类型模型"""
    __tablename__ = "venue_types"
    
    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    type_code = Column(String(50), unique=True, nullable=False, comment="场景类型代码")
    name = Column(String(100), nullable=False, comment="场景名称")
    icon = Column(String(10), default="🏠", comment="图标emoji")
    description = Column(Text, comment="场景描述")
    time_interval = Column(Integer, default=60, comment="时间间隔（分钟）")
    start_hour = Column(DECIMAL(4, 1), default=9.0, comment="开始时间")
    end_hour = Column(DECIMAL(4, 1), default=21.0, comment="结束时间")
    capacity = Column(Integer, default=1, comment="容纳人数")
    is_active = Column(Boolean, default=True, comment="是否启用")
    created_at = Column(DateTime(timezone=True), server_default=func.now(), comment="创建时间")
    updated_at = Column(DateTime(timezone=True), onupdate=func.now(), comment="更新时间")
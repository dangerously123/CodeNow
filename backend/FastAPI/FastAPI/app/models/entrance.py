from sqlalchemy import Column, Integer, String, Text, Boolean, DateTime
from sqlalchemy.sql import func
from app.db.database import Base


class Entrance(Base):
    __tablename__ = "entrances"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False, comment="入口名称")
    code = Column(String(50), nullable=False, unique=True, comment="入口编码")
    type = Column(String(20), nullable=False, default="gate", comment="入口类型(gate/unit/other)")
    sort_order = Column(Integer, default=0, comment="排序序号")
    description = Column(Text, comment="入口描述")
    is_deleted = Column(Boolean, default=False, comment="是否删除")
    created_at = Column(DateTime(timezone=True), server_default=func.now(), comment="创建时间")
    updated_at = Column(DateTime(timezone=True), onupdate=func.now(), comment="更新时间")

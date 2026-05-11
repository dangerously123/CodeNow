from sqlalchemy import Column, Integer, DateTime, ForeignKey
from sqlalchemy.sql import func
from app.db.database import Base

class VenueStaff(Base):
    """场馆工作人员关联模型"""
    __tablename__ = "venue_staff_relation"
    
    id = Column(Integer, primary_key=True, index=True, autoincrement=True)
    venue_id = Column(Integer, ForeignKey('venues.id'), nullable=False, comment="场馆ID")
    staff_id = Column(Integer, ForeignKey('users.id'), nullable=False, comment="工作人员ID（用户ID）")
    created_at = Column(DateTime(timezone=True), server_default=func.now(), comment="创建时间")
from sqlalchemy import Column, Integer, String, Date, Time, DateTime, ForeignKey, Text, Float
from sqlalchemy.sql import func
from app.db.database import Base


class Reservation(Base):
    __tablename__ = "reservations"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    user_name = Column(String(100), nullable=False, comment="用户姓名")
    contact_phone = Column(String(20), nullable=False, comment="联系方式")
    service_type = Column(String(50), nullable=False, index=True)  # pingpong, badminton, barber
    service_name = Column(String(100), nullable=False, comment="服务名称")
    reservation_date = Column(Date, nullable=False, index=True)
    reservation_time = Column(Time, nullable=False)
    service_duration = Column(Float, nullable=False, comment="服务时长(小时)")
    special_request = Column(Text, nullable=True, comment="特殊需求描述")
    status = Column(String(20), default="pending", index=True)  # pending, confirmed, cancelled
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())

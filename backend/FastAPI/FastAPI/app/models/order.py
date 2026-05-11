from sqlalchemy import Column, Integer, String, Text, DateTime, ForeignKey, JSON, Enum, Float, Boolean
from sqlalchemy.sql import func
from app.db.database import Base
import enum


class OrderStatus(str, enum.Enum):
    SUBMITTED = "SUBMITTED"
    ASSIGNED = "ASSIGNED"
    PROCESSING = "PROCESSING"
    PENDING_AUDIT = "PENDING_AUDIT"
    COMPLETED = "COMPLETED"
    REJECTED = "REJECTED"


class OrderType(str, enum.Enum):
    WATER = "water"
    ELECTRICITY = "electricity"
    INTERNET = "internet"
    GAS = "gas"
    APPLIANCE = "appliance"
    REPAIR = "repair"
    SANITATION = "sanitation"
    SAFETY = "safety"
    ROAD_SAFETY = "road_safety"
    GREENING = "greening"
    EQUIPMENT = "equipment"
    NOISE = "noise"
    SUGGESTION = "suggestion"
    COMPLAINT = "complaint"
    QUESTION = "question"
    OTHER = "other"


class CommentType(str, enum.Enum):
    USER_MSG = "USER_MSG"
    SYSTEM_NOTICE = "SYSTEM_NOTICE"


class WorkOrder(Base):
    __tablename__ = "work_orders"
    
    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(200), nullable=False)
    description = Column(Text, nullable=True)
    reporter_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    assigned_to = Column(Integer, ForeignKey("users.id"), nullable=True)
    status = Column(Enum(OrderStatus), default=OrderStatus.SUBMITTED, nullable=False)
    type = Column(Enum(OrderType), default=OrderType.OTHER, nullable=False)
    images = Column(JSON, nullable=True)
    reject_reason = Column(Text, nullable=True)
    # 添加经纬度字段
    latitude = Column(Float, nullable=False)
    longitude = Column(Float, nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())


class Comment(Base):
    __tablename__ = "comments"
    
    id = Column(Integer, primary_key=True, index=True)
    order_id = Column(Integer, ForeignKey("work_orders.id"), nullable=False)
    sender_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    content = Column(Text, nullable=False)
    images = Column(JSON, nullable=True)
    type = Column(Enum(CommentType), default=CommentType.USER_MSG, nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())


class Review(Base):
    __tablename__ = "reviews"
    
    id = Column(Integer, primary_key=True, index=True)
    order_id = Column(Integer, ForeignKey("work_orders.id"), unique=True, nullable=False)
    rating = Column(Integer, nullable=False)  # 1-5
    comment = Column(Text, nullable=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now())

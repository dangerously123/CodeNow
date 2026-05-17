from sqlalchemy import Column, Integer, String, Text, DateTime, JSON, ForeignKey
from sqlalchemy.sql import func
from app.db.database import Base


class FoodSafetyReport(Base):
    __tablename__ = "food_safety_reports"
    
    id = Column(Integer, primary_key=True, index=True)
    operator = Column(String(50), nullable=True)
    operation_time = Column(DateTime, nullable=True)
    image = Column(String(500), nullable=True)
    created_at = Column(DateTime, server_default=func.now())
    updated_at = Column(DateTime, onupdate=func.now())


class FoodSampleRecord(Base):
    __tablename__ = "food_sample_records"
    
    id = Column(Integer, primary_key=True, index=True)
    operator = Column(String(50), nullable=True)
    operation_time = Column(DateTime, nullable=True)
    image = Column(String(500), nullable=True)
    created_at = Column(DateTime, server_default=func.now())
    updated_at = Column(DateTime, onupdate=func.now())


class FoodTraceRecord(Base):
    __tablename__ = "food_trace_records"
    
    id = Column(Integer, primary_key=True, index=True)
    operator = Column(String(50), nullable=True)
    operation_time = Column(DateTime, nullable=True)
    image = Column(String(500), nullable=True)
    created_at = Column(DateTime, server_default=func.now())
    updated_at = Column(DateTime, onupdate=func.now())
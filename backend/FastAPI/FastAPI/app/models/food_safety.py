from sqlalchemy import Column, Integer, String, Text, DateTime, JSON, ForeignKey
from sqlalchemy.sql import func
from app.db.database import Base


class FoodSafetyReport(Base):
    __tablename__ = "food_safety_reports"
    
    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(200), nullable=False)
    report_date = Column(DateTime, nullable=False)
    status = Column(String(20), nullable=False, default="合格")
    items = Column(JSON, nullable=True)
    created_at = Column(DateTime, server_default=func.now())
    updated_at = Column(DateTime, onupdate=func.now())


class FoodSampleRecord(Base):
    __tablename__ = "food_sample_records"
    
    id = Column(Integer, primary_key=True, index=True)
    food_name = Column(String(100), nullable=False)
    sample_time = Column(DateTime, nullable=False)
    storage_location = Column(String(100), nullable=False)
    expiry_time = Column(DateTime, nullable=False)
    operator = Column(String(50), nullable=False)
    created_at = Column(DateTime, server_default=func.now())
    updated_at = Column(DateTime, onupdate=func.now())


class FoodTraceRecord(Base):
    __tablename__ = "food_trace_records"
    
    id = Column(Integer, primary_key=True, index=True)
    food_name = Column(String(100), nullable=False)
    origin = Column(String(200), nullable=False)
    supplier = Column(String(200), nullable=False)
    batch = Column(String(50), nullable=False)
    arrival_date = Column(DateTime, nullable=False)
    certificate = Column(String(100), nullable=True)
    certificate_url = Column(String(500), nullable=True)
    created_at = Column(DateTime, server_default=func.now())
    updated_at = Column(DateTime, onupdate=func.now())
from datetime import datetime
from typing import Optional, List, Tuple
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, desc
from app.models.food_safety import FoodSafetyReport, FoodSampleRecord, FoodTraceRecord
from app.schemas.food_safety import (
    FoodSafetyReportCreate,
    FoodSampleRecordCreate,
    FoodTraceRecordCreate
)
import pandas as pd
import io


class FoodSafetyService:
    """食品安全服务"""
    
    @staticmethod
    async def get_all_reports(db: AsyncSession) -> List[FoodSafetyReport]:
        """获取所有检测报告"""
        result = await db.execute(select(FoodSafetyReport).order_by(desc(FoodSafetyReport.created_at)))
        return result.scalars().all()
    
    @staticmethod
    async def create_report(db: AsyncSession, report_data: FoodSafetyReportCreate) -> FoodSafetyReport:
        """创建检测报告"""
        report = FoodSafetyReport(
            operator=report_data.operator,
            operation_time=report_data.operation_time,
            image=report_data.image
        )
        db.add(report)
        await db.commit()
        await db.refresh(report)
        return report
    
    @staticmethod
    async def update_report(db: AsyncSession, report_id: int, report_data: FoodSafetyReportCreate) -> Optional[FoodSafetyReport]:
        """更新检测报告"""
        result = await db.execute(select(FoodSafetyReport).where(FoodSafetyReport.id == report_id))
        report = result.scalar_one_or_none()
        if report:
            report.operator = report_data.operator
            report.operation_time = report_data.operation_time
            report.image = report_data.image
            report.updated_at = datetime.now()
            await db.commit()
            await db.refresh(report)
        return report
    
    @staticmethod
    async def delete_report(db: AsyncSession, report_id: int) -> bool:
        """删除检测报告"""
        result = await db.execute(select(FoodSafetyReport).where(FoodSafetyReport.id == report_id))
        report = result.scalar_one_or_none()
        if report:
            await db.delete(report)
            await db.commit()
            return True
        return False
    
    @staticmethod
    async def get_all_samples(db: AsyncSession) -> List[FoodSampleRecord]:
        """获取所有留样记录"""
        result = await db.execute(select(FoodSampleRecord).order_by(desc(FoodSampleRecord.created_at)))
        return result.scalars().all()
    
    @staticmethod
    async def create_sample_record(db: AsyncSession, record_data: FoodSampleRecordCreate) -> FoodSampleRecord:
        """创建留样记录"""
        record = FoodSampleRecord(
            operator=record_data.operator,
            operation_time=record_data.operation_time,
            image=record_data.image
        )
        db.add(record)
        await db.commit()
        await db.refresh(record)
        return record
    
    @staticmethod
    async def update_sample_record(db: AsyncSession, sample_id: int, record_data: FoodSampleRecordCreate) -> Optional[FoodSampleRecord]:
        """更新留样记录"""
        result = await db.execute(select(FoodSampleRecord).where(FoodSampleRecord.id == sample_id))
        record = result.scalar_one_or_none()
        if record:
            record.operator = record_data.operator
            record.operation_time = record_data.operation_time
            record.image = record_data.image
            record.updated_at = datetime.now()
            await db.commit()
            await db.refresh(record)
        return record
    
    @staticmethod
    async def delete_sample_record(db: AsyncSession, sample_id: int) -> bool:
        """删除留样记录"""
        result = await db.execute(select(FoodSampleRecord).where(FoodSampleRecord.id == sample_id))
        record = result.scalar_one_or_none()
        if record:
            await db.delete(record)
            await db.commit()
            return True
        return False
    
    @staticmethod
    async def get_all_traces(db: AsyncSession) -> List[FoodTraceRecord]:
        """获取所有食材溯源记录"""
        result = await db.execute(select(FoodTraceRecord).order_by(desc(FoodTraceRecord.created_at)))
        return result.scalars().all()
    
    @staticmethod
    async def create_trace_record(db: AsyncSession, record_data: FoodTraceRecordCreate) -> FoodTraceRecord:
        """创建食材溯源记录"""
        record = FoodTraceRecord(
            operator=record_data.operator,
            operation_time=record_data.operation_time,
            image=record_data.image
        )
        db.add(record)
        await db.commit()
        await db.refresh(record)
        return record
    
    @staticmethod
    async def update_trace_record(db: AsyncSession, trace_id: int, record_data: FoodTraceRecordCreate) -> Optional[FoodTraceRecord]:
        """更新食材溯源记录"""
        result = await db.execute(select(FoodTraceRecord).where(FoodTraceRecord.id == trace_id))
        record = result.scalar_one_or_none()
        if record:
            record.operator = record_data.operator
            record.operation_time = record_data.operation_time
            record.image = record_data.image
            record.updated_at = datetime.now()
            await db.commit()
            await db.refresh(record)
        return record
    
    @staticmethod
    async def delete_trace_record(db: AsyncSession, trace_id: int) -> bool:
        """删除食材溯源记录"""
        result = await db.execute(select(FoodTraceRecord).where(FoodTraceRecord.id == trace_id))
        record = result.scalar_one_or_none()
        if record:
            await db.delete(record)
            await db.commit()
            return True
        return False
    
    @staticmethod
    async def import_reports(db: AsyncSession, file_content: bytes) -> Tuple[int, int]:
        """导入检测报告"""
        success_count = 0
        failed_count = 0
        
        try:
            df = pd.read_excel(io.BytesIO(file_content), engine='openpyxl')
            
            for _, row in df.iterrows():
                try:
                    operator = str(row.get('操作人', row.get('operator', '')))
                    operation_time = row.get('操作时间', row.get('operation_time'))
                    image = str(row.get('图片', row.get('image', '')))
                    
                    if isinstance(operation_time, pd.Timestamp):
                        operation_time = operation_time.to_pydatetime()
                    elif isinstance(operation_time, str):
                        try:
                            operation_time = datetime.strptime(operation_time, '%Y-%m-%d %H:%M:%S')
                        except:
                            operation_time = datetime.strptime(operation_time, '%Y-%m-%d')
                    
                    report = FoodSafetyReport(
                        operator=operator,
                        operation_time=operation_time,
                        image=image
                    )
                    db.add(report)
                    success_count += 1
                except Exception as e:
                    failed_count += 1
                    continue
            
            await db.commit()
        except Exception as e:
            failed_count = 0
            success_count = 0
        
        return success_count, failed_count
    
    @staticmethod
    async def import_samples(db: AsyncSession, file_content: bytes) -> Tuple[int, int]:
        """导入留样记录"""
        success_count = 0
        failed_count = 0
        
        try:
            df = pd.read_excel(io.BytesIO(file_content), engine='openpyxl')
            
            for _, row in df.iterrows():
                try:
                    operator = str(row.get('操作人', row.get('operator', '')))
                    operation_time = row.get('操作时间', row.get('operation_time'))
                    image = str(row.get('图片', row.get('image', '')))
                    
                    if isinstance(operation_time, pd.Timestamp):
                        operation_time = operation_time.to_pydatetime()
                    elif isinstance(operation_time, str):
                        try:
                            operation_time = datetime.strptime(operation_time, '%Y-%m-%d %H:%M:%S')
                        except:
                            operation_time = datetime.strptime(operation_time, '%Y-%m-%d')
                    
                    record = FoodSampleRecord(
                        operator=operator,
                        operation_time=operation_time,
                        image=image
                    )
                    db.add(record)
                    success_count += 1
                except Exception as e:
                    failed_count += 1
                    continue
            
            await db.commit()
        except Exception as e:
            failed_count = 0
            success_count = 0
        
        return success_count, failed_count
    
    @staticmethod
    async def import_traces(db: AsyncSession, file_content: bytes) -> Tuple[int, int]:
        """导入食材溯源记录"""
        success_count = 0
        failed_count = 0
        
        try:
            df = pd.read_excel(io.BytesIO(file_content), engine='openpyxl')
            
            for _, row in df.iterrows():
                try:
                    operator = str(row.get('操作人', row.get('operator', '')))
                    operation_time = row.get('操作时间', row.get('operation_time'))
                    image = str(row.get('图片', row.get('image', '')))
                    
                    if isinstance(operation_time, pd.Timestamp):
                        operation_time = operation_time.to_pydatetime()
                    elif isinstance(operation_time, str):
                        try:
                            operation_time = datetime.strptime(operation_time, '%Y-%m-%d %H:%M:%S')
                        except:
                            operation_time = datetime.strptime(operation_time, '%Y-%m-%d')
                    
                    record = FoodTraceRecord(
                        operator=operator,
                        operation_time=operation_time,
                        image=image
                    )
                    db.add(record)
                    success_count += 1
                except Exception as e:
                    failed_count += 1
                    continue
            
            await db.commit()
        except Exception as e:
            failed_count = 0
            success_count = 0
        
        return success_count, failed_count


food_safety_service = FoodSafetyService()
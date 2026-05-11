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
        result = await db.execute(select(FoodSafetyReport).order_by(desc(FoodSafetyReport.report_date)))
        return result.scalars().all()
    
    @staticmethod
    async def create_report(db: AsyncSession, report_data: FoodSafetyReportCreate) -> FoodSafetyReport:
        """创建检测报告"""
        report = FoodSafetyReport(
            title=report_data.title,
            report_date=report_data.report_date,
            status=report_data.status,
            items=[item.dict() for item in report_data.items] if report_data.items else None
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
            report.title = report_data.title
            report.report_date = report_data.report_date
            report.status = report_data.status
            report.items = [item.dict() for item in report_data.items] if report_data.items else None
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
    async def get_all_sample_records(db: AsyncSession) -> List[FoodSampleRecord]:
        """获取所有留样记录"""
        result = await db.execute(select(FoodSampleRecord).order_by(desc(FoodSampleRecord.sample_time)))
        return result.scalars().all()
    
    @staticmethod
    async def create_sample_record(db: AsyncSession, record_data: FoodSampleRecordCreate) -> FoodSampleRecord:
        """创建留样记录"""
        record = FoodSampleRecord(
            food_name=record_data.food_name,
            sample_time=record_data.sample_time,
            storage_location=record_data.storage_location,
            expiry_time=record_data.expiry_time,
            operator=record_data.operator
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
            record.food_name = record_data.food_name
            record.sample_time = record_data.sample_time
            record.storage_location = record_data.storage_location
            record.expiry_time = record_data.expiry_time
            record.operator = record_data.operator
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
    async def get_all_trace_records(db: AsyncSession) -> List[FoodTraceRecord]:
        """获取所有食材溯源记录"""
        result = await db.execute(select(FoodTraceRecord).order_by(desc(FoodTraceRecord.arrival_date)))
        return result.scalars().all()
    
    @staticmethod
    async def create_trace_record(db: AsyncSession, record_data: FoodTraceRecordCreate) -> FoodTraceRecord:
        """创建食材溯源记录"""
        record = FoodTraceRecord(
            food_name=record_data.food_name,
            origin=record_data.origin,
            supplier=record_data.supplier,
            batch=record_data.batch,
            arrival_date=record_data.arrival_date,
            certificate=record_data.certificate,
            certificate_url=record_data.certificate_url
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
            record.food_name = record_data.food_name
            record.origin = record_data.origin
            record.supplier = record_data.supplier
            record.batch = record_data.batch
            record.arrival_date = record_data.arrival_date
            record.certificate = record_data.certificate
            record.certificate_url = record_data.certificate_url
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
                    title = str(row.get('报告标题', row.get('title', row.get('report_name', ''))))
                    report_date = row.get('检测日期', row.get('report_date', row.get('test_date')))
                    status = str(row.get('检测状态', row.get('status', '合格')))
                    test_items = str(row.get('检测项目', row.get('test_items', row.get('items', ''))))
                    
                    if not title:
                        failed_count += 1
                        continue
                    
                    if isinstance(report_date, pd.Timestamp):
                        report_date = report_date.to_pydatetime()
                    elif isinstance(report_date, str):
                        report_date = datetime.strptime(report_date, '%Y-%m-%d')
                    
                    items = None
                    if test_items:
                        items = [{"name": item.strip(), "result": ""} for item in test_items.split(',')]
                    
                    report = FoodSafetyReport(
                        title=title,
                        report_date=report_date,
                        status=status,
                        items=items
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
                    food_name = str(row.get('食品名称', row.get('food_name', row.get('dish_name', ''))))
                    sample_time = row.get('留样时间', row.get('sample_time'))
                    storage_location = str(row.get('存放位置', row.get('storage_location', '')))
                    expiry_time = row.get('有效期至', row.get('expiry_time', row.get('expire_time')))
                    operator = str(row.get('操作人', row.get('operator', '')))
                    
                    if not food_name or not storage_location or not operator:
                        failed_count += 1
                        continue
                    
                    if isinstance(sample_time, pd.Timestamp):
                        sample_time = sample_time.to_pydatetime()
                    elif isinstance(sample_time, str):
                        sample_time = datetime.strptime(sample_time, '%Y-%m-%d %H:%M:%S')
                    
                    if isinstance(expiry_time, pd.Timestamp):
                        expiry_time = expiry_time.to_pydatetime()
                    elif isinstance(expiry_time, str):
                        expiry_time = datetime.strptime(expiry_time, '%Y-%m-%d %H:%M:%S')
                    
                    record = FoodSampleRecord(
                        food_name=food_name,
                        sample_time=sample_time,
                        storage_location=storage_location,
                        expiry_time=expiry_time,
                        operator=operator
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
                    food_name = str(row.get('食材名称', row.get('food_name', '')))
                    origin = str(row.get('产地', row.get('origin', '')))
                    supplier = str(row.get('供应商', row.get('supplier', '')))
                    batch = str(row.get('批次号', row.get('batch', row.get('batch_number', ''))))
                    arrival_date = row.get('到货日期', row.get('arrival_date'))
                    
                    if not food_name or not origin or not supplier or not batch:
                        failed_count += 1
                        continue
                    
                    if isinstance(arrival_date, pd.Timestamp):
                        arrival_date = arrival_date.to_pydatetime()
                    elif isinstance(arrival_date, str):
                        arrival_date = datetime.strptime(arrival_date, '%Y-%m-%d')
                    
                    record = FoodTraceRecord(
                        food_name=food_name,
                        origin=origin,
                        supplier=supplier,
                        batch=batch,
                        arrival_date=arrival_date,
                        certificate="已上传",
                        certificate_url=None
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
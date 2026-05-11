from fastapi import APIRouter, Depends, HTTPException, UploadFile, File
from pydantic import BaseModel
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List
from app.db.database import get_db
from app.schemas.food_safety import (
    FoodSafetyReportResponse,
    FoodSafetyReportCreate,
    FoodSampleRecordResponse,
    FoodSampleRecordCreate,
    FoodTraceRecordResponse,
    FoodTraceRecordCreate,
    ImportResponse
)
from app.services.food_safety_service import food_safety_service

router = APIRouter()

# 通用响应模型
class DeleteResponse(BaseModel):
    success: bool
    message: str


@router.get("/reports", response_model=List[FoodSafetyReportResponse])
async def get_food_safety_reports(db: AsyncSession = Depends(get_db)):
    """获取所有食品安全检测报告"""
    reports = await food_safety_service.get_all_reports(db)
    return reports


@router.post("/reports", response_model=FoodSafetyReportResponse)
async def create_food_safety_report(
    report_data: FoodSafetyReportCreate,
    db: AsyncSession = Depends(get_db)
):
    """创建食品安全检测报告"""
    report = await food_safety_service.create_report(db, report_data)
    return report


@router.put("/reports/{report_id}", response_model=FoodSafetyReportResponse)
async def update_food_safety_report(
    report_id: int,
    report_data: FoodSafetyReportCreate,
    db: AsyncSession = Depends(get_db)
):
    """更新食品安全检测报告"""
    report = await food_safety_service.update_report(db, report_id, report_data)
    if not report:
        raise HTTPException(status_code=404, detail="报告不存在")
    return report


@router.delete("/reports/{report_id}", response_model=DeleteResponse)
async def delete_food_safety_report(
    report_id: int,
    db: AsyncSession = Depends(get_db)
):
    """删除食品安全检测报告"""
    success = await food_safety_service.delete_report(db, report_id)
    if not success:
        raise HTTPException(status_code=404, detail="报告不存在")
    return {"success": True, "message": "删除成功"}


@router.get("/samples", response_model=List[FoodSampleRecordResponse])
async def get_sample_records(db: AsyncSession = Depends(get_db)):
    """获取所有留样记录"""
    records = await food_safety_service.get_all_sample_records(db)
    return records


@router.post("/samples", response_model=FoodSampleRecordResponse)
async def create_sample_record(
    record_data: FoodSampleRecordCreate,
    db: AsyncSession = Depends(get_db)
):
    """创建留样记录"""
    record = await food_safety_service.create_sample_record(db, record_data)
    return record


@router.put("/samples/{sample_id}", response_model=FoodSampleRecordResponse)
async def update_sample_record(
    sample_id: int,
    record_data: FoodSampleRecordCreate,
    db: AsyncSession = Depends(get_db)
):
    """更新留样记录"""
    record = await food_safety_service.update_sample_record(db, sample_id, record_data)
    if not record:
        raise HTTPException(status_code=404, detail="留样记录不存在")
    return record


@router.delete("/samples/{sample_id}", response_model=DeleteResponse)
async def delete_sample_record(
    sample_id: int,
    db: AsyncSession = Depends(get_db)
):
    """删除留样记录"""
    success = await food_safety_service.delete_sample_record(db, sample_id)
    if not success:
        raise HTTPException(status_code=404, detail="留样记录不存在")
    return {"success": True, "message": "删除成功"}


@router.get("/traces", response_model=List[FoodTraceRecordResponse])
async def get_trace_records(db: AsyncSession = Depends(get_db)):
    """获取所有食材溯源记录"""
    records = await food_safety_service.get_all_trace_records(db)
    return records


@router.post("/traces", response_model=FoodTraceRecordResponse)
async def create_trace_record(
    record_data: FoodTraceRecordCreate,
    db: AsyncSession = Depends(get_db)
):
    """创建食材溯源记录"""
    record = await food_safety_service.create_trace_record(db, record_data)
    return record


@router.put("/traces/{trace_id}", response_model=FoodTraceRecordResponse)
async def update_trace_record(
    trace_id: int,
    record_data: FoodTraceRecordCreate,
    db: AsyncSession = Depends(get_db)
):
    """更新食材溯源记录"""
    record = await food_safety_service.update_trace_record(db, trace_id, record_data)
    if not record:
        raise HTTPException(status_code=404, detail="食材溯源记录不存在")
    return record


@router.delete("/traces/{trace_id}", response_model=DeleteResponse)
async def delete_trace_record(
    trace_id: int,
    db: AsyncSession = Depends(get_db)
):
    """删除食材溯源记录"""
    success = await food_safety_service.delete_trace_record(db, trace_id)
    if not success:
        raise HTTPException(status_code=404, detail="食材溯源记录不存在")
    return {"success": True, "message": "删除成功"}


@router.post("/reports/import", response_model=ImportResponse)
async def import_reports(
    file: UploadFile = File(...),
    db: AsyncSession = Depends(get_db)
):
    """导入检测报告（Excel文件）"""
    if not file.filename.endswith(('.xlsx', '.xls')):
        raise HTTPException(status_code=400, detail="只支持Excel文件（.xlsx, .xls）")
    
    try:
        content = await file.read()
        success_count, failed_count = await food_safety_service.import_reports(db, content)
        
        message = None
        if failed_count > 0:
            message = f"成功导入{success_count}条，失败{failed_count}条"
        
        return {
            "success": True,
            "success_count": success_count,
            "failed_count": failed_count,
            "message": message
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"导入失败: {str(e)}")


@router.post("/samples/import", response_model=ImportResponse)
async def import_samples(
    file: UploadFile = File(...),
    db: AsyncSession = Depends(get_db)
):
    """导入留样记录（Excel文件）"""
    if not file.filename.endswith(('.xlsx', '.xls')):
        raise HTTPException(status_code=400, detail="只支持Excel文件（.xlsx, .xls）")
    
    try:
        content = await file.read()
        success_count, failed_count = await food_safety_service.import_samples(db, content)
        
        message = None
        if failed_count > 0:
            message = f"成功导入{success_count}条，失败{failed_count}条"
        
        return {
            "success": True,
            "success_count": success_count,
            "failed_count": failed_count,
            "message": message
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"导入失败: {str(e)}")


@router.post("/traces/import", response_model=ImportResponse)
async def import_traces(
    file: UploadFile = File(...),
    db: AsyncSession = Depends(get_db)
):
    """导入食材溯源记录（Excel文件）"""
    if not file.filename.endswith(('.xlsx', '.xls')):
        raise HTTPException(status_code=400, detail="只支持Excel文件（.xlsx, .xls）")
    
    try:
        content = await file.read()
        success_count, failed_count = await food_safety_service.import_traces(db, content)
        
        message = None
        if failed_count > 0:
            message = f"成功导入{success_count}条，失败{failed_count}条"
        
        return {
            "success": True,
            "success_count": success_count,
            "failed_count": failed_count,
            "message": message
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"导入失败: {str(e)}")
from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, desc

from app.api.deps import get_db, get_current_user
from app.models.user import User
from app.models.port_switch_log import PortSwitchLog
from app.schemas.port_switch import PortSwitchLogCreate, PortSwitchLogResponse

router = APIRouter()

@router.post("/log", response_model=PortSwitchLogResponse)
async def create_port_switch_log(
    log_data: PortSwitchLogCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """记录端口切换日志"""
    new_log = PortSwitchLog(
        user_id=log_data.user_id or current_user.id,
        user_name=log_data.user_name or current_user.nickname or current_user.phone,
        user_role=log_data.user_role or current_user.role,
        source_port=log_data.source_port,
        target_port=log_data.target_port,
        success=log_data.success,
        error_message=log_data.error_message
    )
    
    db.add(new_log)
    await db.commit()
    await db.refresh(new_log)
    
    return new_log

@router.get("/logs", response_model=List[PortSwitchLogResponse])
async def get_port_switch_logs(
    user_id: Optional[int] = None,
    page: int = 1,
    page_size: int = 20,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """获取端口切换日志列表"""
    query = select(PortSwitchLog).order_by(desc(PortSwitchLog.created_at))
    
    if user_id:
        query = query.where(PortSwitchLog.user_id == user_id)
    
    query = query.offset((page - 1) * page_size).limit(page_size)
    
    result = await db.execute(query)
    logs = result.scalars().all()
    
    return logs

@router.get("/logs/{log_id}", response_model=PortSwitchLogResponse)
async def get_port_switch_log(
    log_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """获取单个端口切换日志"""
    result = await db.execute(select(PortSwitchLog).where(PortSwitchLog.id == log_id))
    log_entry = result.scalar_one_or_none()
    
    if not log_entry:
        raise HTTPException(status_code=404, detail="日志记录不存在")
    
    return log_entry

@router.delete("/logs/{log_id}", status_code=204)
async def delete_port_switch_log(
    log_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """删除端口切换日志"""
    result = await db.execute(select(PortSwitchLog).where(PortSwitchLog.id == log_id))
    log_entry = result.scalar_one_or_none()
    
    if not log_entry:
        raise HTTPException(status_code=404, detail="日志记录不存在")
    
    await db.delete(log_entry)
    await db.commit()
    
    return None

@router.get("/stats")
async def get_port_switch_stats(
    user_id: Optional[int] = None,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """获取端口切换统计信息"""
    query = select(PortSwitchLog)
    
    if user_id:
        query = query.where(PortSwitchLog.user_id == user_id)
    
    result = await db.execute(query)
    logs = result.scalars().all()
    
    total_count = len(logs)
    success_count = sum(1 for log in logs if log.success)
    fail_count = total_count - success_count
    
    return {
        "total_switches": total_count,
        "success_count": success_count,
        "fail_count": fail_count,
        "success_rate": round(success_count / total_count * 100, 2) if total_count > 0 else 0
    }
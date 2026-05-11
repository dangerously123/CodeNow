"""
操作日志API接口
- 获取操作日志列表
- 日志详情查询
- 日志过滤和搜索
"""

import logging
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, desc
from typing import Dict, Any, List, Optional
from pydantic import BaseModel, Field
from app.db.database import get_db
from app.api.deps import get_current_active_user
from app.models.user import User, UserRole
from app.models.audit_log import AuditLog, LogAction

router = APIRouter()

# 配置日志
logger = logging.getLogger(__name__)


def check_admin_permission(user: User):
    """检查用户是否有管理员权限"""
    if user.role not in [UserRole.admin]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="无权访问，仅系统管理员可用"
        )


@router.get("/", response_model=Dict[str, Any])
async def get_audit_logs(
    action: Optional[str] = Query(None, description="操作类型"),
    resource_type: Optional[str] = Query(None, description="资源类型"),
    username: Optional[str] = Query(None, description="操作人"),
    start_time: Optional[str] = Query(None, description="开始时间"),
    end_time: Optional[str] = Query(None, description="结束时间"),
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """
    获取操作日志列表
    """
    check_admin_permission(current_user)
    
    query = select(AuditLog)
    
    if action:
        query = query.where(AuditLog.action == action)
    
    if resource_type:
        query = query.where(AuditLog.resource_type == resource_type)
    
    if username:
        query = query.where(AuditLog.username.like(f"%{username}%"))
    
    if start_time:
        from datetime import datetime
        try:
            start = datetime.fromisoformat(start_time)
            query = query.where(AuditLog.created_at >= start)
        except ValueError:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="开始时间格式错误，请使用ISO格式"
            )
    
    if end_time:
        from datetime import datetime
        try:
            end = datetime.fromisoformat(end_time)
            query = query.where(AuditLog.created_at <= end)
        except ValueError:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="结束时间格式错误，请使用ISO格式"
            )
    
    # 计算总数
    total_query = select(func.count(AuditLog.id))
    if action:
        total_query = total_query.where(AuditLog.action == action)
    if resource_type:
        total_query = total_query.where(AuditLog.resource_type == resource_type)
    if username:
        total_query = total_query.where(AuditLog.username.like(f"%{username}%"))
    if start_time:
        from datetime import datetime
        try:
            start = datetime.fromisoformat(start_time)
            total_query = total_query.where(AuditLog.created_at >= start)
        except ValueError:
            pass
    if end_time:
        from datetime import datetime
        try:
            end = datetime.fromisoformat(end_time)
            total_query = total_query.where(AuditLog.created_at <= end)
        except ValueError:
            pass
    
    total = await db.scalar(total_query)
    
    # 获取分页数据
    query = query.order_by(desc(AuditLog.created_at)).offset(skip).limit(limit)
    result = await db.execute(query)
    logs = result.scalars().all()
    
    # 构建返回数据
    log_list = []
    for log in logs:
        log_list.append({
            "id": log.id,
            "user_id": log.user_id,
            "username": log.username,
            "action": log.action,
            "resource_type": log.resource_type,
            "resource_id": log.resource_id,
            "resource_name": log.resource_name,
            "old_value": log.old_value,
            "new_value": log.new_value,
            "ip_address": log.ip_address,
            "user_agent": log.user_agent,
            "created_at": log.created_at.isoformat() if log.created_at else None
        })
    
    return {
        "list": log_list,
        "total": total or 0
    }


@router.get("/{log_id}", response_model=Dict[str, Any])
async def get_audit_log_detail(
    log_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """
    获取操作日志详情
    """
    check_admin_permission(current_user)
    
    log = await db.get(AuditLog, log_id)
    if not log:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="日志不存在"
        )
    
    return {
        "id": log.id,
        "user_id": log.user_id,
        "username": log.username,
        "action": log.action,
        "resource_type": log.resource_type,
        "resource_id": log.resource_id,
        "resource_name": log.resource_name,
        "old_value": log.old_value,
        "new_value": log.new_value,
        "ip_address": log.ip_address,
        "user_agent": log.user_agent,
        "created_at": log.created_at.isoformat() if log.created_at else None
    }


@router.get("/actions/list", response_model=List[Dict[str, Any]])
async def get_action_list(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """
    获取操作类型列表
    """
    check_admin_permission(current_user)
    
    actions = []
    for action in LogAction:
        actions.append({
            "value": action.value,
            "label": action.value.replace("_", " ").title()
        })
    
    return actions

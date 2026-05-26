"""
操作日志API接口
- 获取操作日志列表
- 日志详情查询
- 日志过滤和搜索
- 整合端口切换日志
"""

import logging
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, desc, union_all
from typing import Dict, Any, List, Optional
from pydantic import BaseModel, Field
from app.db.database import get_db
from app.api.deps import get_current_active_user
from app.models.user import User, UserRole
from app.models.audit_log import AuditLog, LogAction
from app.models.port_switch_log import PortSwitchLog

router = APIRouter()

# 配置日志
logger = logging.getLogger(__name__)


def check_admin_permission(user: User):
    """检查用户是否有管理员权限"""
    if user.role not in [UserRole.admin, UserRole.manager, UserRole.director, UserRole.reception]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="无权访问，仅管理员可用"
        )


@router.get("/", response_model=Dict[str, Any])
async def get_audit_logs(
    action: Optional[str] = Query(None, description="操作类型"),
    resource_type: Optional[str] = Query(None, description="资源类型/模块"),
    username: Optional[str] = Query(None, description="操作人"),
    start_time: Optional[str] = Query(None, description="开始时间"),
    end_time: Optional[str] = Query(None, description="结束时间"),
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """
    获取操作日志列表（包含端口切换日志）
    """
    check_admin_permission(current_user)
    
    # 获取普通操作日志
    audit_query = select(AuditLog)
    
    if action:
        audit_query = audit_query.where(AuditLog.action == action)
    
    if resource_type:
        audit_query = audit_query.where(AuditLog.resource_type == resource_type)
    
    if username:
        audit_query = audit_query.where(AuditLog.username.like(f"%{username}%"))
    
    if start_time:
        from datetime import datetime
        try:
            start = datetime.fromisoformat(start_time)
            audit_query = audit_query.where(AuditLog.created_at >= start)
        except ValueError:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="开始时间格式错误，请使用ISO格式"
            )
    
    if end_time:
        from datetime import datetime
        try:
            end = datetime.fromisoformat(end_time)
            audit_query = audit_query.where(AuditLog.created_at <= end)
        except ValueError:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="结束时间格式错误，请使用ISO格式"
            )
    
    # 计算普通日志总数
    audit_total_query = select(func.count(AuditLog.id))
    if action:
        audit_total_query = audit_total_query.where(AuditLog.action == action)
    if resource_type:
        audit_total_query = audit_total_query.where(AuditLog.resource_type == resource_type)
    if username:
        audit_total_query = audit_total_query.where(AuditLog.username.like(f"%{username}%"))
    
    audit_total = await db.scalar(audit_total_query)
    
    # 获取分页数据
    audit_query = audit_query.order_by(desc(AuditLog.created_at)).offset(skip).limit(limit)
    audit_result = await db.execute(audit_query)
    audit_logs = audit_result.scalars().all()
    
    # 获取端口切换日志
    port_query = select(PortSwitchLog)
    
    if username:
        port_query = port_query.where(PortSwitchLog.user_name.like(f"%{username}%"))
    
    port_result = await db.execute(port_query.order_by(desc(PortSwitchLog.created_at)))
    port_logs = port_result.scalars().all()
    
    port_total = len(port_logs)
    
    # 构建返回数据
    log_list = []
    
    # 添加普通操作日志
    for log in audit_logs:
        log_list.append({
            "id": log.id,
            "log_type": "audit",
            "user_id": log.user_id,
            "username": log.username,
            "action": log.action.value if hasattr(log.action, 'value') else log.action,
            "resource_type": log.resource_type,
            "resource_id": log.resource_id,
            "resource_name": log.resource_name,
            "old_value": log.old_value,
            "new_value": log.new_value,
            "ip_address": log.ip_address,
            "user_agent": log.user_agent,
            "created_at": log.created_at.isoformat() if log.created_at else None
        })
    
    # 添加端口切换日志
    for log in port_logs[:limit]:
        log_list.append({
            "id": log.id,
            "log_type": "port_switch",
            "user_id": log.user_id,
            "username": log.user_name,
            "action": "PORT_SWITCH",
            "resource_type": "port",
            "resource_id": None,
            "resource_name": f"{log.source_port} -> {log.target_port}",
            "old_value": {"port": log.source_port},
            "new_value": {"port": log.target_port, "success": log.success, "error_message": log.error_message},
            "ip_address": None,
            "user_agent": None,
            "device_info": log.device_info,
            "created_at": log.created_at.isoformat() if log.created_at else None
        })
    
    # 按时间排序
    log_list.sort(key=lambda x: x["created_at"] or "", reverse=True)
    
    # 分页处理
    log_list = log_list[skip:skip + limit]
    
    return {
        "list": log_list,
        "total": (audit_total or 0) + port_total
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
        "action": log.action.value if hasattr(log.action, 'value') else log.action,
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

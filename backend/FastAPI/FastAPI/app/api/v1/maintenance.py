from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List, Optional, Dict, Any
from sqlalchemy import func, select
from datetime import datetime

from app.db.database import get_db
from app.api.deps import get_current_active_user
from app.models.user import User
from app.models.problem_feedback import ProblemFeedback, ProblemFeedbackStatus, ProblemFeedbackPriority, ProblemFeedbackType
from app.models.whitelist import Whitelist
from app.schemas.problem_feedback import ProblemFeedbackCreate, ProblemFeedbackUpdate, ProblemFeedbackResponse, MaintenanceCreate, ProblemFeedbackMediaCreate
from app.services.problem_feedback_service import problem_feedback_service

router = APIRouter(tags=["物业维修"])

async def require_whitelist(db: AsyncSession, user_id: int):
    """检查用户是否在白名单中"""
    result = await db.execute(select(Whitelist).where(Whitelist.user_id == user_id))
    if not result.scalars().first():
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="您不在白名单中，无法使用此功能"
        )


@router.get("/types", response_model=dict)
async def get_maintenance_types():
    maintenance_types = [
        {"value": "water", "label": "水管维修", "icon": "💧", "description": "水龙头、水管、热水器等"},
        {"value": "electricity", "label": "电路维修", "icon": "⚡", "description": "电路故障、灯具维修等"},
        {"value": "internet", "label": "网络维修", "icon": "📶", "description": "宽带、Wi-Fi等"},
        {"value": "gas", "label": "燃气维修", "icon": "🔥", "description": "燃气管道、热水器等"},
        {"value": "appliance", "label": "家电维修", "icon": "🔧", "description": "空调、洗衣机等"},
        {"value": "repair", "label": "综合维修", "icon": "🛠️", "description": "其他维修事项"}
    ]
    
    return {
        "code": 200,
        "message": "获取成功",
        "data": maintenance_types
    }


@router.post("", response_model=dict, status_code=status.HTTP_201_CREATED)
async def create_maintenance_request(
    request_data: MaintenanceCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    # 检查用户是否在白名单中
    await require_whitelist(db, current_user.id)
    
    # 构建联系方式：优先使用 contact_info，其次使用 contact.contact_phone 或 location.room
    contact_info = request_data.contact_info
    if not contact_info:
        if request_data.contact and request_data.contact.contact_phone:
            contact_info = request_data.contact.contact_phone
        elif request_data.location and request_data.location.room:
            contact_info = request_data.location.room
        elif request_data.household_number:
            contact_info = request_data.household_number
    
    # 确定房号：优先使用 room_number，其次使用 household_number 或 location.room
    room_number = request_data.room_number
    if not room_number:
        if request_data.household_number:
            room_number = request_data.household_number
        elif request_data.location and request_data.location.room:
            room_number = request_data.location.room
    
    # 如果有联系电话，追加到联系方式中
    if request_data.contact and request_data.contact.contact_phone:
        if contact_info:
            contact_info = f"{contact_info} | {request_data.contact.contact_phone}"
        else:
            contact_info = request_data.contact.contact_phone
    
    # 构建媒体文件列表
    media_files = None
    if request_data.media_files:
        media_files = []
        for media in request_data.media_files:
            media_files.append(ProblemFeedbackMediaCreate(
                media_type=media.media_type,
                file_url=media.file_url,
                thumbnail_url=media.thumbnail_url,
                file_size=media.file_size,
                duration=media.duration
            ))
    
    feedback_data = ProblemFeedbackCreate(
        type=request_data.type,
        title=request_data.title,
        description=request_data.description,
        contact_info=contact_info,
        priority=ProblemFeedbackPriority.medium,
        media_files=media_files
    )
    
    repair_time_dt = None
    if request_data.repair_time:
        repair_time_dt = datetime.strptime(request_data.repair_time, "%Y-%m-%d %H:%M")
    
    feedback = await problem_feedback_service.create_feedback(
        db=db,
        user_id=current_user.id,
        feedback_data=feedback_data,
        repair_time=repair_time_dt,
        entrance_info=request_data.entrance_info,
        room_number=room_number,
        is_maintenance=True
    )
    
    return {
        "code": 200,
        "message": "提交成功",
        "data": feedback
    }


@router.get("", response_model=Dict[str, Any])
async def get_maintenance_list(
    page: int = Query(1, ge=1),
    limit: int = Query(10, ge=1, le=100),
    status: Optional[ProblemFeedbackStatus] = Query(None),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    skip = (page - 1) * limit
    
    feedbacks = await problem_feedback_service.get_user_feedbacks(
        db=db,
        user_id=current_user.id,
        skip=skip,
        limit=limit,
        status=status.value if status else None,
        feedback_type=None,
        priority=None
    )
    
    # 过滤出物业维修工单
    maintenance_feedbacks = [f for f in feedbacks if f.get("is_maintenance")]
    
    # 获取总数
    total = await problem_feedback_service.get_user_feedback_count(
        db=db,
        user_id=current_user.id,
        status=status.value if status else None,
        feedback_type=None,
        priority=None
    )
    
    return {
        "code": 200,
        "message": "获取成功",
        "data": {
            "items": maintenance_feedbacks,
            "total": total
        }
    }


@router.get("/{feedback_id}", response_model=dict)
async def get_maintenance_detail(
    feedback_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    feedback = await problem_feedback_service.get_feedback_by_id(
        db, feedback_id, current_user.id
    )
    
    if not feedback:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="工单不存在"
        )
    
    return {
        "code": 200,
        "message": "获取成功",
        "data": feedback
    }


@router.post("/{feedback_id}/complete", response_model=dict)
async def complete_maintenance_order(
    feedback_id: int,
    solution: Optional[str] = None,
    media_files: Optional[List[dict]] = None,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """
    完成物业维修工单
    - 支持维修人员上传维修照片/视频/音频
    """
    feedback = await problem_feedback_service.get_feedback_by_id(
        db, feedback_id
    )
    
    if not feedback:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="工单不存在"
        )
    
    from app.models.problem_feedback import ProblemFeedback
    query = select(ProblemFeedback).where(ProblemFeedback.id == feedback_id)
    result = await db.execute(query)
    feedback_obj = result.scalar_one_or_none()
    
    if not feedback_obj:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="工单不存在"
        )
    
    completed_feedback = await problem_feedback_service.complete_feedback(
        db, feedback_obj, solution, media_files
    )
    
    return {
        "code": 200,
        "message": "工单已完成",
        "data": completed_feedback
    }
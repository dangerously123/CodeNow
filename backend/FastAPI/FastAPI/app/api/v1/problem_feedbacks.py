from fastapi import APIRouter, Depends, HTTPException, status, Query, UploadFile, File, Form
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List, Optional, Dict, Any
from app.db.database import get_db
from app.api.deps import get_current_active_user
from app.models.user import User, UserRole
from app.models.problem_feedback import ProblemFeedbackType, ProblemFeedbackStatus, ProblemFeedbackPriority
from app.schemas.problem_feedback import (
    ProblemFeedbackCreate, ProblemFeedbackUpdate, ProblemFeedbackResponse, ProblemFeedbackCreateResponse,
    ProblemFeedbackListResponse, ProblemFeedbackStatusUpdate, ProblemFeedbackAssign,
    ProblemFeedbackCommentCreate, ProblemFeedbackCommentResponse,
    ProblemFeedbackTimelineResponse, ProblemFeedbackTimelineItem
)
from app.services.problem_feedback_service import problem_feedback_service
from app.core.config import settings

router = APIRouter()


@router.post("", response_model=ProblemFeedbackCreateResponse)
async def create_problem_feedback(
    feedback_data: ProblemFeedbackCreate,
    db: AsyncSession = Depends(get_db)
):
    """创建问题反馈"""
    # 暂时移除权限检查，允许无认证访问
    # 模拟一个用户ID
    user_id = 1
    
    # 检查用户是否存在，如果不存在则创建一个默认用户
    from sqlalchemy import select
    from app.models.user import User, UserRole, UserStatus
    from app.core.security import get_password_hash
    
    query = select(User).where(User.id == user_id)
    result = await db.execute(query)
    user = result.scalar_one_or_none()
    
    if not user:
        # 创建默认用户
        user = User(
            id=user_id,
            username=f"user{user_id}",
            password_hash=get_password_hash("123456"),
            nickname="住户",
            phone="13800138000",
            role=UserRole.resident,
            status=UserStatus.active,
            is_active=True,
            binding_completed=True
        )
        db.add(user)
        await db.commit()
        await db.refresh(user)
    
    feedback = await problem_feedback_service.create_feedback(
        db=db,
        user_id=user.id,
        feedback_data=feedback_data
    )
    return feedback


@router.get("", response_model=Dict[str, Any])
async def get_problem_feedbacks(
    page: int = Query(1, ge=1),
    limit: int = Query(10, ge=1, le=100),
    status: Optional[ProblemFeedbackStatus] = Query(None),
    type: Optional[ProblemFeedbackType] = Query(None, alias="type"),
    priority: Optional[ProblemFeedbackPriority] = Query(None),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """获取问题反馈列表 - 仅返回当前用户的反馈"""
    skip = (page - 1) * limit
    
    # 获取当前用户的问题反馈列表
    feedbacks = await problem_feedback_service.get_user_feedbacks(
        db=db,
        user_id=current_user.id,
        skip=skip,
        limit=limit,
        status=status,
        feedback_type=type,
        priority=priority
    )
    
    # 计算当前用户的问题反馈总数
    total = await problem_feedback_service.get_user_feedback_count(
        db=db,
        user_id=current_user.id,
        status=status,
        feedback_type=type,
        priority=priority
    )
    
    return {
        "items": feedbacks,
        "total": total,
        "page": page,
        "limit": limit
    }


@router.get("/{feedback_id}", response_model=ProblemFeedbackResponse)
async def get_problem_feedback_detail(
    feedback_id: int,
    db: AsyncSession = Depends(get_db)
):
    """获取问题反馈详情"""
    # 暂时移除权限检查，允许无认证访问
    # 模拟一个用户ID
    user_id = 1
    
    # 管理员和所有工作人员可以查看所有问题反馈
    # 这里我们假设所有访问者都是工作人员
    feedback = await problem_feedback_service.get_feedback_by_id(
        db, feedback_id
    )
    if not feedback:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="问题反馈不存在"
        )
    return feedback


@router.put("/{feedback_id}", response_model=ProblemFeedbackResponse)
async def update_problem_feedback(
    feedback_id: int,
    feedback_data: ProblemFeedbackUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """更新问题反馈信息"""
    feedback = await problem_feedback_service.get_feedback_by_id(
        db, feedback_id, current_user.id
    )
    if not feedback:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="问题反馈不存在"
        )
    
    # 只允许在待处理状态下修改
    if feedback.get("status") != ProblemFeedbackStatus.pending:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="问题反馈状态不允许修改"
        )
    
    # 由于服务层现在返回的是字典，我们需要从数据库中获取原始对象
    from app.models.problem_feedback import ProblemFeedback
    from sqlalchemy import select
    
    query = select(ProblemFeedback).where(ProblemFeedback.id == feedback_id)
    result = await db.execute(query)
    feedback_obj = result.scalar_one_or_none()
    
    if not feedback_obj:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="问题反馈不存在"
        )
    
    updated_feedback = await problem_feedback_service.update_feedback(
        db, feedback_obj, feedback_data
    )
    return updated_feedback


@router.get("/{feedback_id}/timeline", response_model=ProblemFeedbackTimelineResponse)
async def get_problem_feedback_timeline(
    feedback_id: int,
    db: AsyncSession = Depends(get_db)
):
    """获取问题反馈处理时间轴"""
    # 暂时移除权限检查，允许无认证访问
    # 模拟一个用户ID
    user_id = 1
    
    # 管理员和所有工作人员可以查看所有问题反馈的时间轴
    # 这里我们假设所有访问者都是工作人员
    feedback = await problem_feedback_service.get_feedback_by_id(
        db, feedback_id
    )
    
    if not feedback:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="问题反馈不存在"
        )
    
    timeline_data = problem_feedback_service.get_timeline(feedback)
    timeline_items = [ProblemFeedbackTimelineItem(**item) for item in timeline_data]
    
    return ProblemFeedbackTimelineResponse(
        feedback_id=feedback.get("id"),
        feedback_no=feedback.get("feedback_no"),
        current_status=feedback.get("status"),
        timeline=timeline_items
    )


@router.post("/{feedback_id}/comments", response_model=ProblemFeedbackCommentResponse)
async def add_problem_feedback_comment(
    feedback_id: int,
    comment_data: ProblemFeedbackCommentCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """添加评论/留言"""
    # 暂时移除权限检查，允许无认证访问
    # 模拟一个用户ID
    user_id = 1
    
    # 管理员和所有工作人员可以为所有问题反馈添加评论
    # 这里我们假设所有访问者都是工作人员
    feedback = await problem_feedback_service.get_feedback_by_id(
        db, feedback_id
    )
    if not feedback:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="问题反馈不存在"
        )
    
    comment = await problem_feedback_service.add_comment(
        db, feedback_id, current_user.id, comment_data.content, comment_data.media_urls
    )
    
    return ProblemFeedbackCommentResponse(
        id=comment.get("id"),
        user_id=comment.get("user_id"),
        user_nickname=current_user.nickname,
        user_avatar=current_user.avatar_url,
        content=comment.get("content"),
        media_urls=comment.get("media_urls"),
        comment_type=comment.get("comment_type"),
        created_at=comment.get("created_at")
    )


@router.get("/{feedback_id}/comments", response_model=List[ProblemFeedbackCommentResponse])
async def get_problem_feedback_comments(
    feedback_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """获取评论列表"""
    # 暂时移除权限检查，允许无认证访问
    # 模拟一个用户ID
    user_id = 1
    
    # 管理员和所有工作人员可以查看所有问题反馈的评论
    # 这里我们假设所有访问者都是工作人员
    feedback = await problem_feedback_service.get_feedback_by_id(
        db, feedback_id
    )
    if not feedback:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="问题反馈不存在"
        )
    
    comments = await problem_feedback_service.get_comments(db, feedback_id)
    
    result = []
    for comment in comments:
        result.append(ProblemFeedbackCommentResponse(
            id=comment.get("id"),
            user_id=comment.get("user_id"),
            user_nickname=current_user.nickname,  # 使用当前用户的昵称
            user_avatar=current_user.avatar_url,  # 使用当前用户的头像
            content=comment.get("content"),
            media_urls=comment.get("media_urls"),
            comment_type=comment.get("comment_type"),
            created_at=comment.get("created_at")
        ))
    
    return result


# ========== 管理人员接口 ==========

@router.get("/admin/all", response_model=Dict[str, Any])
async def get_all_problem_feedbacks(
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100),
    status: Optional[ProblemFeedbackStatus] = Query(None),
    type: Optional[ProblemFeedbackType] = Query(None, alias="type"),
    priority: Optional[ProblemFeedbackPriority] = Query(None),
    assignee_id: Optional[int] = Query(None),
    db: AsyncSession = Depends(get_db)
):
    """获取所有问题反馈（管理员/职工用）"""
    # 暂时移除权限检查，允许无认证访问
    
    feedbacks = await problem_feedback_service.get_all_feedbacks(
        db=db,
        skip=skip,
        limit=limit,
        status=status,
        feedback_type=type,
        priority=priority,
        assignee_id=assignee_id
    )
    
    # 计算总数
    total = await problem_feedback_service.get_all_feedback_count(
        db=db,
        status=status,
        feedback_type=type,
        priority=priority,
        assignee_id=assignee_id
    )
    
    return {
        "items": feedbacks,
        "total": total,
        "skip": skip,
        "limit": limit
    }


@router.get("/staff/assigned", response_model=Dict[str, Any])
async def get_assigned_problem_feedbacks(
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100),
    status: Optional[ProblemFeedbackStatus] = Query(None),
    user_id: int = Query(1, description="用户ID"),
    db: AsyncSession = Depends(get_db)
):
    """获取分配给当前职工的问题反馈"""
    # 暂时移除权限检查，允许无认证访问
    
    feedbacks = await problem_feedback_service.get_all_feedbacks(
        db=db,
        skip=skip,
        limit=limit,
        status=status,
        assignee_id=user_id
    )
    
    total = await problem_feedback_service.get_all_feedback_count(
        db=db,
        status=status,
        assignee_id=user_id
    )
    
    return {
        "items": feedbacks,
        "total": total,
        "skip": skip,
        "limit": limit
    }


@router.post("/admin/{feedback_id}/assign", response_model=ProblemFeedbackResponse)
async def assign_problem_feedback(
    feedback_id: int,
    assign_data: ProblemFeedbackAssign,
    db: AsyncSession = Depends(get_db)
):
    """分配问题反馈（管理员用）"""
    # 暂时移除权限检查，允许无认证访问
    
    feedback = await problem_feedback_service.get_feedback_by_id(db, feedback_id)
    if not feedback:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="问题反馈不存在"
        )
    
    # 由于服务层现在返回的是字典，我们需要从数据库中获取原始对象
    from app.models.problem_feedback import ProblemFeedback
    from sqlalchemy import select
    
    query = select(ProblemFeedback).where(ProblemFeedback.id == feedback_id)
    result = await db.execute(query)
    feedback_obj = result.scalar_one_or_none()
    
    if not feedback_obj:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="问题反馈不存在"
        )
    
    updated_feedback = await problem_feedback_service.assign_feedback(db, feedback_obj, assign_data)
    return updated_feedback


@router.post("/admin/{feedback_id}/status", response_model=Dict[str, Any])
async def update_problem_feedback_status(
    feedback_id: int,
    status_data: ProblemFeedbackStatusUpdate,
    db: AsyncSession = Depends(get_db)
):
    """更新问题反馈状态（职工/管理员用）"""
    # 暂时移除权限检查，允许无认证访问
    
    # 从数据库中获取原始对象
    from app.models.problem_feedback import ProblemFeedback
    from sqlalchemy import select
    from app.core.websocket_manager import connection_manager
    
    query = select(ProblemFeedback).where(ProblemFeedback.id == feedback_id)
    result = await db.execute(query)
    feedback_obj = result.scalar_one_or_none()
    
    if not feedback_obj:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="问题反馈不存在"
        )
    
    old_status = feedback_obj.status.value
    
    # 确保 status_data 是正确的格式
    updated_feedback = await problem_feedback_service.update_status(
        db, feedback_obj, status_data, 1
    )
    await db.commit()
    
    # 发送状态变更通知
    new_status = status_data.status.value
    status_display_map = {
        "pending": "待处理",
        "processing": "处理中",
        "resolved": "已解决",
        "closed": "已关闭",
        "completed": "已完成"
    }
    
    notification_message = {
        "type": "status_change",
        "order_id": feedback_id,
        "business_type": "problem_feedback",
        "old_status": old_status,
        "new_status": new_status,
        "new_status_display": status_display_map.get(new_status, new_status),
        "message": f"工单状态已更新为{status_display_map.get(new_status, new_status)}",
        "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    }
    
    # 发送给管理员
    await connection_manager.broadcast(notification_message)
    
    return {"success": True, "data": updated_feedback}


@router.put("/admin/{feedback_id}", response_model=ProblemFeedbackResponse)
async def admin_update_problem_feedback(
    feedback_id: int,
    feedback_data: ProblemFeedbackUpdate,
    db: AsyncSession = Depends(get_db)
):
    """管理员更新问题反馈（无状态限制）"""
    # 暂时移除权限检查，允许无认证访问
    
    # 从数据库中获取原始对象
    from app.models.problem_feedback import ProblemFeedback
    from sqlalchemy import select
    
    query = select(ProblemFeedback).where(ProblemFeedback.id == feedback_id)
    result = await db.execute(query)
    feedback_obj = result.scalar_one_or_none()
    
    if not feedback_obj:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="问题反馈不存在"
        )
    
    updated_feedback = await problem_feedback_service.update_feedback(
        db, feedback_obj, feedback_data
    )
    return updated_feedback

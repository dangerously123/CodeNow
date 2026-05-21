"""
工作人员API接口
- 工作人员首页
- 工单管理（接单、处理、完成）
- 统计信息
"""

from fastapi import APIRouter, Depends, HTTPException, status, Query, Body
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, desc
from typing import Dict, Any, List, Optional
from datetime import datetime, timedelta
from app.db.database import get_db
from app.api.deps import get_current_active_user
from app.models.user import User, UserRole
from app.models.feedback import Feedback, FeedbackStatus, FeedbackType, FeedbackMedia
from app.schemas.feedback import FeedbackListResponse, FeedbackResponse, FeedbackStatusUpdate
from app.services.feedback_service import feedback_service

router = APIRouter()


def check_staff_permission(user: User):
    """检查用户是否有工作人员权限"""
    if user.role not in ["staff_maintenance", "staff_venue", "staff_restaurant", "manager", "admin"]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="无权访问，仅工作人员可用"
        )


@router.get("/home", response_model=Dict[str, Any])
async def get_staff_home_data(
    user_id: int = Query(1, description="用户ID"),
    db: AsyncSession = Depends(get_db)
):
    """
    获取工作人员首页数据
    - 今日统计
    - 待处理工单
    - 快捷入口
    """
    # 暂时移除权限检查，允许无认证访问
    
    # 获取用户信息
    user = await db.get(User, user_id)
    user_nickname = user.nickname if user else "工作人员"
    user_role = user.role if user else "staff_maintenance"
    
    # 获取今日日期范围
    today = datetime.now().date()
    today_start = datetime.combine(today, datetime.min.time())
    today_end = datetime.combine(today, datetime.max.time())
    
    # 统计今日数据
    today_stats = await get_today_stats(db, user_id, today_start, today_end)
    
    # 获取待处理工单（按状态筛选）
    pending_feedbacks = await get_pending_feedbacks(db, user_id)
    
    # 获取最新待接单（未分配给我的）
    new_feedbacks = await get_new_feedbacks(db, user_id)
    
    # 角色显示映射
    role_display_map = {
        "staff": "工作人员",
        "staff_maintenance": "工作人员（维修）",
        "staff_venue": "工作人员（场馆）",
        "staff_restaurant": "工作人员（餐厅）",
        "manager": "管理员",
        "admin": "系统管理员",
        "resident": "住户"
    }
    
    return {
        "user": {
            "id": user_id,
            "nickname": user_nickname,
            "role": user_role,
            "role_display": role_display_map.get(user_role, "工作人员"),
            "avatar_url": user.avatar_url if user else ""
        },
        "today_stats": today_stats,
        "pending_feedbacks": [FeedbackListResponse.model_validate(f) for f in pending_feedbacks],
        "new_feedbacks": [FeedbackListResponse.model_validate(f) for f in new_feedbacks],
        "quick_actions": [
            {
                "id": "accept_order",
                "name": "待接单",
                "icon": "clipboard",
                "count": today_stats["pending_accept"],
                "path": "/pages/worker/order/index?tab=pending"
            },
            {
                "id": "processing",
                "name": "进行中",
                "icon": "tool",
                "count": today_stats["processing"],
                "path": "/pages/worker/order/index?tab=processing"
            },
            {
                "id": "completed",
                "name": "已完成",
                "icon": "check",
                "count": today_stats["completed_today"],
                "path": "/pages/worker/order/index?tab=completed"
            }
        ],
        # TabBar配置（工作人员专用）
        "tabbar": {
            "active": "task",
            "items": [
                {"id": "task", "name": "任务", "icon": "task", "path": "/pages/worker/task/index"},
                {"id": "stats", "name": "统计", "icon": "chart", "path": "/pages/worker/stats/index"},
                {"id": "profile", "name": "我的", "icon": "user", "path": "/pages/worker/profile/index"}
            ]
        }
    }


@router.get("/orders", response_model=Dict[str, Any])
async def get_staff_orders(
    tab: str = Query("all", description="筛选标签: all-全部, pending-待接单, processing-进行中, completed-已完成"),
    user_id: int = Query(1, description="用户ID"),
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100),
    db: AsyncSession = Depends(get_db)
):
    """
    获取工作人员工单列表
    - 全部：所有工单
    - 待接单：status=submitted 未分配的
    - 进行中：status=assigned/processing 且 assignee_id=当前用户
    - 已完成：status=completed/pending_review 且 assignee_id=当前用户
    """
    # 暂时移除权限检查，允许无认证访问
    
    query = select(Feedback)
    
    if tab == "pending":
        # 待接单：已提交但未分配
        query = query.where(
            Feedback.status == FeedbackStatus.submitted,
            Feedback.assignee_id.is_(None)
        )
    elif tab == "processing":
        # 进行中：已分配给我且状态为assigned或processing
        query = query.where(
            Feedback.assignee_id == user_id,
            Feedback.status.in_([FeedbackStatus.assigned, FeedbackStatus.processing])
        )
    elif tab == "completed":
        # 已完成：分配给我且状态为completed或pending_review
        query = query.where(
            Feedback.assignee_id == user_id,
            Feedback.status.in_([FeedbackStatus.completed, FeedbackStatus.pending_review])
        )
    elif tab == "rejected":
        # 已驳回：分配给我且状态为rejected
        query = query.where(
            Feedback.assignee_id == user_id,
            Feedback.status == FeedbackStatus.rejected
        )
    else:
        # 全部：待接单的 + 分配给我的（包括被驳回的）
        query = query.where(
            (Feedback.status == FeedbackStatus.submitted) |
            (Feedback.assignee_id == user_id)
        )
    
    query = query.order_by(desc(Feedback.created_at)).offset(skip).limit(limit)
    result = await db.execute(query)
    feedbacks = result.scalars().all()
    
    # 获取各状态数量统计
    stats = await get_order_stats(db, user_id)
    
    return {
        "list": [FeedbackListResponse.model_validate(f) for f in feedbacks],
        "stats": stats,
        "tab": tab
    }


@router.post("/orders/{feedback_id}/accept", response_model=FeedbackResponse)
async def accept_order(
    feedback_id: int,
    request_data: Dict[str, Any] = Body(...),
    db: AsyncSession = Depends(get_db)
):
    user_id = request_data.get('user_id', 1)
    """
    接单
    - 将工单状态从 submitted 改为 assigned
    - 设置 assignee_id 为当前用户
    """
    # 暂时移除权限检查，允许无认证访问
    
    # 获取工单
    feedback = await feedback_service.get_feedback_by_id(db, feedback_id)
    if not feedback:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="工单不存在"
        )
    
    # 检查状态
    if feedback.status != FeedbackStatus.submitted:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="该工单已被接单或处理中"
        )
    
    if feedback.assignee_id is not None:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="该工单已被其他工作人员接单"
        )
    
    # 更新工单
    feedback.assignee_id = user_id
    feedback.status = FeedbackStatus.assigned
    feedback.assigned_at = datetime.now()
    
    await db.commit()
    await db.refresh(feedback)
    
    return feedback


@router.post("/orders/{feedback_id}/start", response_model=FeedbackResponse)
async def start_processing(
    feedback_id: int,
    request_data: Dict[str, Any] = Body(...),
    db: AsyncSession = Depends(get_db)
):
    user_id = request_data.get('user_id', 1)
    """
    开始处理
    - 将工单状态从 assigned 改为 processing
    """
    # 暂时移除权限检查，允许无认证访问
    
    feedback = await feedback_service.get_feedback_by_id(db, feedback_id)
    if not feedback:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="工单不存在"
        )
    
    # 检查权限
    if feedback.assignee_id != user_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="无权处理此工单"
        )
    
    if feedback.status not in [FeedbackStatus.assigned, FeedbackStatus.rejected]:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="工单状态不正确，无法开始处理"
        )
    
    feedback.status = FeedbackStatus.processing
    await db.commit()
    await db.refresh(feedback)
    
    return feedback


@router.post("/orders/{feedback_id}/complete", response_model=FeedbackResponse)
async def complete_order(
    feedback_id: int,
    solution: str,
    user_id: int = Query(1, description="用户ID"),
    media_urls: Optional[List[str]] = None,
    db: AsyncSession = Depends(get_db)
):
    """
    完成工单
    - 将工单状态从 processing 改为 pending_review
    - 填写解决方案
    - 上传完成照片/附件
    """
    # 暂时移除权限检查，允许无认证访问
    
    feedback = await feedback_service.get_feedback_by_id(db, feedback_id)
    if not feedback:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="工单不存在"
        )
    
    if feedback.assignee_id != user_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="无权处理此工单"
        )
    
    if feedback.status != FeedbackStatus.processing:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="工单状态不正确，无法完成"
        )
    
    feedback.status = FeedbackStatus.pending_review
    feedback.solution = solution
    feedback.completed_at = datetime.now()
    
    # 保存维修人员上传的媒体文件
    if media_urls and isinstance(media_urls, list):
        for file_url in media_urls:
            if file_url and not file_url.startswith('wxfile://'):
                # 判断文件类型
                media_type = 'image'
                if file_url.lower().endswith(('.mp4', '.mov', '.avi', '.mkv')):
                    media_type = 'video'
                elif file_url.lower().endswith(('.mp3', '.wav', '.aac', '.amr')):
                    media_type = 'voice'
                
                media = FeedbackMedia(
                    feedback_id=feedback_id,
                    media_type=media_type,
                    file_url=file_url,
                    uploader_type='staff'  # 标记为维修人员上传
                )
                db.add(media)
    
    await db.commit()
    await db.refresh(feedback)
    
    return feedback


@router.get("/stats", response_model=Dict[str, Any])
async def get_staff_stats(
    period: str = Query("week", description="统计周期: day-今日, week-本周, month-本月"),
    user_id: int = Query(1, description="用户ID"),
    db: AsyncSession = Depends(get_db)
):
    """
    获取工作人员统计数据
    """
    # 暂时移除权限检查，允许无认证访问
    
    # 计算时间范围
    now = datetime.now()
    if period == "day":
        start_time = datetime.combine(now.date(), datetime.min.time())
        end_time = now
    elif period == "week":
        start_time = now - timedelta(days=7)
        end_time = now
    else:  # month
        start_time = now - timedelta(days=30)
        end_time = now
    
    # 查询统计数据
    stats = await db.execute(
        select(
            func.count(Feedback.id).label("total"),
            func.sum(Feedback.status.in_([FeedbackStatus.completed, FeedbackStatus.pending_review])).label("completed"),
            func.avg(Feedback.rating).label("avg_rating")
        )
        .where(
            Feedback.assignee_id == user_id,
            Feedback.created_at >= start_time,
            Feedback.created_at <= end_time
        )
    )
    
    row = stats.first()
    
    # 按状态统计
    status_stats = await db.execute(
        select(Feedback.status, func.count(Feedback.id))
        .where(
            Feedback.assignee_id == user_id,
            Feedback.created_at >= start_time,
            Feedback.created_at <= end_time
        )
        .group_by(Feedback.status)
    )
    status_dict = {status.value: count for status, count in status_stats.all()}
    
    return {
        "period": period,
        "summary": {
            "total_orders": row.total or 0,
            "completed_orders": row.completed or 0,
            "avg_rating": round(row.avg_rating, 1) if row.avg_rating else 0,
            "completion_rate": round((row.completed / row.total * 100), 1) if row.total else 0
        },
        "by_status": status_dict,
        "by_type": await get_stats_by_type(db, user_id, start_time, end_time)
    }


@router.get("", response_model=List[Dict[str, Any]])
async def get_staff_list(
    db: AsyncSession = Depends(get_db)
):
    """
    获取工作人员列表
    """
    # 暂时移除权限检查，允许无认证访问
    
    # 查询所有工作人员
    result = await db.execute(
        select(User)
        .where(User.role.in_(["staff_maintenance", "staff_venue", "staff_restaurant", "manager", "admin"]))
        .order_by(User.id)
    )
    staff_list = result.scalars().all()
    
    return [
        {
            "id": staff.id,
            "name": staff.nickname,
            "phone": staff.phone,
            "department": staff.building,
            "role": staff.role,
            "role_display": get_staff_role_display(staff.role)
        }
        for staff in staff_list
    ]


# ========== 辅助函数 ==========

def get_staff_role_display(role: str) -> str:
    """获取工作人员角色中文显示"""
    role_map = {
        "resident": "住户",
        "staff": "工作人员",
        "staff_maintenance": "工作人员（维修）",
        "staff_venue": "工作人员（场馆）",
        "staff_restaurant": "工作人员（餐厅）",
        "manager": "管理员",
        "admin": "系统管理员"
    }
    return role_map.get(role, role)


async def get_today_stats(db: AsyncSession, user_id: int, today_start: datetime, today_end: datetime) -> Dict[str, int]:
    """获取今日统计数据"""
    # 待接单数量
    pending_accept = await db.scalar(
        select(func.count(Feedback.id))
        .where(
            Feedback.status == FeedbackStatus.submitted,
            Feedback.assignee_id.is_(None)
        )
    )
    
    # 我进行中的数量
    processing = await db.scalar(
        select(func.count(Feedback.id))
        .where(
            Feedback.assignee_id == user_id,
            Feedback.status.in_([FeedbackStatus.assigned, FeedbackStatus.processing])
        )
    )
    
    # 我被驳回的数量
    rejected = await db.scalar(
        select(func.count(Feedback.id))
        .where(
            Feedback.assignee_id == user_id,
            Feedback.status == FeedbackStatus.rejected
        )
    )
    
    # 今日已完成（包括待审核）
    completed_today = await db.scalar(
        select(func.count(Feedback.id))
        .where(
            Feedback.assignee_id == user_id,
            Feedback.status.in_([FeedbackStatus.completed, FeedbackStatus.pending_review]),
            Feedback.completed_at >= today_start,
            Feedback.completed_at <= today_end
        )
    )
    
    return {
        "pending_accept": pending_accept or 0,
        "processing": processing or 0,
        "rejected": rejected or 0,
        "completed_today": completed_today or 0
    }


async def get_pending_feedbacks(db: AsyncSession, user_id: int) -> List[Feedback]:
    """获取我进行中的工单"""
    result = await db.execute(
        select(Feedback)
        .where(
            Feedback.assignee_id == user_id,
            Feedback.status.in_([FeedbackStatus.assigned, FeedbackStatus.processing, FeedbackStatus.rejected])
        )
        .order_by(desc(Feedback.assigned_at))
        .limit(5)
    )
    return result.scalars().all()


async def get_new_feedbacks(db: AsyncSession, user_id: int) -> List[Feedback]:
    """获取最新待接单"""
    result = await db.execute(
        select(Feedback)
        .where(
            Feedback.status == FeedbackStatus.submitted,
            Feedback.assignee_id.is_(None)
        )
        .order_by(desc(Feedback.created_at))
        .limit(5)
    )
    return result.scalars().all()


async def get_order_stats(db: AsyncSession, user_id: int) -> Dict[str, int]:
    """获取工单统计"""
    # 待接单
    pending = await db.scalar(
        select(func.count(Feedback.id))
        .where(
            Feedback.status == FeedbackStatus.submitted,
            Feedback.assignee_id.is_(None)
        )
    )
    
    # 进行中（我的）
    processing = await db.scalar(
        select(func.count(Feedback.id))
        .where(
            Feedback.assignee_id == user_id,
            Feedback.status.in_([FeedbackStatus.assigned, FeedbackStatus.processing])
        )
    )
    
    # 已完成（我的）
    completed = await db.scalar(
        select(func.count(Feedback.id))
        .where(
            Feedback.assignee_id == user_id,
            Feedback.status.in_([FeedbackStatus.completed, FeedbackStatus.pending_review])
        )
    )
    
    # 被驳回（我的）
    rejected = await db.scalar(
        select(func.count(Feedback.id))
        .where(
            Feedback.assignee_id == user_id,
            Feedback.status == FeedbackStatus.rejected
        )
    )
    
    return {
        "pending": pending or 0,
        "processing": processing or 0,
        "completed": completed or 0,
        "rejected": rejected or 0
    }


async def get_stats_by_type(db: AsyncSession, user_id: int, start_time: datetime, end_time: datetime) -> List[Dict[str, Any]]:
    """按类型统计"""
    result = await db.execute(
        select(Feedback.type, func.count(Feedback.id))
        .where(
            Feedback.assignee_id == user_id,
            Feedback.created_at >= start_time,
            Feedback.created_at <= end_time
        )
        .group_by(Feedback.type)
    )
    
    type_map = {
        "repair": "水电维修",
        "sanitation": "公共卫生",
        "safety": "安全隐患",
        "road_safety": "道路安全",
        "greening": "绿化养护",
        "equipment": "设备故障",
        "noise": "噪音扰民",
        "other": "其他"
    }
    
    return [
        {"type": t, "type_display": type_map.get(t, t), "count": count}
        for t, count in result.all()
    ]

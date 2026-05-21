"""
主任/科长API接口
- 审批管理（查看待审批工单、审批通过、驳回、转交）
- 看板统计
- 人员管理
"""

import logging
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, desc
from typing import Dict, Any, List, Optional
from datetime import datetime, timedelta, timezone
from pydantic import BaseModel, Field
from app.db.database import get_db
from app.api.deps import get_current_active_user
from app.models.user import User, UserRole
from app.models.feedback import Feedback, FeedbackStatus, FeedbackType, FeedbackCategory, FeedbackMedia
from app.schemas.feedback import FeedbackListResponse, FeedbackResponse
from app.services.feedback_service import feedback_service
from app.core.websocket_manager import connection_manager
from app.config.category_mapping import get_main_category

# 配置日志
logger = logging.getLogger(__name__)

router = APIRouter()


def check_manager_permission(user: User):
    """检查用户是否有管理员权限"""
    if user.role not in ["manager", "admin"]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="无权访问，仅管理员可用"
        )


class ApprovalActionRequest(BaseModel):
    """审批操作请求"""
    action: str = Field(..., description="操作类型: approve-通过, reject-驳回, transfer-转交, assign-指派, urge-催办, reassign-转派")
    reason: Optional[str] = Field(None, description="驳回理由或转交说明")
    transfer_to: Optional[int] = Field(None, description="转交给的用户ID")
    assign_to: Optional[int] = Field(None, description="指派给的用户ID")
    reassign_to: Optional[int] = Field(None, description="转派给的用户ID")


@router.get("/approval", response_model=Dict[str, Any])
async def get_approval_list(
    tab: str = Query("all", description="筛选标签: all-全部, pending-待审批, processing-进行中, completed-已完成"),
    status: str = Query(None, description="具体状态筛选: submitted/assigned/processing/pending_review/completed/rejected/rework"),
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100),
    db: AsyncSession = Depends(get_db)
):
    """
    获取审批列表（主任/科长可查看所有工单）
    - tab参数用于分类筛选（兼容旧版）
    - status参数用于具体状态筛选
    """
    # 暂时移除权限检查，允许无认证访问
    
    query = select(Feedback)
    count_query = select(func.count(Feedback.id))
    
    # 优先使用status参数进行筛选
    if status and status != "all":
        query = query.where(Feedback.status == status)
        count_query = count_query.where(Feedback.status == status)
    elif tab == "pending":
        # 待审批：维修人员已完成，等待主任审批
        query = query.where(Feedback.status == FeedbackStatus.pending_review)
        count_query = count_query.where(Feedback.status == FeedbackStatus.pending_review)
    elif tab == "processing":
        # 进行中：已提交、已派单、维修中
        status_list = [FeedbackStatus.submitted, FeedbackStatus.assigned, FeedbackStatus.processing]
        query = query.where(Feedback.status.in_(status_list))
        count_query = count_query.where(Feedback.status.in_(status_list))
    elif tab == "completed":
        # 已完成：主任已审批通过
        query = query.where(Feedback.status == FeedbackStatus.completed)
        count_query = count_query.where(Feedback.status == FeedbackStatus.completed)
    # else: 全部，不添加任何过滤条件
    
    count_result = await db.execute(count_query)
    total = count_result.scalar() or 0
    
    # 获取所有分类，用于显示分类名称
    category_result = await db.execute(select(FeedbackCategory.code, FeedbackCategory.name))
    category_map = {row.code: row.name for row in category_result.all()}
    
    # 获取分页数据
    query = query.order_by(desc(Feedback.created_at)).offset(skip).limit(limit)
    result = await db.execute(query)
    feedbacks = result.scalars().all()
    
    # 手动构建返回数据，避免模型验证失败
    list_data = []
    for f in feedbacks:
        # 获取处理人姓名
        assignee_name = None
        if f.assignee_id:
            assignee = await db.get(User, f.assignee_id)
            assignee_name = assignee.nickname if assignee else None
        
        # 根据状态获取可用操作按钮（简化版，用于列表显示）
        actions = get_quick_actions_for_list(f.status.value)
        
        # 获取提交人信息
        submitter = await db.get(User, f.user_id)
        submitter_name = submitter.nickname if submitter else "匿名用户"
        submitter_phone = submitter.phone if submitter else f.contact_phone
        
        # 从数据库获取分类名称，如果找不到则使用硬编码映射
        type_display = category_map.get(f.type) or get_feedback_type_display(f.type)
        
        # 使用分类映射将细分分类转换为随手拍的4个大类显示
        main_category = get_main_category(f.type)
        if main_category in ['problem', 'suggestion', 'complaint', 'other']:
            # 如果是随手拍的大类，使用大类名称显示
            main_category_name = category_map.get(main_category)
            if main_category_name:
                type_display = main_category_name
        
        list_data.append({
            "id": f.id,
            "feedback_no": f.feedback_no,
            "type": f.type,
            "type_display": type_display,
            "title": f.title,
            "description": f.description,
            "status": f.status.value,
            "status_display": get_feedback_status_display(f.status.value),
            "priority": f.priority.value,
            "created_at": f.created_at.isoformat() if f.created_at else None,
            "created_at_display": f.created_at.strftime("%Y-%m-%d %H:%M") if f.created_at else "",
            
            # 位置信息（展开后显示）
            "address": f.address,
            "formatted_address": f.formatted_address,
            "building": f.building,
            "unit": f.unit,
            "room": f.room,
            "is_public_area": f.is_public_area or False,
            "public_area_name": f.public_area_name,
            # 位置显示优先使用 room 字段
            "location_display": f.room or f.public_area_name or f.formatted_address or f.address or "未填写位置",
            "location_remark": f.location_remark,
            "household_number": f.household_number,
            
            # 联系信息（展开后显示）
            "contact_phone": f.contact_phone or submitter_phone,
            "contact_name": f.contact_name or submitter_name,
            "submitter_name": submitter_name,
            
            # 处理信息
            "assignee_id": f.assignee_id,
            "assignee_name": assignee_name,
            "solution": f.solution,
            "rating": f.rating,
            "review": f.review,
            
            # 样式和按钮
            "status_style": get_status_style(f.status.value),
            "actions": actions,  # 列表显示的操作按钮
            "detail_actions": get_detail_actions(f.status.value)  # 展开后的详细操作按钮
        })
    
    # 获取统计
    stats = await get_all_feedback_stats(db)
    
    return {
        "list": list_data,
        "stats": stats,
        "tab": tab,
        "total": total
    }


@router.get("/approval/{feedback_id}", response_model=Dict[str, Any])
async def get_approval_detail(
    feedback_id: int,
    db: AsyncSession = Depends(get_db)
):
    """
    获取工单详情（主任/科长用）
    包含工单完整信息和可用的操作按钮
    """
    # 暂时移除权限检查，允许无认证访问
    
    feedback = await feedback_service.get_feedback_by_id(db, feedback_id)
    if not feedback:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="工单不存在"
        )
    
    # 获取处理人员信息
    assignee_name = None
    if feedback.assignee_id:
        assignee = await db.get(User, feedback.assignee_id)
        assignee_name = assignee.nickname if assignee else None
    
    # 获取用户信息
    user = await db.get(User, feedback.user_id)
    user_nickname = user.nickname if user else None
    user_phone = user.phone if user else None
    
    # 获取分类名称
    category_result = await db.execute(select(FeedbackCategory.code, FeedbackCategory.name))
    category_map = {row.code: row.name for row in category_result.all()}
    type_display = category_map.get(feedback.type) or get_feedback_type_display(feedback.type)
    
    # 使用分类映射将细分分类转换为随手拍的4个大类显示
    main_category = get_main_category(feedback.type)
    if main_category in ['problem', 'suggestion', 'complaint', 'other']:
        # 如果是随手拍的大类，使用大类名称显示
        main_category_name = category_map.get(main_category)
        if main_category_name:
            type_display = main_category_name
    
    # 根据状态确定可用操作
    available_actions = []
    if feedback.status == FeedbackStatus.pending_review:
        # 待审批状态：可以通过、驳回、转交
        try:
            manager_list = await get_manager_list(db, 0)
            available_actions = [
                {
                    "id": "approve",
                    "label": "通过",
                    "type": "primary",
                    "icon": "check",
                    "description": "确认维修完成，通过审批"
                },
                {
                    "id": "reject",
                    "label": "驳回",
                    "type": "danger",
                    "icon": "close",
                    "description": "维修不合格，退回重新处理",
                    "need_reason": True,
                    "reason_placeholder": "请输入驳回理由"
                },
                {
                    "id": "transfer",
                    "label": "转交",
                    "type": "default",
                    "icon": "share",
                    "description": "转交给其他主任/科长审批",
                    "need_select": True,
                    "select_options": manager_list
                }
            ]
        except Exception as e:
            logger.error(f"获取主任列表失败: {e}")
    elif feedback.status in [FeedbackStatus.submitted, FeedbackStatus.assigned]:
        # 待派单或已派单：可以指派人员
        try:
            staff_list = await get_staff_list(db)
            available_actions = [
                {
                    "id": "assign",
                    "label": "指派",
                    "type": "primary",
                    "icon": "user-add",
                    "description": "指派给工作人员处理",
                    "need_select": True,
                    "select_options": staff_list
                }
            ]
        except Exception as e:
            logger.error(f"获取工作人员列表失败: {e}")
    elif feedback.status == FeedbackStatus.processing:
        # 维修中：可以催办或转派
        try:
            staff_list = await get_staff_list(db)
            available_actions = [
                {
                    "id": "urge",
                    "label": "催办",
                    "type": "warning",
                    "icon": "bell",
                    "description": "提醒工作人员加快处理"
                },
                {
                    "id": "reassign",
                    "label": "转派",
                    "type": "default",
                    "icon": "switch",
                    "description": "转派给其他工作人员",
                    "need_select": True,
                    "select_options": staff_list
                }
            ]
        except Exception as e:
            logger.error(f"获取工作人员列表失败: {e}")
    
    # 构建返回数据，添加异常处理
    try:
        return {
            "id": feedback.id,
            "feedback_no": feedback.feedback_no,
            "type": feedback.type,
            "type_display": type_display,
            "title": feedback.title,
            "description": feedback.description,
            "status": feedback.status.value,
            "status_display": get_feedback_status_display(feedback.status.value),
            "priority": feedback.priority.value,
            
            # 位置信息
            "location": {
                "address": feedback.address,
                "formatted_address": feedback.formatted_address,
                "building": feedback.building,
                "unit": feedback.unit,
                "room": feedback.room,
                "location_remark": feedback.location_remark,
                "household_number": feedback.household_number
            },
            # 位置显示（优先使用 room 字段）
            "location_display": feedback.room or feedback.public_area_name or feedback.formatted_address or feedback.address or "未填写位置",
            
            # 联系信息
            "contact": {
                "name": feedback.contact_name or user_nickname,
                "phone": feedback.contact_phone or user_phone
            },
            
            # 用户信息
            "user": {
                "id": feedback.user_id,
                "nickname": user_nickname,
                "phone": user_phone
            },
            
            # 处理信息
            "assignee": {
                "id": feedback.assignee_id,
                "name": assignee_name
            } if feedback.assignee_id else None,
            "assigned_at": feedback.assigned_at,
            "solution": feedback.solution,
            "completed_at": feedback.completed_at,
            
            # 评价信息
            "rating": feedback.rating,
            "review": feedback.review,
            
            # 媒体文件（用户上传）
            "media_files": [
                {
                    "id": m.id,
                    "media_type": m.media_type,
                    "file_url": m.file_url,
                    "thumbnail_url": m.thumbnail_url,
                    "duration": m.duration
                }
                for m in (feedback.media_files or []) if m.uploader_type == 'user'
            ],
            
            # 维修人员上传的媒体文件
            "repair_media_files": [
                {
                    "id": m.id,
                    "media_type": m.media_type,
                    "file_url": m.file_url,
                    "thumbnail_url": m.thumbnail_url,
                    "duration": m.duration
                }
                for m in (feedback.media_files or []) if getattr(m, 'uploader_type', 'user') == 'staff'
            ],
            
            # 时间
            "created_at": feedback.created_at,
            "updated_at": feedback.updated_at,
            
            # 可用操作按钮
            "available_actions": available_actions,
            "can_edit": feedback.status in [FeedbackStatus.submitted, FeedbackStatus.assigned]
        }
    except Exception as e:
        logger.error(f"构建工单详情响应失败: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="服务器内部错误"
        )


@router.post("/approval/{feedback_id}/action", response_model=FeedbackResponse)
async def approval_action(
    feedback_id: int,
    request: ApprovalActionRequest,
    db: AsyncSession = Depends(get_db)
):
    """
    审批操作
    - approve: 通过审批，工单变为已完成
    - reject: 驳回，返回给维修人员重新处理
    - transfer: 转交给其他主任/科长审批
    - assign: 指派给工作人员
    - urge: 催办
    - reassign: 转派
    """
    # 暂时移除权限检查，允许无认证访问
    
    feedback = await feedback_service.get_feedback_by_id(db, feedback_id)
    if not feedback:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="工单不存在"
        )
    
    if request.action == "approve":
        # 通过审批
        if feedback.status != FeedbackStatus.pending_review:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="工单状态不正确，无法审批"
            )
        feedback.status = FeedbackStatus.completed
        feedback.reviewed_at = datetime.now(timezone.utc)
        
    elif request.action == "reject":
        # 驳回，返回给维修人员
        if feedback.status != FeedbackStatus.pending_review:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="工单状态不正确，无法驳回"
            )
        if not request.reason:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="请填写驳回理由"
            )
        # 记录驳回时间和驳回人
        feedback.status = FeedbackStatus.rejected
        feedback.solution = f"【主任驳回】{request.reason}\n原方案：{feedback.solution or ''}"
        feedback.updated_at = datetime.now(timezone.utc)
        
        # 确保工单仍然分配给原处理人，使其出现在处理队列中
        # 如果没有处理人，保持不变
        if not feedback.assignee_id:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="工单未分配处理人，无法驳回"
            )
        
        # 暂时移除WebSocket通知，因为current_user变量不存在
        # await connection_manager.send_to_user(
        #     {
        #         "type": "task_rejected",
        #         "data": {
        #             "feedback_id": feedback.id,
        #             "feedback_no": feedback.feedback_no,
        #             "title": feedback.title,
        #             "status": feedback.status.value,
        #             "rejected_at": feedback.updated_at.isoformat(),
        #             "reject_reason": request.reason,
        #             "rejected_by": current_user.nickname
        #         }
        #     },
        #     feedback.assignee_id
        # )
        
    elif request.action == "transfer":
        # 转交给其他主任审批
        if not request.transfer_to:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="请选择转交对象"
            )
        feedback.assignee_id = request.transfer_to
        
    elif request.action == "assign":
        # 指派给工作人员
        staff_id = request.assign_to or request.transfer_to
        if not staff_id:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="请选择指派对象"
            )
        staff = await db.get(User, staff_id)
        if not staff or staff.role not in ["staff_maintenance", "staff_venue", "staff_restaurant"]:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="指派对象必须是工作人员"
            )
        feedback.assignee_id = staff_id
        feedback.status = FeedbackStatus.assigned
        feedback.assigned_at = datetime.now(timezone.utc)
        
        # 发送WebSocket通知给工作人员
        await connection_manager.send_to_user(
            {
                "type": "new_task_assigned",
                "data": {
                    "feedback_id": feedback.id,
                    "feedback_no": feedback.feedback_no,
                    "title": feedback.title,
                    "status": feedback.status.value,
                    "assigned_at": feedback.assigned_at.isoformat()
                }
            },
            staff_id
        )
        
    elif request.action == "urge":
        # 催办 - 记录催办时间，可以发送通知
        feedback.updated_at = datetime.now(timezone.utc)
        # TODO: 发送催办通知给工作人员
        
    elif request.action == "reassign":
        # 转派给其他工作人员
        staff_id = request.reassign_to or request.transfer_to
        if not staff_id:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="请选择转派对象"
            )
        staff = await db.get(User, staff_id)
        if not staff or staff.role not in ["staff_maintenance", "staff_venue", "staff_restaurant"]:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="转派对象必须是工作人员"
            )
        feedback.assignee_id = staff_id
        feedback.status = FeedbackStatus.assigned
        feedback.assigned_at = datetime.now(timezone.utc)
        
        # 发送WebSocket通知给新的工作人员
        await connection_manager.send_to_user(
            {
                "type": "new_task_assigned",
                "data": {
                    "feedback_id": feedback.id,
                    "feedback_no": feedback.feedback_no,
                    "title": feedback.title,
                    "status": feedback.status.value,
                    "assigned_at": feedback.assigned_at.isoformat()
                }
            },
            staff_id
        )
        
    else:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="不支持的操作类型"
        )
    
    await db.commit()
    await db.refresh(feedback)
    
    return feedback


@router.get("/dashboard", response_model=Dict[str, Any])
async def get_manager_dashboard(
    period: str = Query("week", description="统计周期: day-今日, week-本周, month-本月"),
    db: AsyncSession = Depends(get_db)
):
    """
    获取主任/科长看板数据
    """
    # 暂时移除权限检查，允许无认证访问
    
    # 计算时间范围
    now = datetime.now(timezone.utc)
    today_start = datetime.combine(now.date(), datetime.min.time()).replace(tzinfo=timezone.utc)
    today_end = datetime.combine(now.date(), datetime.max.time()).replace(tzinfo=timezone.utc)
    
    # 统计待审批数量
    pending_count = await db.scalar(
        select(func.count(Feedback.id))
        .where(Feedback.status == FeedbackStatus.pending_review)
    )
    
    # 统计今日通过数量
    approved_today = await db.scalar(
        select(func.count(Feedback.id))
        .where(
            Feedback.status == FeedbackStatus.completed,
            Feedback.reviewed_at >= today_start,
            Feedback.reviewed_at <= today_end
        )
    )
    
    # 统计今日驳回数量
    rejected_today = await db.scalar(
        select(func.count(Feedback.id))
        .where(
            Feedback.status == FeedbackStatus.rejected,
            Feedback.updated_at >= today_start,
            Feedback.updated_at <= today_end
        )
    )
    
    # 统计累计处理数量（已完成）
    total_processed = await db.scalar(
        select(func.count(Feedback.id))
        .where(Feedback.status == FeedbackStatus.completed)
    )
    
    # 统计7天趋势数据
    trend_start = now - timedelta(days=7)
    approved_trend = await db.scalar(
        select(func.count(Feedback.id))
        .where(
            Feedback.status == FeedbackStatus.completed,
            Feedback.reviewed_at >= trend_start
        )
    )
    
    rejected_trend = await db.scalar(
        select(func.count(Feedback.id))
        .where(
            Feedback.status == FeedbackStatus.rejected,
            Feedback.updated_at >= trend_start
        )
    )
    
    # 按类型统计
    type_stats = await db.execute(
        select(Feedback.type, func.count(Feedback.id))
        .where(Feedback.created_at >= trend_start)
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
    
    # 构建分类统计数据
    category_stats = [
        {"type": t, "type_display": type_map.get(t, t), "count": count}
        for t, count in type_stats.all()
    ]
    
    # 获取最近动态（最近10条已完成或驳回的工单）
    recent_activities = []
    recent_tasks = await db.execute(
        select(Feedback)
        .where(
            Feedback.status.in_([FeedbackStatus.completed, FeedbackStatus.rejected]),
            Feedback.updated_at >= trend_start
        )
        .order_by(desc(Feedback.updated_at))
        .limit(10)
    )
    
    for task in recent_tasks.scalars().all():
        submitter = await db.get(User, task.user_id)
        assignee = await db.get(User, task.assignee_id)
        
        recent_activities.append({
            "id": task.id,
            "feedback_no": task.feedback_no,
            "title": task.title,
            "status": task.status.value,
            "status_display": get_feedback_status_display(task.status.value),
            "updated_at": task.updated_at.isoformat() if task.updated_at else None,
            "submitter_name": submitter.nickname if submitter else "匿名",
            "assignee_name": assignee.nickname if assignee else "未分配"
        })
    
    # 统计本月工单数量
    month_start = now.replace(day=1, hour=0, minute=0, second=0, microsecond=0)
    total_orders = await db.scalar(
        select(func.count(Feedback.id))
        .where(Feedback.created_at >= month_start)
    )
    
    # 计算完成率
    completion_rate = 0
    if total_orders > 0:
        completed_this_month = await db.scalar(
            select(func.count(Feedback.id))
            .where(
                Feedback.status == FeedbackStatus.completed,
                Feedback.completed_at >= month_start
            )
        )
        completion_rate = round((completed_this_month or 0) / total_orders * 100, 1)
    
    # 构建状态分布
    status_distribution = await get_status_distribution(db, month_start, now)
    
    # 构建返回数据，同时支持微信小程序和后台管理系统
    return {
        # 微信小程序需要的数据
        "stats": {
            "pendingCount": pending_count or 0,
            "approvedToday": approved_today or 0,
            "rejectedToday": rejected_today or 0,
            "totalProcessed": total_processed or 0
        },
        "trend": {
            "approved": approved_trend or 0,
            "rejected": rejected_trend or 0
        },
        "category_stats": category_stats,
        "recent_activities": recent_activities,
        
        # 后台管理系统需要的数据
        "summary": {
            "pending_count": pending_count or 0,
            "approved_today": approved_today or 0,
            "avg_process_time_hours": 0  # 暂时设为0，后续可以计算
        },
        "by_status": status_distribution,
        "total_orders": total_orders or 0,
        "completion_rate": completion_rate
    }


@router.get("/manage", response_model=Dict[str, Any])
async def get_manager_page(
    db: AsyncSession = Depends(get_db)
):
    """
    获取管理页面数据
    - 工作人员列表
    - 可以分配工作的人员
    """
    # 暂时移除权限检查，允许无认证访问
    
    # 获取所有工作人员
    staff_result = await db.execute(
        select(User)
        .where(User.role.in_(["staff_maintenance", "staff_venue", "staff_restaurant"]))
        .order_by(User.nickname)
    )
    staff_list = staff_result.scalars().all()
    
    # 获取工作人员工作量统计
    staff_stats = []
    for staff in staff_list:
        processing = await db.scalar(
            select(func.count(Feedback.id))
            .where(
                Feedback.assignee_id == staff.id,
                Feedback.status.in_([FeedbackStatus.assigned, FeedbackStatus.processing])
            )
        )
        completed_this_month = await db.scalar(
            select(func.count(Feedback.id))
            .where(
                Feedback.assignee_id == staff.id,
                Feedback.status == FeedbackStatus.completed,
                Feedback.completed_at >= datetime.now(timezone.utc) - timedelta(days=30)
            )
        )
        staff_stats.append({
            "id": staff.id,
            "nickname": staff.nickname,
            "phone": staff.phone,
            "avatar_url": staff.avatar_url,
            "processing": processing or 0,
            "completed_this_month": completed_this_month or 0,
            "role": staff.role
        })
    
    return {
        "staff_list": staff_stats,
        "quick_actions": [
            {"id": "assign_task", "name": "派单", "icon": "send"},
            {"id": "view_stats", "name": "统计", "icon": "chart"},
            {"id": "settings", "name": "设置", "icon": "setting"}
        ]
    }


@router.post("/assign/{feedback_id}")
async def assign_to_staff(
    feedback_id: int,
    staff_id: int = Query(..., description="工作人员ID"),
    db: AsyncSession = Depends(get_db)
):
    """
    主任/科长手动派单给工作人员
    """
    try:
        # 暂时移除权限检查，允许无认证访问
        
        feedback = await feedback_service.get_feedback_by_id(db, feedback_id)
        if not feedback:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="工单不存在"
            )
        
        # 检查工作人员是否存在
        staff = await db.get(User, staff_id)
        if not staff:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="指定的工作人员不存在"
            )
        
        if staff.role not in [UserRole.staff_maintenance, UserRole.staff_venue, UserRole.staff_restaurant]:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="指定的用户不是工作人员"
            )
        
        feedback.assignee_id = staff_id
        feedback.status = FeedbackStatus.assigned
        feedback.assigned_at = datetime.now(timezone.utc)
        
        await db.commit()
        await db.refresh(feedback)
        
        return {
            "code": 200,
            "message": "派单成功",
            "data": {
                "id": feedback.id,
                "feedback_no": feedback.feedback_no,
                "assignee_id": feedback.assignee_id,
                "status": feedback.status.value
            }
        }
    except Exception as e:
        print(f"派单错误: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


# ========== 辅助函数 ==========

async def get_approval_stats(db: AsyncSession) -> Dict[str, int]:
    """获取审批统计"""
    pending = await db.scalar(
        select(func.count(Feedback.id))
        .where(Feedback.status == FeedbackStatus.pending_review)
    )
    
    completed_today = await db.scalar(
        select(func.count(Feedback.id))
        .where(
            Feedback.status == FeedbackStatus.completed,
            Feedback.reviewed_at >= datetime.combine(datetime.now(timezone.utc).date(), datetime.min.time()).replace(tzinfo=timezone.utc)
        )
    )
    
    return {
        "pending": pending or 0,
        "completed_today": completed_today or 0
    }


async def get_all_feedback_stats(db: AsyncSession) -> Dict[str, int]:
    """获取所有工单统计（主任/科长用）"""
    # 待审批
    pending = await db.scalar(
        select(func.count(Feedback.id))
        .where(Feedback.status == FeedbackStatus.pending_review)
    )
    
    # 进行中（已提交、已派单、维修中）
    processing = await db.scalar(
        select(func.count(Feedback.id))
        .where(
            Feedback.status.in_([
                FeedbackStatus.submitted,
                FeedbackStatus.assigned,
                FeedbackStatus.processing
            ])
        )
    )
    
    # 已完成
    completed = await db.scalar(
        select(func.count(Feedback.id))
        .where(Feedback.status == FeedbackStatus.completed)
    )
    
    # 全部
    total = await db.scalar(select(func.count(Feedback.id)))
    
    return {
        "all": total or 0,
        "pending": pending or 0,
        "processing": processing or 0,
        "completed": completed or 0
    }


async def get_status_distribution(db: AsyncSession, start_time: datetime, end_time: datetime) -> List[Dict[str, Any]]:
    """获取状态分布"""
    result = await db.execute(
        select(Feedback.status, func.count(Feedback.id))
        .group_by(Feedback.status)
    )
    
    status_map = {
        "submitted": "待派单",
        "assigned": "已派单",
        "processing": "维修中",
        "pending_review": "待审批",
        "completed": "已完成",
        "rejected": "已驳回",
        "rework": "返修中"
    }
    
    return [
        {"status": s.value, "status_display": status_map.get(s.value, s.value), "count": count}
        for s, count in result.all()
    ]


async def get_staff_performance(db: AsyncSession, start_time: datetime, end_time: datetime) -> List[Dict[str, Any]]:
    """获取工作人员绩效"""
    try:
        result = await db.execute(
            select(
                Feedback.assignee_id,
                User.nickname,
                func.count(Feedback.id).label("completed_count"),
                func.avg(Feedback.rating).label("avg_rating")
            )
            .join(User, Feedback.assignee_id == User.id)
            .where(
                Feedback.status == FeedbackStatus.completed,
                Feedback.completed_at >= start_time,
                Feedback.completed_at <= end_time,
                Feedback.assignee_id.isnot(None)
            )
            .group_by(Feedback.assignee_id, User.nickname)
            .order_by(desc("completed_count"))
        )
        
        return [
            {
                "staff_id": row.assignee_id,
                "nickname": row.nickname,
                "completed_count": row.completed_count,
                "avg_rating": round(row.avg_rating, 1) if row.avg_rating else 0
            }
            for row in result.all()
        ]
    except Exception as e:
        logger.error(f"Error getting staff performance: {e}")
        return []


async def get_staff_list(db: AsyncSession) -> List[Dict[str, Any]]:
    """获取工作人员列表（用于指派）"""
    result = await db.execute(
        select(User.id, User.nickname, User.employee_number, User.department, User.phone, User.role)
        .where(User.role.in_(["staff_maintenance", "staff_venue", "staff_restaurant"]))
        .order_by(User.nickname)
    )
    
    return [
        {
            "id": row.id,
            "name": row.nickname,
            "employee_number": row.employee_number or "",
            "department": row.department or "",
            "phone": row.phone or "",
            "role": row.role
        }
        for row in result.all()
    ]


async def get_manager_list(db: AsyncSession, exclude_id: int) -> List[Dict[str, Any]]:
    """获取其他主任/科长列表（用于转交）"""
    query = select(User.id, User.nickname).where(User.role.in_([UserRole.manager, UserRole.admin, UserRole.director]))
    # 只有当 exclude_id 不为 0 时才排除
    if exclude_id != 0:
        query = query.where(User.id != exclude_id)
    result = await db.execute(query.order_by(User.nickname))
    
    return [
        {"value": row.id, "label": row.nickname}
        for row in result.all()
    ]


def get_feedback_type_display(type_value: str) -> str:
    """获取问题类型中文显示"""
    type_map = {
        "repair": "水电维修",
        "sanitation": "公共卫生",
        "safety": "安全隐患",
        "road_safety": "道路安全",
        "greening": "绿化养护",
        "equipment": "设备故障",
        "noise": "噪音扰民",
        "other": "其他",
        "other_main": "其他",
        "problem": "问题类",
        "suggestion": "建议类",
        "complaint": "投诉类",
        "building_damage": "建筑损坏"
    }
    return type_map.get(type_value, type_value)


def get_feedback_status_display(status_value: str) -> str:
    """获取状态中文显示"""
    status_map = {
        "submitted": "待派单",
        "assigned": "已派单",
        "processing": "维修中",
        "pending_review": "待审批",
        "completed": "已完成",
        "rejected": "已驳回",
        "rework": "返修中"
    }
    return status_map.get(status_value, status_value)


def get_status_style(status_value: str) -> Dict[str, Any]:
    """获取状态样式配置（使用驼峰命名，避免WXML解析问题）"""
    styles = {
        "submitted": {
            "color": "#F59E0B",
            "bgColor": "#FEF3C7",
            "textColor": "#92400E",
            "icon": "clock",
            "tagStyle": "warning"
        },
        "assigned": {
            "color": "#3B82F6",
            "bgColor": "#DBEAFE",
            "textColor": "#1E40AF",
            "icon": "user",
            "tagStyle": "info"
        },
        "processing": {
            "color": "#8B5CF6",
            "bgColor": "#EDE9FE",
            "textColor": "#5B21B6",
            "icon": "tool",
            "tagStyle": "primary"
        },
        "pending_review": {
            "color": "#EC4899",
            "bgColor": "#FCE7F3",
            "textColor": "#9D174D",
            "icon": "eye",
            "tagStyle": "danger"
        },
        "completed": {
            "color": "#10B981",
            "bgColor": "#D1FAE5",
            "textColor": "#065F46",
            "icon": "check",
            "tagStyle": "success"
        },
        "rejected": {
            "color": "#EF4444",
            "bgColor": "#FEE2E2",
            "textColor": "#991B1B",
            "icon": "close",
            "tagStyle": "danger"
        },
        "rework": {
            "color": "#F97316",
            "bgColor": "#FFEDD5",
            "textColor": "#9A3412",
            "icon": "refresh",
            "tagStyle": "warning"
        }
    }
    return styles.get(status_value, styles["submitted"])


def get_quick_actions_for_list(status_value: str) -> List[Dict[str, Any]]:
    """获取列表项的快速操作按钮"""
    actions = {
        "submitted": [
            {"id": "assign", "label": "指派", "type": "primary", "icon": "user-add"}
        ],
        "assigned": [
            {"id": "reassign", "label": "改派", "type": "default", "icon": "switch"},
            {"id": "urge", "label": "催办", "type": "warning", "icon": "bell"}
        ],
        "processing": [
            {"id": "reassign", "label": "改派", "type": "default", "icon": "switch"},
            {"id": "urge", "label": "催办", "type": "warning", "icon": "bell"}
        ],
        "pending_review": [
            {"id": "approve", "label": "通过", "type": "primary", "icon": "check"},
            {"id": "reject", "label": "驳回", "type": "danger", "icon": "close"}
        ],
        "completed": [
            {"id": "view", "label": "查看", "type": "default", "icon": "eye"}
        ],
        "rejected": [
            {"id": "reassign", "label": "改派", "type": "default", "icon": "switch"}
        ],
        "rework": [
            {"id": "urge", "label": "催办", "type": "warning", "icon": "bell"}
        ]
    }
    return actions.get(status_value, [])


def get_detail_actions(status_value: str) -> List[Dict[str, Any]]:
    """获取展开后的详细操作按钮（与详情页保持一致）"""
    actions = {
        "submitted": [
            {
                "id": "assign",
                "label": "指派",
                "type": "primary",
                "icon": "user-add",
                "description": "指派给工作人员处理",
                "need_select": True
            }
        ],
        "assigned": [
            {
                "id": "reassign",
                "label": "改派",
                "type": "default",
                "icon": "switch",
                "description": "改派给其他工作人员",
                "need_select": True
            },
            {
                "id": "urge",
                "label": "催办",
                "type": "warning",
                "icon": "bell",
                "description": "提醒工作人员加快处理"
            }
        ],
        "processing": [
            {
                "id": "reassign",
                "label": "改派",
                "type": "default",
                "icon": "switch",
                "description": "改派给其他工作人员",
                "need_select": True
            },
            {
                "id": "urge",
                "label": "催办",
                "type": "warning",
                "icon": "bell",
                "description": "提醒工作人员加快处理"
            }
        ],
        "pending_review": [
            {
                "id": "approve",
                "label": "通过",
                "type": "primary",
                "icon": "check",
                "description": "确认维修完成，通过审批"
            },
            {
                "id": "reject",
                "label": "驳回",
                "type": "danger",
                "icon": "close",
                "description": "维修不合格，退回重新处理",
                "need_reason": True,
                "reason_placeholder": "请输入驳回理由"
            },
            {
                "id": "transfer",
                "label": "转交",
                "type": "default",
                "icon": "share",
                "description": "转交给其他主任/科长审批",
                "need_select": True
            }
        ],
        "completed": [
            {
                "id": "view",
                "label": "查看详情",
                "type": "default",
                "icon": "eye",
                "description": "查看完整工单信息"
            }
        ],
        "rejected": [
            {
                "id": "reassign",
                "label": "改派",
                "type": "default",
                "icon": "switch",
                "description": "改派给其他工作人员",
                "need_select": True
            }
        ],
        "rework": [
            {
                "id": "urge",
                "label": "催办",
                "type": "warning",
                "icon": "bell",
                "description": "提醒工作人员加快处理"
            },
            {
                "id": "reassign",
                "label": "改派",
                "type": "default",
                "icon": "switch",
                "description": "改派给其他工作人员",
                "need_select": True
            }
        ]
    }
    return actions.get(status_value, [])

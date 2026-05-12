from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.ext.asyncio import AsyncSession
from typing import Dict, Any, List, Optional
from pydantic import BaseModel, Field
from app.db.database import get_db
from app.api.deps import get_current_user_optional, get_current_active_user
from app.models.user import User
from app.services.announcement_service import announcement_service
from app.services.feedback_service import feedback_service
from app.services.notification_service import notification_service
from app.schemas.announcement import AnnouncementListResponse
from app.schemas.feedback import FeedbackListResponse
from app.schemas.notification import NotificationUnreadCount

router = APIRouter()


@router.get("/home", response_model=Dict[str, Any])
async def get_home_data(
    db: AsyncSession = Depends(get_db),
    current_user: Optional[User] = Depends(get_current_user_optional)
):
    """
    获取首页数据（新布局）
    - 用户信息（含角色切换）
    - 核心服务入口（故障报修、预约、问题反馈、餐厅）
    - 最新公告
    """
    # 设置默认用户数据
    if current_user:
        user_id = current_user.id
        # 优先使用真实昵称，其次使用用户名，最后使用手机号，最后使用默认值
        display_name = current_user.nickname or current_user.username or current_user.phone or "住户"
        user_data = {
            "id": current_user.id,
            "nickname": display_name,
            "role": current_user.role,
            "binding_completed": current_user.binding_completed,
            "avatar_url": current_user.avatar_url or ""
        }
    else:
        user_id = 1
        user_data = {
            "id": user_id,
            "nickname": "住户",
            "role": "resident",
            "binding_completed": True,
            "avatar_url": ""
        }
    
    # 获取最新公告
    announcements = await announcement_service.get_published_announcements(
        db=db, skip=0, limit=3
    )
    
    # 获取未读通知数量
    unread_count_result = await notification_service.get_unread_count(
        db=db, user_id=user_id
    )
    unread_count = unread_count_result.get("total", 0)
    
    # 根据用户角色返回可切换的角色列表
    available_roles = get_available_roles(user_data["role"])
    
    return {
        "user": {
            "id": user_data["id"],
            "nickname": user_data["nickname"],
            "role": user_data["role"],
            "role_display": get_role_display(user_data["role"]),
            "binding_completed": user_data["binding_completed"],
            "avatar_url": user_data["avatar_url"]
        },
        "app_info": {
            "name": "智慧社区服务",
            "version": "1.0.0"
        },
        # 角色切换配置
        "role_switch": {
            "enabled": len(available_roles) > 1,
            "current_role": user_data["role"],
            "available_roles": available_roles
        },
        # 核心服务入口（2x2网格布局）
        "core_services": [
            {
                "id": "fault_report",
                "name": "故障报修",
                "icon": "repair",
                "color": "#3B82F6",
                "path": "/pages/report/index",
                "badge": unread_count if unread_count > 0 else None
            },
            {
                "id": "reservation",
                "name": "预约",
                "icon": "calendar",
                "color": "#10B981",
                "path": "/pages/reservation/index",
                "badge": None
            },
            {
                "id": "feedback",
                "name": "问题反馈",
                "icon": "feedback",
                "color": "#F59E0B",
                "path": "/pages/feedback/index",
                "badge": None
            },
            {
                "id": "restaurant",
                "name": "餐厅",
                "icon": "restaurant",
                "color": "#EF4444",
                "path": "/pages/restaurant/index",
                "badge": None
            }
        ],
        # 最新公告（横向滚动或列表）
        "announcements": [AnnouncementListResponse.model_validate(a) for a in announcements],
        # TabBar配置（供前端参考）
        "tabbar": {
            "active": "home",
            "items": [
                {"id": "home", "name": "首页", "icon": "home", "path": "/pages/home/index"},
                {"id": "service", "name": "服务", "icon": "service", "path": "/pages/service/index"},
                {"id": "profile", "name": "我的", "icon": "user", "path": "/pages/profile/index"}
            ]
        }
    }


def get_role_display(role: str) -> str:
    """获取角色中文显示"""
    role_map = {
        "resident": "住户",
        "staff": "工作人员",
        "staff_maintenance": "维修工作人员",
        "staff_venue": "场馆工作人员",
        "staff_restaurant": "餐厅工作人员",
        "manager": "主任/科长",
        "admin": "系统管理员",
        "director": "主任"
    }
    return role_map.get(role, role)


def get_available_roles(current_role: str) -> list:
    """
    获取可切换的角色列表
    返回每个角色的显示名称和跳转路径
    """
    all_roles = [
        {
            "value": "resident",
            "label": "居民",
            "description": "切换到居民视角，使用报修、预约等服务",
            "path": "/pages/home/index",  # 居民首页
            "tabbar": [
                {"id": "home", "name": "首页", "path": "/pages/home/index"},
                {"id": "service", "name": "服务", "path": "/pages/service/index"},
                {"id": "profile", "name": "我的", "path": "/pages/profile/index"}
            ]
        },
        {
            "value": "staff_maintenance",
            "label": "维修工作人员",
            "description": "切换到物业维修视角，处理工单、查看统计",
            "path": "/pages/worker/task/index",  # 维修工作人员首页
            "tabbar": [
                {"id": "task", "name": "任务", "path": "/pages/worker/task/index"},
                {"id": "stats", "name": "统计", "path": "/pages/worker/stats/index"},
                {"id": "profile", "name": "我的", "path": "/pages/worker/profile/index"}
            ]
        },
        {
            "value": "staff_venue",
            "label": "场馆工作人员",
            "description": "切换到场馆管理视角，管理场馆和预约",
            "path": "/pages/venue-staff/reservation/index",  # 场馆工作人员首页
            "tabbar": [
                {"id": "reservation", "name": "预约管理", "path": "/pages/venue-staff/reservation/index"},
                {"id": "venue", "name": "场馆管理", "path": "/pages/venue-staff/venue/index"},
                {"id": "profile", "name": "我的", "path": "/pages/venue-staff/profile/index"}
            ]
        },
        {
            "value": "staff_restaurant",
            "label": "餐厅工作人员",
            "description": "切换到餐厅管理视角，管理订单和菜单",
            "path": "/pages/worker/restaurant/index",  # 餐厅工作人员首页
            "tabbar": [
                {"id": "restaurant", "name": "餐厅", "path": "/pages/worker/restaurant/index"},
                {"id": "orders", "name": "订单", "path": "/pages/worker/orders/index"},
                {"id": "profile", "name": "我的", "path": "/pages/worker/profile/index"}
            ]
        },
        {
            "value": "manager",
            "label": "主任/科长",
            "description": "切换到主任/科长视角，进行审批管理",
            "path": "/pages/manager/approval/index",  # 主任/科长首页（审批页面）
            "tabbar": [
                {"id": "approval", "name": "审批", "path": "/pages/manager/approval/index"},
                {"id": "dashboard", "name": "看板", "path": "/pages/manager/dashboard/index"},
                {"id": "manage", "name": "管理", "path": "/pages/manager/manage/index"}
            ]
        }
    ]
    
    # 根据当前角色返回可切换的角色
    # 管理员可以切换到所有角色
    if current_role == "admin":
        return all_roles
    # 主任可以切换到所有角色
    elif current_role == "director":
        return all_roles
    # 经理可以切换到居民、所有工作人员角色和经理
    elif current_role == "manager":
        return [r for r in all_roles if r["value"] in ["resident", "staff_maintenance", "staff_venue", "staff_restaurant", "manager"]]
    # 维修工作人员可以切换到居民和维修工作人员
    elif current_role == "staff_maintenance":
        return [r for r in all_roles if r["value"] in ["resident", "staff_maintenance"]]
    # 场馆工作人员可以切换到居民和场馆工作人员
    elif current_role == "staff_venue":
        return [r for r in all_roles if r["value"] in ["resident", "staff_venue"]]
    # 餐厅工作人员可以切换到居民和餐厅工作人员
    elif current_role == "staff_restaurant":
        return [r for r in all_roles if r["value"] in ["resident", "staff_restaurant"]]
    # 旧版staff角色兼容
    elif current_role == "staff":
        return [r for r in all_roles if r["value"] in ["resident", "staff_maintenance"]]
    # 居民只能切换到居民
    else:
        return [r for r in all_roles if r["value"] == "resident"]


class RoleSwitchRequest(BaseModel):
    """角色切换请求"""
    target_role: str = Field(..., description="目标角色 (resident/staff/manager)")
    confirm: bool = Field(False, description="是否确认切换")


@router.post("/switch-role", response_model=Dict[str, Any])
async def switch_role(
    request: RoleSwitchRequest,
    current_user: User = Depends(get_current_active_user)
):
    """
    切换角色接口
    
    参数:
    - target_role: 目标角色 (resident/staff/manager)
    - confirm: 是否确认切换 (默认为False，只返回确认信息)
    
    流程:
    1. 前端调用时 confirm=false，后端返回确认信息
    2. 用户确认后，前端再次调用 confirm=true，完成切换
    """
    from app.models.user import UserRole
    
    target_role = request.target_role
    confirm = request.confirm
    
    # 检查目标角色是否合法
    available_roles = get_available_roles(current_user.role)
    target_role_info = None
    for role in available_roles:
        if role["value"] == target_role:
            target_role_info = role
            break
    
    if not target_role_info:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="无权切换到该角色"
        )
    
    # 如果目标角色与当前角色相同，直接返回
    if target_role == current_user.role:
        return {
            "success": True,
            "message": "当前已是该角色",
            "role": target_role,
            "role_display": target_role_info["label"],
            "path": target_role_info["path"],
            "tabbar": target_role_info["tabbar"],
            "need_confirm": False
        }
    
    # 如果未确认，返回确认信息
    if not confirm:
        return {
            "success": False,
            "need_confirm": True,
            "message": f"确定要切换到{target_role_info['label']}视角吗？",
            "description": target_role_info["description"],
            "current_role": {
                "value": current_user.role,
                "label": get_role_display(current_user.role)
            },
            "target_role": {
                "value": target_role,
                "label": target_role_info["label"]
            },
            "path": target_role_info["path"],
            "tabbar": target_role_info["tabbar"]
        }
    
    # 已确认，执行切换
    # 生成新的 token，包含切换后的角色信息
    from app.core.security import create_access_token
    
    # 生成新的 access token
    access_token = create_access_token(
        data={
            "sub": current_user.id,
            "role": target_role
        }
    )
    
    return {
        "success": True,
        "message": f"已切换到{target_role_info['label']}视角",
        "role": target_role,
        "role_display": target_role_info["label"],
        "path": target_role_info["path"],
        "tabbar": target_role_info["tabbar"],
        "need_confirm": False,
        "access_token": access_token
    }


@router.get("/services", response_model=Dict[str, Any])
async def get_services(
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db)
):
    """
    获取服务页面数据
    - 全部服务分类
    - 常用服务
    - 我的服务记录
    """
    # 使用真实的当前用户，优先使用真实昵称，其次使用用户名，最后使用手机号
    display_name = current_user.nickname or current_user.username or current_user.phone or "住户"
    current_user_dict = {
        "id": current_user.id,
        "nickname": display_name,
        "role": current_user.role,
        "binding_completed": current_user.binding_completed,
        "avatar_url": current_user.avatar_url
    }
    
    # 获取当前用户的工单
    my_feedbacks = await feedback_service.get_user_feedbacks(
        db=db, user_id=current_user.id, skip=0, limit=5
    )
    
    # 统计各状态工单数量（仅限当前用户）
    from sqlalchemy import select, func
    from app.models.feedback import Feedback, FeedbackStatus
    
    status_counts = await db.execute(
        select(Feedback.status, func.count(Feedback.id))
        .where(Feedback.user_id == current_user.id)
        .group_by(Feedback.status)
    )
    status_count_dict = {status.value: count for status, count in status_counts.all()}
    
    return {
        "user": {
            "id": current_user.id,
            "nickname": current_user.nickname,
            "role": current_user.role,
            "role_display": get_role_display(current_user.role)
        },
        # 常用服务
        "frequently_used": [
            {"id": "my_feedbacks", "name": "随手拍", "icon": "repair", "count": status_count_dict.get("submitted", 0) + status_count_dict.get("processing", 0)},
            {"id": "my_reservations", "name": "我的预约", "icon": "calendar", "count": 0},
            {"id": "my_problem_feedbacks", "name": "物业维修", "icon": "feedback", "count": 0},
            {"id": "my_orders", "name": "我的订单", "icon": "order", "count": 0},
        ],
        # 全部服务分类
        "service_categories": [
            {
                "id": "repair",
                "name": "报修服务",
                "icon": "repair",
                "services": [
                    {"id": "fault_report", "name": "故障报修", "path": "/pages/report/index"},
                    {"id": "repair_query", "name": "报修查询", "path": "/pages/query/index"},
                ]
            },
            {
                "id": "reservation",
                "name": "预约服务",
                "icon": "calendar",
                "services": [
                    {"id": "facility_reserve", "name": "设施预约", "path": "/pages/reservation/facility"},
                    {"id": "visit_reserve", "name": "访客预约", "path": "/pages/reservation/visit"},
                ]
            },
            {
                "id": "life",
                "name": "生活服务",
                "icon": "life",
                "services": [
                    {"id": "restaurant", "name": "社区餐厅", "path": "/pages/restaurant/index"},
                    {"id": "shopping", "name": "便民超市", "path": "/pages/shopping/index"},
                    {"id": "express", "name": "快递服务", "path": "/pages/express/index"},
                ]
            },
            {
                "id": "feedback",
                "name": "反馈建议",
                "icon": "feedback",
                "services": [
                    {"id": "problem_feedback", "name": "问题反馈", "path": "/pages/feedback/index"},
                    {"id": "satisfaction_survey", "name": "满意度调查", "path": "/pages/survey/index"},
                ]
            }
        ],
        # 最近的服务记录
        "recent_feedbacks": [FeedbackListResponse.model_validate(f) for f in my_feedbacks],
        "feedback_stats": {
            "total": sum(status_count_dict.values()),
            "pending": status_count_dict.get("submitted", 0) + status_count_dict.get("assigned", 0) + status_count_dict.get("processing", 0),
            "completed": status_count_dict.get("completed", 0),
            "by_status": status_count_dict
        },
        # TabBar配置
        "tabbar": {
            "active": "service",
            "items": [
                {"id": "home", "name": "首页", "icon": "home", "path": "/pages/home/index"},
                {"id": "service", "name": "服务", "icon": "service", "path": "/pages/service/index"},
                {"id": "profile", "name": "我的", "icon": "user", "path": "/pages/profile/index"}
            ]
        }
    }


@router.get("/feedback-types", response_model=List[Dict[str, str]])
async def get_feedback_types(
    db: AsyncSession = Depends(get_db)
):
    """获取事件分类列表（上报页面用）"""
    from app.models.feedback import FeedbackCategory
    from sqlalchemy import select
    
    # 从数据库中获取分类
    result = await db.execute(select(FeedbackCategory))
    categories = result.scalars().all()
    
    # 如果数据库中没有分类，返回默认分类
    if not categories:
        return [
            {"value": "repair", "label": "水电维修", "icon": "water"},
            {"value": "sanitation", "label": "公共卫生", "icon": "clean"},
            {"value": "safety", "label": "安全隐患", "icon": "warning"},
            {"value": "road_safety", "label": "道路安全", "icon": "road"},
            {"value": "greening", "label": "绿化养护", "icon": "tree"},
            {"value": "equipment", "label": "设备故障", "icon": "tool"},
            {"value": "noise", "label": "噪音扰民", "icon": "sound"},
            {"value": "other", "label": "其他", "icon": "more"}
        ]
    
    # 从数据库返回分类
    return [
        {
            "value": category.code,
            "label": category.name,
            "icon": "more"  # 可以根据需要从数据库中获取图标，这里暂时使用默认图标
        }
        for category in categories
    ]


@router.get("/occupied-slots")
async def get_occupied_time_slots(
    service_type: str = Query(..., description="服务类型"),
    date: str = Query(..., description="日期，格式: YYYY-MM-DD"),
    db: AsyncSession = Depends(get_db)
):
    """获取指定日期和服务类型的已占用时间段"""
    from datetime import datetime
    from app.services.reservation_service import ReservationService
    
    # 验证服务类型
    valid_service_types = ["pingpong", "badminton", "barber"]
    if service_type not in valid_service_types:
        raise HTTPException(status_code=400, detail="Invalid service type")
    
    # 解析日期
    try:
        reservation_date = datetime.strptime(date, '%Y-%m-%d').date()
    except ValueError:
        raise HTTPException(status_code=400, detail="Invalid date format")
    
    # 获取已占用时间段
    occupied_slots = await ReservationService.get_occupied_time_slots(
        db=db, 
        service_type=service_type, 
        reservation_date=reservation_date
    )
    
    return {"occupied_slots": occupied_slots}

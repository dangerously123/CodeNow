from typing import List, Optional, Dict, Any
from fastapi import APIRouter, Depends, HTTPException, Query, Body
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, and_, update, delete, text
from datetime import time, date

from app.api.deps import get_db, get_current_user, get_current_staff
from app.models.user import User
from app.models.venue import Venue, VenueFacility
from app.models.venue_staff import VenueStaff as VenueStaffRelation
from app.schemas.venue import VenueCreate, VenueUpdate, VenueResponse, VenueStats, VenueFacility as VenueFacilitySchema

router = APIRouter()


def get_default_venue_name(venue_type: str) -> str:
    """获取默认场馆名称"""
    venue_names = {
        "pingpong": "乒乓球场",
        "badminton": "羽毛球场",
        "barber": "理发店"
    }
    return venue_names.get(venue_type, "未知场馆")


@router.get("/info", response_model=VenueResponse)
async def get_venue_info(
    venue_type: str = Query(..., description="场馆类型"),
    db: AsyncSession = Depends(get_db)
):
    """获取场馆信息"""
    # 查询场馆
    query = select(Venue).where(
        and_(
            Venue.venue_type == venue_type,
            Venue.is_active == True
        )
    )
    result = await db.execute(query)
    venue = result.scalar_one_or_none()
    
    if not venue:
        # 如果场馆不存在，创建一个默认场馆
        venue = Venue(
            name=get_default_venue_name(venue_type),
            venue_type=venue_type,
            address="",
            phone="",
            description="",
            capacity=0,
            open_time_mon=time(9, 0),
            close_time_mon=time(21, 0),
            open_time_tue=time(9, 0),
            close_time_tue=time(21, 0),
            open_time_wed=time(9, 0),
            close_time_wed=time(21, 0),
            open_time_thu=time(9, 0),
            close_time_thu=time(21, 0),
            open_time_fri=time(9, 0),
            close_time_fri=time(21, 0),
            open_time_sat=time(9, 0),
            close_time_sat=time(21, 0),
            open_time_sun=time(9, 0),
            close_time_sun=time(21, 0),
            is_active=True
        )
        db.add(venue)
        await db.commit()
        await db.refresh(venue)
    
    return venue


@router.put("/info", response_model=VenueResponse)
async def update_venue_info(
    venue_update: VenueUpdate,
    db: AsyncSession = Depends(get_db)
):
    """更新场馆信息"""
    # 查询场馆
    query = select(Venue).where(
        and_(
            Venue.venue_type == venue_update.venue_type,
            Venue.is_active == True
        )
    )
    result = await db.execute(query)
    venue = result.scalar_one_or_none()
    
    if not venue:
        raise HTTPException(status_code=404, detail="场馆不存在")
    
    # 更新场馆信息
    update_data = venue_update.dict(exclude_unset=True)
    for field, value in update_data.items():
        setattr(venue, field, value)
    
    await db.commit()
    await db.refresh(venue)
    
    return venue


@router.get("/list")
async def get_venue_list(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """获取场馆列表（根据用户角色进行数据隔离）"""
    from app.models.user import UserRole
    from app.models.venue_staff import VenueStaff as VenueStaffRelation
    
    query = select(Venue).where(Venue.is_active == True)
    
    # 管理员、经理、主任可以查看所有场馆
    if current_user.role in [UserRole.admin, UserRole.manager, UserRole.director]:
        pass  # 不限制
    # 场馆工作人员只能查看自己授权的场馆
    elif current_user.role == UserRole.staff_venue:
        # 查询该工作人员授权的场馆ID列表
        venue_staff_query = select(VenueStaffRelation.venue_id).where(
            VenueStaffRelation.staff_id == current_user.id
        )
        venue_staff_result = await db.execute(venue_staff_query)
        authorized_venue_ids = [row[0] for row in venue_staff_result.all()]
        
        if authorized_venue_ids:
            query = query.filter(Venue.id.in_(authorized_venue_ids))
        else:
            return []
    # 其他角色只能查看公开场馆信息
    else:
        pass  # 不限制，允许其他用户查看场馆基本信息
    
    result = await db.execute(query)
    venues = result.scalars().all()
    
    return [
        {
            "id": venue.id,
            "venue_type": venue.venue_type,
            "name": venue.name,
            "address": venue.address,
            "phone": venue.phone,
            "description": venue.description,
            "capacity": venue.capacity,
            "open_time_mon": str(venue.open_time_mon) if venue.open_time_mon else None,
            "close_time_mon": str(venue.close_time_mon) if venue.close_time_mon else None,
            "open_time_tue": str(venue.open_time_tue) if venue.open_time_tue else None,
            "close_time_tue": str(venue.close_time_tue) if venue.close_time_tue else None,
            "open_time_wed": str(venue.open_time_wed) if venue.open_time_wed else None,
            "close_time_wed": str(venue.close_time_wed) if venue.close_time_wed else None,
            "open_time_thu": str(venue.open_time_thu) if venue.open_time_thu else None,
            "close_time_thu": str(venue.close_time_thu) if venue.close_time_thu else None,
            "open_time_fri": str(venue.open_time_fri) if venue.open_time_fri else None,
            "close_time_fri": str(venue.close_time_fri) if venue.close_time_fri else None,
            "open_time_sat": str(venue.open_time_sat) if venue.open_time_sat else None,
            "close_time_sat": str(venue.close_time_sat) if venue.close_time_sat else None,
            "open_time_sun": str(venue.open_time_sun) if venue.open_time_sun else None,
            "close_time_sun": str(venue.close_time_sun) if venue.close_time_sun else None
        }
        for venue in venues
    ]


@router.get("/time-config")
async def get_venue_time_config(
    venue_type: str = Query(..., description="场馆类型"),
    db: AsyncSession = Depends(get_db)
):
    """获取场馆时间配置（前端兼容格式）"""
    from datetime import date
    
    query = select(Venue).where(
        and_(
            Venue.venue_type == venue_type,
            Venue.is_active == True
        )
    )
    result = await db.execute(query)
    venue = result.scalar_one_or_none()
    
    today = date.today()
    day_of_week = today.weekday()
    
    day_mapping = {
        0: ('open_time_mon', 'close_time_mon'),
        1: ('open_time_tue', 'close_time_tue'),
        2: ('open_time_wed', 'close_time_wed'),
        3: ('open_time_thu', 'close_time_thu'),
        4: ('open_time_fri', 'close_time_fri'),
        5: ('open_time_sat', 'close_time_sat'),
        6: ('open_time_sun', 'close_time_sun')
    }
    
    if not venue:
        return {
            "closed_today": False,
            "open_time": "09:00",
            "close_time": "21:00",
            "venue_type": venue_type,
            "name": get_default_venue_name(venue_type)
        }
    
    def format_time(t):
        if t:
            return f"{t.hour:02d}:{t.minute:02d}"
        return "--:--"
    
    open_field, close_field = day_mapping.get(day_of_week)
    today_open = getattr(venue, open_field)
    today_close = getattr(venue, close_field)
    
    return {
        "closed_today": not (today_open and today_close),
        "open_time": format_time(today_open) if today_open else "09:00",
        "close_time": format_time(today_close) if today_close else "21:00",
        "venue_type": venue.venue_type,
        "name": venue.name
    }


@router.put("/time-config")
async def update_venue_time_config(
    venue_type: str = Query(..., description="场馆类型"),
    time_config: dict = Body(..., description="时间配置"),
    db: AsyncSession = Depends(get_db)
):
    """更新场馆时间配置"""
    from datetime import time as datetime_time
    
    query = select(Venue).where(
        and_(
            Venue.venue_type == venue_type,
            Venue.is_active == True
        )
    )
    result = await db.execute(query)
    venue = result.scalar_one_or_none()
    
    if not venue:
        raise HTTPException(status_code=404, detail="场馆不存在")
    
    days = ["mon", "tue", "wed", "thu", "fri", "sat", "sun"]
    
    for day in days:
        if day in time_config:
            day_config = time_config[day]
            open_time_key = f"open_time_{day}"
            close_time_key = f"close_time_{day}"
            
            if "open" in day_config:
                open_str = day_config["open"]
                if open_str:
                    parts = open_str.split(":")
                    if len(parts) == 2:
                        setattr(venue, open_time_key, datetime_time(int(parts[0]), int(parts[1])))
                    else:
                        setattr(venue, open_time_key, datetime_time(0, 0))
                else:
                    setattr(venue, open_time_key, datetime_time(0, 0))
            
            if "close" in day_config:
                close_str = day_config["close"]
                if close_str:
                    parts = close_str.split(":")
                    if len(parts) == 2:
                        setattr(venue, close_time_key, datetime_time(int(parts[0]), int(parts[1])))
                    else:
                        setattr(venue, close_time_key, datetime_time(0, 0))
                else:
                    setattr(venue, close_time_key, datetime_time(0, 0))
    
    await db.commit()
    await db.refresh(venue)
    
    def format_time(t):
        if t:
            return f"{t.hour:02d}:{t.minute:02d}"
        return "--:--"
    
    return {
        "venue_type": venue.venue_type,
        "name": venue.name,
        "time_config": {
            "mon": {"open": format_time(venue.open_time_mon), "close": format_time(venue.close_time_mon)},
            "tue": {"open": format_time(venue.open_time_tue), "close": format_time(venue.close_time_tue)},
            "wed": {"open": format_time(venue.open_time_wed), "close": format_time(venue.close_time_wed)},
            "thu": {"open": format_time(venue.open_time_thu), "close": format_time(venue.close_time_thu)},
            "fri": {"open": format_time(venue.open_time_fri), "close": format_time(venue.close_time_fri)},
            "sat": {"open": format_time(venue.open_time_sat), "close": format_time(venue.close_time_sat)},
            "sun": {"open": format_time(venue.open_time_sun), "close": format_time(venue.close_time_sun)}
        }
    }


@router.get("/stats", response_model=VenueStats)
async def get_venue_stats(
    venue_type: str = Query(..., description="场馆类型"),
    db: AsyncSession = Depends(get_db)
):
    """获取场馆统计数据"""
    from datetime import date, timedelta
    from app.models.reservation import Reservation
    
    # 查询场馆
    query = select(Venue).where(
        and_(
            Venue.venue_type == venue_type,
            Venue.is_active == True
        )
    )
    result = await db.execute(query)
    venue = result.scalar_one_or_none()
    
    if not venue:
        raise HTTPException(status_code=404, detail="场馆不存在")
    
    # 获取今日预约数量
    today = date.today()
    query = select(Reservation).where(
        and_(
            Reservation.service_type == venue_type,
            Reservation.reservation_date == today,
            Reservation.status.in_(["pending", "confirmed"])
        )
    )
    result = await db.execute(query)
    today_reservations = len(result.scalars().all())
    
    # 获取本周预约数量
    week_start = today - timedelta(days=today.weekday())
    week_end = week_start + timedelta(days=6)
    query = select(Reservation).where(
        and_(
            Reservation.service_type == venue_type,
            Reservation.reservation_date >= week_start,
            Reservation.reservation_date <= week_end,
            Reservation.status.in_(["pending", "confirmed"])
        )
    )
    result = await db.execute(query)
    week_reservations = len(result.scalars().all())
    
    # 获取本月预约数量
    month_start = today.replace(day=1)
    query = select(Reservation).where(
        and_(
            Reservation.service_type == venue_type,
            Reservation.reservation_date >= month_start,
            Reservation.status.in_(["pending", "confirmed"])
        )
    )
    result = await db.execute(query)
    month_reservations = len(result.scalars().all())
    
    return VenueStats(
        venue_id=venue.id,
        venue_name=venue.name,
        today_reservations=today_reservations,
        week_reservations=week_reservations,
        month_reservations=month_reservations,
        total_capacity=venue.capacity
    )


@router.get("/staff/stats", response_model=Dict[str, Any])
async def get_staff_venue_stats(
    user_id: int = Query(..., description="工作人员ID"),
    venue_id: int = Query(None, description="场馆ID（可选，不传则统计所有授权场馆）"),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_staff)
):
    """获取工作人员授权场馆的预约统计数据"""
    from datetime import date, timedelta
    from sqlalchemy import func
    from app.models.reservation import Reservation
    
    today = date.today()
    
    # 获取工作人员授权的场馆列表
    query = select(Venue).join(
        VenueStaffRelation, VenueStaffRelation.venue_id == Venue.id
    ).where(
        VenueStaffRelation.staff_id == user_id,
        Venue.is_active == True
    )
    
    if venue_id:
        query = query.where(Venue.id == venue_id)
    
    result = await db.execute(query)
    venues = result.scalars().all()
    
    if not venues:
        return {
            "today": 0,
            "week": 0,
            "month": 0,
            "total": 0,
            "total_capacity": 0,
            "venues": []
        }
    
    # 获取场馆类型列表
    venue_types = [v.venue_type for v in venues]
    
    # 获取今日预约数量
    today_query = select(func.count(Reservation.id)).where(
        Reservation.service_type.in_(venue_types),
        Reservation.reservation_date == today,
        Reservation.status.in_(["pending", "confirmed"])
    )
    result = await db.execute(today_query)
    today_reservations = result.scalar() or 0
    
    # 获取本周预约数量
    week_start = today - timedelta(days=today.weekday())
    week_end = week_start + timedelta(days=6)
    week_query = select(func.count(Reservation.id)).where(
        Reservation.service_type.in_(venue_types),
        Reservation.reservation_date >= week_start,
        Reservation.reservation_date <= week_end,
        Reservation.status.in_(["pending", "confirmed"])
    )
    result = await db.execute(week_query)
    week_reservations = result.scalar() or 0
    
    # 获取本月预约数量
    month_start = today.replace(day=1)
    month_query = select(func.count(Reservation.id)).where(
        Reservation.service_type.in_(venue_types),
        Reservation.reservation_date >= month_start,
        Reservation.status.in_(["pending", "confirmed"])
    )
    result = await db.execute(month_query)
    month_reservations = result.scalar() or 0
    
    # 获取总预约数量
    total_query = select(func.count(Reservation.id)).where(
        Reservation.service_type.in_(venue_types),
        Reservation.status.in_(["pending", "confirmed"])
    )
    result = await db.execute(total_query)
    total_reservations = result.scalar() or 0
    
    # 计算总容量
    total_capacity = sum(v.capacity for v in venues)
    
    return {
        "today": today_reservations,
        "week": week_reservations,
        "month": month_reservations,
        "total": total_reservations,
        "total_capacity": total_capacity,
        "venues": [{
            "id": v.id,
            "name": v.name,
            "venue_type": v.venue_type,
            "capacity": v.capacity
        } for v in venues]
    }


@router.get("/facilities", response_model=List[VenueFacilitySchema])
async def get_venue_facilities(
    venue_type: str = Query(..., description="场馆类型"),
    db: AsyncSession = Depends(get_db)
):
    """获取场馆设施列表"""
    # 查询场馆
    query = select(Venue).where(
        and_(
            Venue.venue_type == venue_type,
            Venue.is_active == True
        )
    )
    result = await db.execute(query)
    venue = result.scalar_one_or_none()
    
    if not venue:
        raise HTTPException(status_code=404, detail="场馆不存在")
    
    # 查询设施
    query = select(VenueFacility).where(
        and_(
            VenueFacility.venue_id == venue.id,
            VenueFacility.is_active == True
        )
    )
    result = await db.execute(query)
    facilities = result.scalars().all()
    
    return [VenueFacilitySchema.model_validate(f) for f in facilities]


@router.post("/facilities", response_model=VenueFacilitySchema)
async def create_venue_facility(
    venue_type: str = Query(..., description="场馆类型"),
    name: str = Query(..., description="设施名称"),
    description: Optional[str] = Query(None, description="设施描述"),
    db: AsyncSession = Depends(get_db)
):
    """创建场馆设施"""
    # 查询场馆
    query = select(Venue).where(
        and_(
            Venue.venue_type == venue_type,
            Venue.is_active == True
        )
    )
    result = await db.execute(query)
    venue = result.scalar_one_or_none()
    
    if not venue:
        raise HTTPException(status_code=404, detail="场馆不存在")
    
    # 创建设施
    facility = VenueFacility(
        venue_id=venue.id,
        name=name,
        description=description,
        is_active=True
    )
    db.add(facility)
    await db.commit()
    await db.refresh(facility)
    
    return VenueFacilitySchema.model_validate(facility)


@router.get("/time-slots")
async def get_time_slots(
    venue_type: str = Query(..., description="场馆类型"),
    date: date = Query(..., description="预约日期"),
    duration: int = Query(60, description="预约时长（分钟）"),
    db: AsyncSession = Depends(get_db)
):
    """获取所有时间段及占用状态（无需认证）"""
    from app.services.time_slot_service import TimeSlotService
    
    all_slots = await TimeSlotService.get_all_time_slots(
        db=db,
        venue_type=venue_type,
        reservation_date=date,
        duration_minutes=duration
    )
    
    return all_slots


@router.get("/default-duration")
async def get_default_duration(
    venue_type: str = Query(..., description="场馆类型")
):
    """获取默认预约时长"""
    from app.services.time_slot_service import TimeSlotService
    
    duration = TimeSlotService.get_default_duration(venue_type)
    
    return {"duration": duration}


@router.get("/type-config")
async def get_venue_type_config(
    venue_type: str = Query(..., description="场馆类型")
):
    """获取场馆类型配置"""
    from app.services.venue_type_service import VenueTypeService
    
    config = VenueTypeService.get_venue_type_config(venue_type)
    
    return config


@router.get("/types")
async def get_supported_venue_types():
    """获取支持的场馆类型列表"""
    from app.services.venue_type_service import VenueTypeService
    
    types = VenueTypeService.get_supported_venue_types()
    
    return types


@router.post("/import")
async def import_venue_data(
    venue_data: dict,
    db: AsyncSession = Depends(get_db)
):
    """汇入场馆数据"""
    from app.services.venue_import_service import VenueImportService
    
    venue = await VenueImportService.import_venue_data(db, venue_data)
    
    return VenueResponse.model_validate(venue)


@router.post("/import/batch")
async def import_batch_venues(
    venues_data: List[Dict],
    db: AsyncSession = Depends(get_db)
):
    """批量汇入场馆数据"""
    from app.services.venue_import_service import VenueImportService
    from app.schemas.venue import VenueResponse
    
    venues = await VenueImportService.import_batch_venues(db, venues_data)
    
    return [VenueResponse.model_validate(venue) for venue in venues]


@router.get("/config")
async def get_venue_config(
    venue_type: str = Query(..., description="场馆类型"),
    db: AsyncSession = Depends(get_db)
):
    """获取场馆配置信息"""
    from app.services.venue_sync_service import VenueSyncService
    
    config = await VenueSyncService.get_venue_config(db, venue_type)
    
    return config


@router.get("/configs")
async def get_all_venue_configs(
    db: AsyncSession = Depends(get_db)
):
    """获取所有场馆的配置信息"""
    from app.services.venue_sync_service import VenueSyncService
    
    configs = await VenueSyncService.get_all_venue_configs(db)
    
    return configs


# ========== 场馆管理 API ==========

@router.get("/", response_model=List[dict])
async def get_all_venues(
    db: AsyncSession = Depends(get_db)
):
    """获取所有场馆列表（管理端用）"""
    result = await db.execute(select(Venue).where(Venue.is_active == True))
    venues = result.scalars().all()
    
    venue_list = []
    for venue in venues:
        staff_list = []
        staff_names = []
        
        try:
            staff_query = select(VenueStaffRelation).where(VenueStaffRelation.venue_id == venue.id)
            staff_result = await db.execute(staff_query)
            venue_staff = staff_result.scalars().all()
            
            for vs in venue_staff:
                user_query = select(User).where(User.id == vs.staff_id)
                user_result = await db.execute(user_query)
                user = user_result.scalar_one_or_none()
                if user:
                    staff_list.append({
                        "id": user.id,
                        "name": user.nickname or user.username,
                        "phone": user.phone
                    })
                    staff_names.append(user.nickname or user.username)
        except Exception as e:
            print(f"Error fetching staff for venue {venue.id}: {e}")
        
        venue_list.append({
            "id": venue.id,
            "name": venue.name,
            "venue_type": venue.venue_type,
            "address": venue.address,
            "phone": venue.phone,
            "description": venue.description,
            "capacity": venue.capacity,
            "staff_list": staff_list,
            "staff_names": ", ".join(staff_names),
            "created_at": venue.created_at.isoformat() if venue.created_at else None,
            "updated_at": venue.updated_at.isoformat() if venue.updated_at else None
        })
    
    return venue_list


@router.get("/{venue_id}", response_model=dict)
async def get_venue_detail(
    venue_id: int,
    db: AsyncSession = Depends(get_db)
):
    """获取单个场馆详情（管理端用）"""
    result = await db.execute(select(Venue).where(Venue.id == venue_id))
    venue = result.scalar_one_or_none()
    
    if not venue:
        raise HTTPException(status_code=404, detail="场馆不存在")
    
    return {
        "id": venue.id,
        "name": venue.name,
        "venue_type": venue.venue_type,
        "address": venue.address,
        "phone": venue.phone,
        "description": venue.description,
        "capacity": venue.capacity,
        "staff_list": []
    }


@router.post("/", response_model=dict)
async def create_venue(
    venue_data: dict,
    db: AsyncSession = Depends(get_db)
):
    """创建场馆（管理端用）"""
    required_fields = ["name", "venue_type"]
    for field in required_fields:
        if field not in venue_data:
            raise HTTPException(status_code=400, detail=f"缺少必填字段: {field}")
    
    default_open_time = "09:00:00"
    default_close_time = "21:00:00"
    
    new_venue = Venue(
        name=venue_data["name"],
        venue_type=venue_data["venue_type"],
        address=venue_data.get("address", ""),
        phone=venue_data.get("phone", ""),
        description=venue_data.get("description", ""),
        capacity=venue_data.get("capacity", 1),
        open_time_mon=venue_data.get("open_time_mon", default_open_time),
        close_time_mon=venue_data.get("close_time_mon", default_close_time),
        open_time_tue=venue_data.get("open_time_tue", default_open_time),
        close_time_tue=venue_data.get("close_time_tue", default_close_time),
        open_time_wed=venue_data.get("open_time_wed", default_open_time),
        close_time_wed=venue_data.get("close_time_wed", default_close_time),
        open_time_thu=venue_data.get("open_time_thu", default_open_time),
        close_time_thu=venue_data.get("close_time_thu", default_close_time),
        open_time_fri=venue_data.get("open_time_fri", default_open_time),
        close_time_fri=venue_data.get("close_time_fri", default_close_time),
        open_time_sat=venue_data.get("open_time_sat", default_open_time),
        close_time_sat=venue_data.get("close_time_sat", default_close_time),
        open_time_sun=venue_data.get("open_time_sun", default_open_time),
        close_time_sun=venue_data.get("close_time_sun", default_close_time),
        is_active=True
    )
    
    db.add(new_venue)
    await db.commit()
    await db.refresh(new_venue)
    
    return {
        "id": new_venue.id,
        "name": new_venue.name,
        "venue_type": new_venue.venue_type,
        "address": new_venue.address,
        "phone": new_venue.phone,
        "description": new_venue.description,
        "capacity": new_venue.capacity
    }


@router.put("/{venue_id}", response_model=dict)
async def update_venue(
    venue_id: int,
    venue_data: dict,
    db: AsyncSession = Depends(get_db)
):
    """更新场馆信息（管理端用）"""
    result = await db.execute(select(Venue).where(Venue.id == venue_id))
    venue = result.scalar_one_or_none()
    
    if not venue:
        raise HTTPException(status_code=404, detail="场馆不存在")
    
    if "name" in venue_data:
        venue.name = venue_data["name"]
    if "venue_type" in venue_data:
        venue.venue_type = venue_data["venue_type"]
    if "address" in venue_data:
        venue.address = venue_data["address"]
    if "phone" in venue_data:
        venue.phone = venue_data["phone"]
    if "description" in venue_data:
        venue.description = venue_data["description"]
    if "capacity" in venue_data:
        venue.capacity = venue_data["capacity"]
    
    await db.commit()
    await db.refresh(venue)
    
    return {
        "id": venue.id,
        "name": venue.name,
        "venue_type": venue.venue_type,
        "address": venue.address,
        "phone": venue.phone,
        "description": venue.description,
        "capacity": venue.capacity
    }


@router.delete("/{venue_id}", response_model=dict)
async def delete_venue(
    venue_id: int,
    db: AsyncSession = Depends(get_db)
):
    """删除场馆（管理端用）"""
    result = await db.execute(select(Venue).where(Venue.id == venue_id))
    venue = result.scalar_one_or_none()
    
    if not venue:
        raise HTTPException(status_code=404, detail="场馆不存在")
    
    from sqlalchemy import text
    
    delete_query = text("DELETE FROM venue_staff_relation WHERE venue_id = :venue_id")
    await db.execute(delete_query, {"venue_id": venue_id})
    
    venue.is_active = False
    await db.commit()
    
    return {"message": "场馆删除成功"}


@router.post("/{venue_id}/staff", response_model=dict)
async def assign_venue_staff(
    venue_id: int,
    data: dict,
    db: AsyncSession = Depends(get_db)
):
    """为场馆分配工作人员（管理端用）"""
    try:
        # 验证场馆存在
        result = await db.execute(select(Venue).where(Venue.id == venue_id))
        venue = result.scalar_one_or_none()
        
        if not venue:
            raise HTTPException(status_code=404, detail="场馆不存在")
        
        staff_ids = data.get("staff_ids", [])
        
        # 删除该场馆现有的所有工作人员关联（使用新的关联表）
        delete_query = text("DELETE FROM venue_staff_relation WHERE venue_id = :venue_id")
        await db.execute(delete_query, {"venue_id": venue_id})
        await db.commit()
        
        assigned_staff = []
        
        # 创建新的工作人员关联并获取信息
        for staff_id in staff_ids:
            user_result = await db.execute(
                select(User).where(User.id == staff_id, User.role == "staff_venue")
            )
            user = user_result.scalar_one_or_none()
            
            if user:
                # 创建场馆工作人员关联记录（使用新的关联表）
                insert_query = text("INSERT INTO venue_staff_relation (venue_id, staff_id) VALUES (:venue_id, :staff_id)")
                await db.execute(insert_query, {"venue_id": venue_id, "staff_id": staff_id})
                
                assigned_staff.append({"id": user.id, "name": user.nickname or user.username})
        
        if assigned_staff:
            await db.commit()
        
        return {
            "venue_id": venue_id,
            "staff_count": len(assigned_staff),
            "staff_list": assigned_staff
        }
    except Exception as e:
        await db.rollback()
        print(f"Error assigning staff to venue {venue_id}: {e}")
        raise HTTPException(status_code=500, detail=str(e))


# ========== 场馆工作人员端口 API ==========

@router.get("/staff/venues", response_model=List[dict])
async def get_staff_venues(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """获取工作人员被授权管理的场馆列表"""
    try:
        # 使用认证后的用户ID，不再接受用户传递的user_id参数
        user_id = current_user.id
        print(f"get_staff_venues called with user_id={user_id}, current_user.role={current_user.role}")
        
        # 查询该工作人员关联的所有场馆（使用venue_staff_relation关联表）
        venue_ids = []
        try:
            relation_query = text("SELECT venue_id FROM venue_staff_relation WHERE staff_id = :user_id")
            relation_result = await db.execute(relation_query, {"user_id": user_id})
            venue_ids = [row[0] for row in relation_result.all()]
        except Exception as e:
            print(f"Error querying venue_staff_relation: {e}")
            print("Table may not exist, returning all venues as fallback")
        
        print(f"Found {len(venue_ids)} venue IDs for staff {user_id}")
        
        # 如果没有找到关联记录，返回所有场馆作为默认授权（用于测试目的）
        if not venue_ids:
            print("No venue relations found, returning all venues as fallback")
            all_venues_result = await db.execute(select(Venue).where(Venue.is_active == True))
            all_venues = all_venues_result.scalars().all()
            venues = []
            for venue in all_venues:
                venues.append({
                    "id": venue.id,
                    "name": venue.name,
                    "venue_type": venue.venue_type,
                    "address": venue.address,
                    "phone": venue.phone,
                    "description": venue.description,
                    "capacity": venue.capacity,
                    "open_time_mon": venue.open_time_mon.strftime("%H:%M:%S") if venue.open_time_mon else "09:00:00",
                    "close_time_mon": venue.close_time_mon.strftime("%H:%M:%S") if venue.close_time_mon else "21:00:00",
                    "open_time_tue": venue.open_time_tue.strftime("%H:%M:%S") if venue.open_time_tue else "09:00:00",
                    "close_time_tue": venue.close_time_tue.strftime("%H:%M:%S") if venue.close_time_tue else "21:00:00",
                    "open_time_wed": venue.open_time_wed.strftime("%H:%M:%S") if venue.open_time_wed else "09:00:00",
                    "close_time_wed": venue.close_time_wed.strftime("%H:%M:%S") if venue.close_time_wed else "21:00:00",
                    "open_time_thu": venue.open_time_thu.strftime("%H:%M:%S") if venue.open_time_thu else "09:00:00",
                    "close_time_thu": venue.close_time_thu.strftime("%H:%M:%S") if venue.close_time_thu else "21:00:00",
                    "open_time_fri": venue.open_time_fri.strftime("%H:%M:%S") if venue.open_time_fri else "09:00:00",
                    "close_time_fri": venue.close_time_fri.strftime("%H:%M:%S") if venue.close_time_fri else "21:00:00",
                    "open_time_sat": venue.open_time_sat.strftime("%H:%M:%S") if venue.open_time_sat else "09:00:00",
                    "close_time_sat": venue.close_time_sat.strftime("%H:%M:%S") if venue.close_time_sat else "21:00:00",
                    "open_time_sun": venue.open_time_sun.strftime("%H:%M:%S") if venue.open_time_sun else "09:00:00",
                    "close_time_sun": venue.close_time_sun.strftime("%H:%M:%S") if venue.close_time_sun else "21:00:00"
                })
            print(f"Returning {len(venues)} venues as fallback")
            return venues
        
        venues = []
        for venue_id in venue_ids:
            venue_result = await db.execute(select(Venue).where(Venue.id == venue_id, Venue.is_active == True))
            venue = venue_result.scalar_one_or_none()
            
            if venue:
                venues.append({
                    "id": venue.id,
                    "name": venue.name,
                    "venue_type": venue.venue_type,
                    "address": venue.address,
                    "phone": venue.phone,
                    "description": venue.description,
                    "capacity": venue.capacity,
                    "open_time_mon": venue.open_time_mon.strftime("%H:%M:%S") if venue.open_time_mon else "09:00:00",
                    "close_time_mon": venue.close_time_mon.strftime("%H:%M:%S") if venue.close_time_mon else "21:00:00",
                    "open_time_tue": venue.open_time_tue.strftime("%H:%M:%S") if venue.open_time_tue else "09:00:00",
                    "close_time_tue": venue.close_time_tue.strftime("%H:%M:%S") if venue.close_time_tue else "21:00:00",
                    "open_time_wed": venue.open_time_wed.strftime("%H:%M:%S") if venue.open_time_wed else "09:00:00",
                    "close_time_wed": venue.close_time_wed.strftime("%H:%M:%S") if venue.close_time_wed else "21:00:00",
                    "open_time_thu": venue.open_time_thu.strftime("%H:%M:%S") if venue.open_time_thu else "09:00:00",
                    "close_time_thu": venue.close_time_thu.strftime("%H:%M:%S") if venue.close_time_thu else "21:00:00",
                    "open_time_fri": venue.open_time_fri.strftime("%H:%M:%S") if venue.open_time_fri else "09:00:00",
                    "close_time_fri": venue.close_time_fri.strftime("%H:%M:%S") if venue.close_time_fri else "21:00:00",
                    "open_time_sat": venue.open_time_sat.strftime("%H:%M:%S") if venue.open_time_sat else "09:00:00",
                    "close_time_sat": venue.close_time_sat.strftime("%H:%M:%S") if venue.close_time_sat else "21:00:00",
                    "open_time_sun": venue.open_time_sun.strftime("%H:%M:%S") if venue.open_time_sun else "09:00:00",
                    "close_time_sun": venue.close_time_sun.strftime("%H:%M:%S") if venue.close_time_sun else "21:00:00"
                })
        
        print(f"Returning {len(venues)} venues")
        return venues
    except HTTPException as e:
        raise e
    except Exception as e:
        print(f"Error fetching venues for staff {user_id}: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.put("/staff/venue/{venue_id}", response_model=dict)
async def update_staff_venue(
    venue_id: int,
    user_id: int = Query(..., description="工作人员ID"),
    venue_data: dict = Body(...),
    db: AsyncSession = Depends(get_db)
):
    """工作人员更新被授权场馆的信息"""
    try:
        # 验证场馆存在
        result = await db.execute(select(Venue).where(Venue.id == venue_id, Venue.is_active == True))
        venue = result.scalar_one_or_none()
        
        if not venue:
            raise HTTPException(status_code=404, detail="场馆不存在")
        
        # 验证该工作人员是否被授权管理此场馆
        staff_result = await db.execute(
            select(VenueStaffRelation).where(VenueStaffRelation.venue_id == venue_id, VenueStaffRelation.staff_id == user_id)
        )
        venue_staff = staff_result.scalar_one_or_none()
        
        if not venue_staff:
            raise HTTPException(status_code=403, detail="您未被授权管理此场馆")
        
        # 更新场馆信息
        if "name" in venue_data:
            venue.name = venue_data["name"]
        if "address" in venue_data:
            venue.address = venue_data["address"]
        if "phone" in venue_data:
            venue.phone = venue_data["phone"]
        if "description" in venue_data:
            venue.description = venue_data["description"]
        if "capacity" in venue_data:
            venue.capacity = venue_data["capacity"]
        
        # 更新开放时间
        days = ["mon", "tue", "wed", "thu", "fri", "sat", "sun"]
        for day in days:
            open_time_key = f"open_time_{day}"
            close_time_key = f"close_time_{day}"
            if open_time_key in venue_data:
                setattr(venue, open_time_key, venue_data[open_time_key])
            if close_time_key in venue_data:
                setattr(venue, close_time_key, venue_data[close_time_key])
        
        await db.commit()
        await db.refresh(venue)
        
        return {
            "id": venue.id,
            "name": venue.name,
            "venue_type": venue.venue_type,
            "address": venue.address,
            "phone": venue.phone,
            "description": venue.description,
            "capacity": venue.capacity,
            "open_time_mon": venue.open_time_mon,
            "close_time_mon": venue.close_time_mon,
            "open_time_tue": venue.open_time_tue,
            "close_time_tue": venue.close_time_tue,
            "open_time_wed": venue.open_time_wed,
            "close_time_wed": venue.close_time_wed,
            "open_time_thu": venue.open_time_thu,
            "close_time_thu": venue.close_time_thu,
            "open_time_fri": venue.open_time_fri,
            "close_time_fri": venue.close_time_fri,
            "open_time_sat": venue.open_time_sat,
            "close_time_sat": venue.close_time_sat,
            "open_time_sun": venue.open_time_sun,
            "close_time_sun": venue.close_time_sun
        }
    except HTTPException as e:
        raise e
    except Exception as e:
        await db.rollback()
        print(f"Error updating venue {venue_id} for staff {user_id}: {e}")
        raise HTTPException(status_code=500, detail=str(e))

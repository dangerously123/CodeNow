from typing import List, Dict, Any
from fastapi import APIRouter, Depends, HTTPException, Query, Response
from sqlalchemy.ext.asyncio import AsyncSession
from app.api.deps import get_db, get_current_user, get_current_staff, get_current_active_user
from app.models.user import User
from app.schemas.reservation import ReservationCreate, ReservationUpdate, ReservationResponse, ReservationCreateBatch, ReservationQueryParams
from app.services.reservation_service import ReservationService

router = APIRouter()


@router.post("/", response_model=ReservationResponse, status_code=201)
async def create_reservation(
    reservation: ReservationCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """创建预约"""
    import time
    from sqlalchemy import select
    from app.models.user import UserRole
    from app.models.notification import Notification, NotificationType, NotificationStatus
    from app.core.websocket_manager import connection_manager
    
    # 验证服务类型
    from app.services.venue_type_service import VenueTypeService
    valid_service_types = [t['value'] for t in VenueTypeService.get_supported_venue_types()]
    if reservation.service_type not in valid_service_types:
        raise HTTPException(status_code=400, detail="Invalid service type")
    
    # 验证预约时长
    if not VenueTypeService.validate_reservation(reservation.service_type, reservation.service_duration * 60):
        config = VenueTypeService.get_venue_type_config(reservation.service_type)
        raise HTTPException(
            status_code=400, 
            detail=f"Invalid duration. Must be between {config['min_duration']} and {config['max_duration']} minutes"
        )
    
    # 创建预约
    db_reservation = await ReservationService.create_reservation(
        db=db, reservation_data=reservation, user_id=current_user.id
    )
    
    # 查询所有总台人员和管理员
    reception_users = await db.execute(
        select(User.id).where(User.role == UserRole.reception)
    )
    reception_ids = [row[0] for row in reception_users.all()]
    
    # 查询所有管理员
    admin_users = await db.execute(
        select(User.id).where(User.role.in_([UserRole.manager, UserRole.admin]))
    )
    admin_ids = [row[0] for row in admin_users.all()]
    
    # 合并接收通知的用户列表
    notification_user_ids = list(set(reception_ids + admin_ids))
    
    # 创建预约通知
    for user_id in notification_user_ids:
        notification = Notification(
            user_id=user_id,
            type=NotificationType.order_status,
            title="新预约服务",
            content=f"有新的预约：{db_reservation.service_name}",
            business_type="reservation",
            business_id=db_reservation.id,
            extra_data={
                "reservation_id": db_reservation.id,
                "service_name": db_reservation.service_name,
                "user_name": db_reservation.user_name,
                "contact_phone": db_reservation.contact_phone,
                "created_at": time.strftime("%Y-%m-%d %H:%M:%S")
            },
            status=NotificationStatus.unread
        )
        db.add(notification)
    
    await db.commit()
    
    # 发送WebSocket通知
    notification_message = {
        "type": "reservation_created",
        "reservation_id": db_reservation.id,
        "message": f"新预约已创建: {db_reservation.service_name}",
        "timestamp": time.strftime("%Y-%m-%d %H:%M:%S"),
        "user_name": db_reservation.user_name
    }
    
    for user_id in notification_user_ids:
        await connection_manager.send_to_user(notification_message, user_id)
    
    return ReservationResponse(
        id=db_reservation.id,
        user_name=db_reservation.user_name,
        contact_phone=db_reservation.contact_phone,
        service_type=db_reservation.service_type,
        service_name=db_reservation.service_name,
        reservation_date=db_reservation.reservation_date,
        reservation_time=db_reservation.reservation_time.strftime("%H:%M"),
        service_duration=db_reservation.service_duration,
        special_request=db_reservation.special_request,
        status=db_reservation.status,
        user_id=db_reservation.user_id,
        created_at=db_reservation.created_at,
        updated_at=db_reservation.updated_at
    )


@router.post("/batch", response_model=List[ReservationResponse], status_code=201)
async def create_reservations_batch(
    batch_data: ReservationCreateBatch,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """批量创建预约"""
    import logging
    import time
    from sqlalchemy import select
    from app.models.notification import Notification, NotificationType, NotificationStatus
    from app.core.websocket_manager import connection_manager
    
    logger = logging.getLogger(__name__)
    
    # 记录接收到的数据
    logger.info(f"Received batch reservation request: {batch_data.json()}")
    
    # 验证服务类型和预约时长
    from app.services.venue_type_service import VenueTypeService
    valid_service_types = [t['value'] for t in VenueTypeService.get_supported_venue_types()]
    logger.info(f"Valid service types: {valid_service_types}")
    
    for idx, reservation in enumerate(batch_data.reservations):
        logger.info(f"Processing reservation {idx}: service_type={reservation.service_type}, date={reservation.reservation_date}, time={reservation.reservation_time}, duration={reservation.service_duration}")
        
        if reservation.service_type not in valid_service_types:
            raise HTTPException(status_code=400, detail=f"Invalid service type: {reservation.service_type}")
        
        # 自动填充缺失的 service_name
        if not reservation.service_name:
            config = VenueTypeService.get_venue_type_config(reservation.service_type)
            reservation.service_name = config.get('name', reservation.service_type)
        
        # 设置默认服务时长
        if reservation.service_duration is None:
            config = VenueTypeService.get_venue_type_config(reservation.service_type)
            reservation.service_duration = config.get('default_duration', 60) / 60  # 转换为小时
        
        # 验证预约时长
        if not VenueTypeService.validate_reservation(reservation.service_type, reservation.service_duration * 60):
            config = VenueTypeService.get_venue_type_config(reservation.service_type)
            raise HTTPException(
                status_code=400, 
                detail=f"Invalid duration for {reservation.service_type}. Must be between {config['min_duration']} and {config['max_duration']} minutes"
            )
    
    # 批量创建预约
    db_reservations = await ReservationService.create_reservations_batch(
        db=db, reservations_data=batch_data.reservations, user_id=current_user.id
    )
    
    # 查询所有总台人员和管理员
    from app.models.user import UserRole
    reception_users = await db.execute(
        select(User.id).where(User.role == UserRole.reception)
    )
    reception_ids = [row[0] for row in reception_users.all()]
    
    admin_users = await db.execute(
        select(User.id).where(User.role.in_([UserRole.manager, UserRole.admin]))
    )
    admin_ids = [row[0] for row in admin_users.all()]
    
    # 合并接收通知的用户列表
    notification_user_ids = list(set(reception_ids + admin_ids))
    
    # 为每个预约创建通知
    for db_reservation in db_reservations:
        for user_id in notification_user_ids:
            notification = Notification(
                user_id=user_id,
                type=NotificationType.order_status,
                title="新预约服务",
                content=f"有新的预约：{db_reservation.service_name}",
                business_type="reservation",
                business_id=db_reservation.id,
                extra_data={
                    "reservation_id": db_reservation.id,
                    "service_name": db_reservation.service_name,
                    "user_name": db_reservation.user_name,
                    "contact_phone": db_reservation.contact_phone,
                    "created_at": time.strftime("%Y-%m-%d %H:%M:%S")
                },
                status=NotificationStatus.unread
            )
            db.add(notification)
    
    await db.commit()
    
    # 发送WebSocket通知
    for db_reservation in db_reservations:
        notification_message = {
            "type": "reservation_created",
            "reservation_id": db_reservation.id,
            "message": f"新预约已创建: {db_reservation.service_name}",
            "timestamp": time.strftime("%Y-%m-%d %H:%M:%S"),
            "user_name": db_reservation.user_name
        }
        
        for user_id in notification_user_ids:
            await connection_manager.send_to_user(notification_message, user_id)
    
    result = []
    for res in db_reservations:
        try:
            # 安全地获取时间字符串
            reservation_time_str = res.reservation_time.strftime("%H:%M") if res.reservation_time else "00:00"
            
            response_data = {
                "id": res.id,
                "user_name": res.user_name,
                "contact_phone": res.contact_phone,
                "service_type": res.service_type,
                "service_name": res.service_name,
                "reservation_date": res.reservation_date,
                "reservation_time": reservation_time_str,
                "service_duration": res.service_duration,
                "special_request": res.special_request,
                "status": res.status,
                "user_id": res.user_id,
                "created_at": res.created_at,
                "updated_at": res.updated_at
            }
            result.append(ReservationResponse(**response_data))
        except Exception as e:
            print(f"处理预约响应时出错: {e}, res.id={res.id}")
            raise
    
    return result


@router.get("/me", response_model=List[ReservationResponse])
async def get_my_reservations(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """获取当前用户的预约列表"""
    reservations = await ReservationService.get_reservations_by_user(
        db=db, user_id=current_user.id
    )
    
    return [
        ReservationResponse(
            id=res['id'],
            user_name=res['user_name'],
            contact_phone=res['contact_phone'],
            service_type=res['service_type'],
            service_name=res['service_name'],
            reservation_date=res['reservation_date'],
            reservation_time=res['reservation_time'].strftime("%H:%M"),
            service_duration=res['service_duration'],
            special_request=res['special_request'],
            status=res['status'],
            user_id=res['user_id'],
            created_at=res['created_at'],
            updated_at=res['updated_at']
        )
        for res in reservations
    ]


@router.get("/{reservation_id}", response_model=ReservationResponse)
async def get_reservation(
    reservation_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """获取预约详情"""
    reservation = await ReservationService.get_reservation_by_id(
        db=db, reservation_id=reservation_id
    )
    
    if not reservation:
        raise HTTPException(status_code=404, detail="Reservation not found")
    
    # 验证权限
    if reservation['user_id'] != current_user.id:
        raise HTTPException(status_code=403, detail="Not authorized")
    
    return ReservationResponse(
        id=reservation['id'],
        user_name=reservation['user_name'],
        contact_phone=reservation['contact_phone'],
        service_type=reservation['service_type'],
        service_name=reservation['service_name'],
        reservation_date=reservation['reservation_date'],
        reservation_time=reservation['reservation_time'].strftime("%H:%M"),
        service_duration=reservation['service_duration'],
        special_request=reservation['special_request'],
        status=reservation['status'],
        user_id=reservation['user_id'],
        created_at=reservation['created_at'],
        updated_at=reservation['updated_at']
    )


@router.get("/", response_model=Dict[str, Any])
async def get_reservations(
    start_date: str = Query(None, description="开始日期，格式: YYYY-MM-DD"),
    end_date: str = Query(None, description="结束日期，格式: YYYY-MM-DD"),
    service_type: str = Query(None, description="服务类型"),
    status: str = Query(None, description="预约状态"),
    skip: int = Query(0, ge=0, description="跳过记录数"),
    limit: int = Query(100, ge=1, le=1000, description="返回记录数"),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """多条件查询预约 - 仅返回当前用户的预约"""
    from datetime import datetime
    
    # 构建查询参数，强制使用当前用户的ID
    params = ReservationQueryParams(
        user_id=current_user.id,
        start_date=datetime.strptime(start_date, '%Y-%m-%d').date() if start_date else None,
        end_date=datetime.strptime(end_date, '%Y-%m-%d').date() if end_date else None,
        service_type=service_type,
        status=status,
        skip=skip,
        limit=limit
    )
    
    # 查询预约
    reservations = await ReservationService.get_reservations(db=db, params=params)
    
    # 构建响应数据
    items = [
        ReservationResponse(
            id=res['id'],
            user_name=res['user_name'],
            contact_phone=res['contact_phone'],
            service_type=res['service_type'],
            service_name=res['service_name'],
            reservation_date=res['reservation_date'],
            reservation_time=res['reservation_time'].strftime("%H:%M"),
            service_duration=res['service_duration'],
            special_request=res['special_request'],
            status=res['status'],
            user_id=res['user_id'],
            created_at=res['created_at'],
            updated_at=res['updated_at']
        )
        for res in reservations
    ]
    
    # 由于ReservationService.get_reservations返回的是列表，我们需要计算总数
    # 这里简化处理，使用当前页面的数据长度作为总数
    # 实际项目中，应该添加一个get_reservations_count方法来获取真实的总数
    total = len(items) + skip
    
    return {
        "items": items,
        "total": total,
        "skip": skip,
        "limit": limit
    }


@router.get("/staff/venues", response_model=List[ReservationResponse])
async def get_staff_venue_reservations(
    service_types: str = Query(None, description="服务类型列表，逗号分隔"),
    status: str = Query(None, description="预约状态"),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_staff)
):
    """获取工作人员授权场馆的预约列表"""
    from datetime import datetime
    from sqlalchemy import select, or_, and_
    from app.models.reservation import Reservation
    from app.models.venue_staff import VenueStaff as VenueStaffRelation
    from app.models.venue import Venue
    
    # 查询该工作人员授权的场馆ID列表
    venue_staff_query = select(VenueStaffRelation.venue_id).where(
        VenueStaffRelation.staff_id == current_user.id
    )
    venue_staff_result = await db.execute(venue_staff_query)
    authorized_venue_ids = [row[0] for row in venue_staff_result.all()]
    
    # 如果工作人员没有授权任何场馆，返回空列表
    if not authorized_venue_ids:
        return []
    
    # 查询授权场馆对应的服务类型
    venue_query = select(Venue.venue_type).where(
        Venue.id.in_(authorized_venue_ids),
        Venue.is_active == True
    )
    venue_result = await db.execute(venue_query)
    authorized_service_types = [row[0] for row in venue_result.all()]
    
    # 如果没有授权的服务类型，返回空列表
    if not authorized_service_types:
        return []
    
    # 解析服务类型列表（用户传入的过滤条件）
    type_list = []
    if service_types:
        type_list = [t.strip() for t in service_types.split(',') if t.strip()]
    
    # 构建查询
    query = select(Reservation)
    
    # 关键：只返回工作人员授权场馆的预约
    query = query.filter(Reservation.service_type.in_(authorized_service_types))
    
    # 按服务类型过滤（用户传入的条件）
    if type_list:
        # 只允许过滤用户已授权的服务类型
        filtered_types = [t for t in type_list if t in authorized_service_types]
        if filtered_types:
            query = query.filter(or_(*[Reservation.service_type == t for t in filtered_types]))
    
    # 按状态过滤
    if status:
        status_list = [s.strip() for s in status.split(',') if s.strip()]
        if status_list:
            query = query.filter(or_(*[Reservation.status == s for s in status_list]))
    
    # 按日期排序
    query = query.order_by(Reservation.reservation_date, Reservation.reservation_time)
    
    # 执行查询
    result = await db.execute(query)
    reservations = result.scalars().all()
    
    # 构建响应数据
    return [
        ReservationResponse(
            id=res.id,
            user_name=res.user_name,
            contact_phone=res.contact_phone,
            service_type=res.service_type,
            service_name=res.service_name,
            reservation_date=res.reservation_date,
            reservation_time=res.reservation_time.strftime("%H:%M") if res.reservation_time else "00:00",
            service_duration=res.service_duration,
            special_request=res.special_request,
            status=res.status,
            user_id=res.user_id,
            created_at=res.created_at,
            updated_at=res.updated_at
        )
        for res in reservations
    ]


@router.get("/admin/all", response_model=Dict[str, Any])
async def get_all_reservations(
    start_date: str = Query(None, description="开始日期，格式: YYYY-MM-DD"),
    end_date: str = Query(None, description="结束日期，格式: YYYY-MM-DD"),
    service_type: str = Query(None, description="服务类型"),
    status: str = Query(None, description="预约状态"),
    skip: int = Query(0, ge=0, description="跳过记录数"),
    limit: int = Query(100, ge=1, le=1000, description="返回记录数"),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """获取所有预约（管理员专用）"""
    from datetime import datetime
    
    # 验证权限 - 允许管理员、管理人员、主任和总台用户访问
    if current_user.role not in ['admin', 'manager', 'director', 'reception']:
        raise HTTPException(status_code=403, detail="Not authorized")
    
    # 构建查询参数，不限制用户ID
    params = ReservationQueryParams(
        user_id=None,
        start_date=datetime.strptime(start_date, '%Y-%m-%d').date() if start_date else None,
        end_date=datetime.strptime(end_date, '%Y-%m-%d').date() if end_date else None,
        service_type=service_type,
        status=status,
        skip=skip,
        limit=limit
    )
    
    # 查询预约
    reservations = await ReservationService.get_reservations(db=db, params=params)
    
    # 构建响应数据
    items = [
        ReservationResponse(
            id=res['id'],
            user_name=res['user_name'],
            contact_phone=res['contact_phone'],
            service_type=res['service_type'],
            service_name=res['service_name'],
            reservation_date=res['reservation_date'],
            reservation_time=res['reservation_time'].strftime("%H:%M"),
            service_duration=res['service_duration'],
            special_request=res['special_request'],
            status=res['status'],
            user_id=res['user_id'],
            created_at=res['created_at'],
            updated_at=res['updated_at']
        )
        for res in reservations
    ]
    
    # 获取总数
    total = await ReservationService.get_reservations_count(db=db, params=params)
    
    return {
        "items": items,
        "total": total,
        "skip": skip,
        "limit": limit
    }


@router.get("/export/csv")
async def export_reservations(
    user_id: int = Query(None, description="用户ID"),
    start_date: str = Query(None, description="开始日期，格式: YYYY-MM-DD"),
    end_date: str = Query(None, description="结束日期，格式: YYYY-MM-DD"),
    service_type: str = Query(None, description="服务类型"),
    status: str = Query(None, description="预约状态"),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_staff)
):
    """导出预约数据为CSV格式"""
    from datetime import datetime
    
    # 构建查询参数
    params = ReservationQueryParams(
        user_id=user_id,
        start_date=datetime.strptime(start_date, '%Y-%m-%d').date() if start_date else None,
        end_date=datetime.strptime(end_date, '%Y-%m-%d').date() if end_date else None,
        service_type=service_type,
        status=status,
        skip=0,
        limit=10000  # 导出时设置较大的限制
    )
    
    # 导出数据
    csv_data = await ReservationService.export_reservations(db=db, params=params)
    
    # 返回CSV文件
    return Response(
        content=csv_data,
        media_type="text/csv",
        headers={
            "Content-Disposition": f"attachment; filename=reservations_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
        }
    )


@router.put("/{reservation_id}", response_model=ReservationResponse)
async def update_reservation(
    reservation_id: int,
    reservation_update: ReservationUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """更新预约（用户自己）"""
    # 验证预约是否存在
    reservation = await ReservationService.get_reservation_by_id(
        db=db, reservation_id=reservation_id
    )
    
    if not reservation:
        raise HTTPException(status_code=404, detail="Reservation not found")
    
    # 验证权限 - 管理员可以更新任何预约，普通用户只能更新自己的预约
    if current_user.role not in ['admin', 'manager', 'director'] and reservation['user_id'] != current_user.id:
        raise HTTPException(status_code=403, detail="Not authorized")
    
    # 更新预约
    updated_reservation = await ReservationService.update_reservation(
        db=db, reservation_id=reservation_id, reservation_update=reservation_update
    )
    
    return ReservationResponse(
        id=updated_reservation['id'],
        user_name=updated_reservation['user_name'],
        contact_phone=updated_reservation['contact_phone'],
        service_type=updated_reservation['service_type'],
        service_name=updated_reservation['service_name'],
        reservation_date=updated_reservation['reservation_date'],
        reservation_time=updated_reservation['reservation_time'].strftime("%H:%M"),
        service_duration=updated_reservation['service_duration'],
        special_request=updated_reservation['special_request'],
        status=updated_reservation['status'],
        user_id=updated_reservation['user_id'],
        created_at=updated_reservation['created_at'],
        updated_at=updated_reservation['updated_at']
    )


@router.post("/{reservation_id}/status", response_model=ReservationResponse)
async def update_reservation_status(
    reservation_id: int,
    reservation_update: ReservationUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_staff)
):
    """更新预约状态（场馆工作人员）"""
    # 验证预约是否存在
    reservation = await ReservationService.get_reservation_by_id(
        db=db, reservation_id=reservation_id
    )
    
    if not reservation:
        raise HTTPException(status_code=404, detail="Reservation not found")
    
    # 更新预约
    updated_reservation = await ReservationService.update_reservation(
        db=db, reservation_id=reservation_id, reservation_update=reservation_update
    )
    
    # 发送通知给用户
    from app.models.notification import NotificationType
    from app.schemas.notification import NotificationCreate
    from app.services.notification_service import notification_service
    
    status_map = {
        "pending": "待处理",
        "confirmed": "已确认",
        "cancelled": "已拒绝",
        "completed": "已完成"
    }
    
    status_text = status_map.get(reservation_update.status, reservation_update.status)
    
    notification_data = NotificationCreate(
        user_id=reservation['user_id'],
        type=NotificationType.appointment,
        title="预约状态更新",
        content=f"您的预约「{updated_reservation['service_name']}」状态已更新为：{status_text}",
        business_type="reservation",
        business_id=updated_reservation['id'],
        extra_data={
            "service_name": updated_reservation['service_name'],
            "reservation_date": str(updated_reservation['reservation_date']),
            "reservation_time": updated_reservation['reservation_time'].strftime("%H:%M"),
            "status": reservation_update.status
        }
    )
    
    await notification_service.create_notification(db, notification_data)
    
    return ReservationResponse(
        id=updated_reservation['id'],
        user_name=updated_reservation['user_name'],
        contact_phone=updated_reservation['contact_phone'],
        service_type=updated_reservation['service_type'],
        service_name=updated_reservation['service_name'],
        reservation_date=updated_reservation['reservation_date'],
        reservation_time=updated_reservation['reservation_time'].strftime("%H:%M"),
        service_duration=updated_reservation['service_duration'],
        special_request=updated_reservation['special_request'],
        status=updated_reservation['status'],
        user_id=updated_reservation['user_id'],
        created_at=updated_reservation['created_at'],
        updated_at=updated_reservation['updated_at']
    )


@router.delete("/{reservation_id}")
async def cancel_reservation(
    reservation_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """取消预约"""
    reservation = await ReservationService.get_reservation_by_id(
        db=db, reservation_id=reservation_id
    )
    
    if not reservation:
        raise HTTPException(status_code=404, detail="Reservation not found")
    
    if reservation['user_id'] != current_user.id:
        raise HTTPException(status_code=403, detail="Not authorized")
    
    await ReservationService.cancel_reservation(db=db, reservation_id=reservation_id)
    
    return {"success": True, "message": "Reservation cancelled successfully"}


@router.get("/occupied-slots")
async def get_occupied_time_slots(
    service_type: str = Query(..., description="服务类型"),
    date: str = Query(..., description="日期，格式: YYYY-MM-DD"),
    db: AsyncSession = Depends(get_db)
):
    """获取指定日期和服务类型的已占用时间段"""
    from datetime import datetime
    from app.services.venue_type_service import VenueTypeService
    
    # 验证服务类型
    valid_service_types = [t['value'] for t in VenueTypeService.get_supported_venue_types()]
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
from fastapi import APIRouter, Depends, HTTPException, status, WebSocket, WebSocketDisconnect, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from typing import List, Optional
from app.db.database import get_db
from app.api.deps import get_current_user, check_role
from app.models.user import User, UserRole
from app.models.order import WorkOrder, OrderStatus, Comment, Review
from app.schemas.order import (
    WorkOrderCreate, WorkOrderUpdate, WorkOrderResponse,
    CommentCreate, CommentResponse, ReviewCreate, ReviewResponse,
    StatusUpdate
)
from app.services.order_state_machine import order_state_machine
from app.core.websocket_manager import connection_manager

router = APIRouter()


@router.post("", response_model=dict, status_code=status.HTTP_201_CREATED)
async def create_work_order(
    order_data: WorkOrderCreate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    创建报修工单
    
    Args:
        order_data: 工单创建数据
        current_user: 当前用户
        db: 数据库会话
        
    Returns:
        dict: 包含工单ID和状态的响应
    """
    import logging
    import time
    from pydantic import ValidationError
    from sqlalchemy import select
    
    logger = logging.getLogger(__name__)
    start_time = time.time()
    
    try:
        # 创建工单
        order = WorkOrder(
            title=order_data.title,
            description=order_data.description,
            reporter_id=current_user.id,
            images=order_data.images or [],
            latitude=order_data.latitude,
            longitude=order_data.longitude,
            status=OrderStatus.SUBMITTED  # 明确设置初始状态
        )
        db.add(order)
        
        # 执行flush获取自增主键ID
        await db.flush()
        order_id = order.id
        
        # 执行refresh确保获取最新数据
        await db.refresh(order)
        
        # 计算执行时间
        execution_time = time.time() - start_time
        logger.info(f"创建工单成功，工单ID: {order_id}, 执行时间: {execution_time:.4f}秒")
        
        # 创建系统通知给管理员
        from app.models.notification import Notification, NotificationType, NotificationStatus
        
        # 查询所有管理员用户（包括 manager 和 admin）
        manager_users = await db.execute(
            select(User.id).where(User.role.in_([UserRole.manager, UserRole.admin]))
        )
        manager_ids = [row[0] for row in manager_users.all()]
        
        logger.info(f"找到 {len(manager_ids)} 个管理员用户，将发送通知")
        
        # 为每个管理员创建通知
        for manager_id in manager_ids:
            notification = Notification(
                user_id=manager_id,
                type=NotificationType.order_status,
                title="新工单提交",
                content=f"有新的报修工单提交：{order.title}",
                business_type="work_order",
                business_id=order_id,
                extra_data={
                    "order_id": order_id,
                    "order_title": order.title,
                    "reporter_id": current_user.id,
                    "reporter_name": current_user.username,
                    "created_at": time.strftime("%Y-%m-%d %H:%M:%S")
                },
                status=NotificationStatus.unread
            )
            db.add(notification)
        
        # 提交事务
        await db.commit()
        
        # 发送WebSocket通知给所有管理员
        notification_message = {
            "type": "new_order",
            "order_id": order_id,
            "order_title": order.title,
            "message": f"有新的报修工单提交：{order.title}",
            "timestamp": time.strftime("%Y-%m-%d %H:%M:%S"),
            "reporter_name": current_user.username
        }
        
        for manager_id in manager_ids:
            await connection_manager.send_to_user(notification_message, manager_id)
            logger.info(f"已发送WebSocket通知给用户 {manager_id}")
        
        # 返回符合要求的响应格式
        return {
            "code": 201,
            "message": "工单创建成功",
            "data": {
                "id": order_id,
                "status": OrderStatus.SUBMITTED.value
            }
        }
        
    except ValidationError as e:
        # 处理Pydantic验证异常
        execution_time = time.time() - start_time
        logger.error(f"数据验证失败，执行时间: {execution_time:.4f}秒, 错误: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail={
                "code": 400,
                "message": "数据验证失败",
                "errors": e.errors()
            }
        )
    except Exception as e:
        # 处理其他异常
        execution_time = time.time() - start_time
        logger.error(f"创建工单失败，执行时间: {execution_time:.4f}秒, 错误: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail={
                "code": 500,
                "message": "数据库操作失败，请稍后重试",
                "error": str(e)
            }
        )


@router.get("", response_model=dict)
async def get_work_orders(
    page: int = Query(1, ge=1, description="当前页码"),
    page_size: int = Query(10, ge=1, le=100, description="每页记录数"),
    status: Optional[OrderStatus] = Query(None, description="工单状态"),
    keyword: Optional[str] = Query(None, description="搜索关键词"),
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    获取工单列表
    
    Args:
        page: 当前页码
        page_size: 每页记录数
        status: 工单状态筛选
        keyword: 搜索关键词
        current_user: 当前用户
        db: 数据库会话
        
    Returns:
        dict: 包含工单列表、总记录数、当前页码和每页记录数的响应
    """
    import logging
    import time
    from sqlalchemy import func
    
    logger = logging.getLogger(__name__)
    start_time = time.time()
    
    try:
        # 构建基础查询
        base_query = select(WorkOrder)
        
        # 根据用户角色过滤
        if current_user.role == UserRole.resident:
            # 普通用户只能看到自己的工单
            base_query = base_query.where(WorkOrder.reporter_id == current_user.id)
        elif current_user.role in ["staff_maintenance", "staff_venue", "staff_restaurant"]:
            # 工作人员只能看到分配给自己的工单
            base_query = base_query.where(WorkOrder.assigned_to == current_user.id)
        # manager角色可以看到所有工单
        
        # 根据状态过滤
        if status:
            base_query = base_query.where(WorkOrder.status == status)
        
        # 根据关键词搜索
        if keyword:
            from sqlalchemy import or_
            base_query = base_query.where(
                or_(
                    WorkOrder.title.ilike(f"%{keyword}%"),
                    WorkOrder.description.ilike(f"%{keyword}%")
                )
            )
        
        # 构建总记录数查询
        count_query = select(func.count(WorkOrder.id)).select_from(base_query.subquery())
        
        # 构建分页查询
        offset = (page - 1) * page_size
        paginated_query = base_query.order_by(WorkOrder.created_at.desc()).offset(offset).limit(page_size)
        
        # 并行执行查询
        import asyncio
        count_result, paginated_result = await asyncio.gather(
            db.execute(count_query),
            db.execute(paginated_query)
        )
        
        # 获取结果
        total = count_result.scalar() or 0
        orders = paginated_result.scalars().all()
        
        # 转换为响应模型
        items = [WorkOrderResponse.model_validate(order) for order in orders]
        
        # 计算执行时间
        execution_time = time.time() - start_time
        logger.info(f"获取工单列表成功，查询参数: page={page}, page_size={page_size}, status={status}, keyword={keyword}, 执行时间: {execution_time:.4f}秒, 结果数量: {len(items)}, 总记录数: {total}")
        
        # 返回符合前端要求的格式
        return {
            "items": items,
            "total": total,
            "page": page,
            "page_size": page_size
        }
        
    except Exception as e:
        execution_time = time.time() - start_time
        logger.error(f"获取工单列表失败，查询参数: page={page}, page_size={page_size}, status={status}, keyword={keyword}, 执行时间: {execution_time:.4f}秒, 错误: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="获取工单列表失败，请稍后重试"
        )


@router.get("/{order_id}", response_model=WorkOrderResponse)
async def get_work_order(
    order_id: int,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """获取工单详情"""
    order = await db.get(WorkOrder, order_id)
    if not order:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="工单不存在"
        )
    
    # 权限检查
    if current_user.role == "resident" and order.reporter_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Permission denied"
        )
    elif current_user.role in [UserRole.staff_maintenance, UserRole.staff_venue, UserRole.staff_restaurant] and order.assigned_to != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Permission denied"
        )
    
    return WorkOrderResponse.model_validate(order)


@router.put("/{order_id}", response_model=WorkOrderResponse)
async def update_work_order(
    order_id: int,
    order_data: WorkOrderUpdate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """更新工单"""
    order = await db.get(WorkOrder, order_id)
    if not order:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="工单不存在"
        )
    
    # 只有工单创建者可以更新
    if order.reporter_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Permission denied"
        )
    
    # 只有未处理的工单可以更新
    if order.status != OrderStatus.SUBMITTED:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="工单已开始处理，无法更新"
        )
    
    # 更新字段
    if order_data.title:
        order.title = order_data.title
    if order_data.description:
        order.description = order_data.description
    if order_data.images is not None:
        order.images = order_data.images
    
    await db.commit()
    await db.refresh(order)
    
    return WorkOrderResponse.model_validate(order)


@router.post("/{order_id}/status", response_model=WorkOrderResponse)
async def update_order_status(
    order_id: int,
    status_update: StatusUpdate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """更新工单状态"""
    # 使用状态机更新状态
    order = await order_state_machine.transition(
        db=db,
        order_id=order_id,
        new_status=status_update.status,
        user_id=current_user.id,
        user_role=current_user.role,
        reject_reason=status_update.reject_reason
    )
    
    # 广播状态变更通知
    await connection_manager.broadcast(
        {
            "type": "status_update",
            "order_id": order.id,
            "status": order.status.value,
            "message": f"工单状态已更新为: {order.status.value}"
        },
        order_id
    )
    
    return WorkOrderResponse.model_validate(order)


@router.post("/{order_id}/assign")
async def assign_order(
    order_id: int,
    assigned_to: int,
    current_user: User = Depends(check_role([UserRole.manager])),
    db: AsyncSession = Depends(get_db)
):
    """
    分配工单（管理员派单）
    
    实现事务一致性：
    1. 更新WorkOrder表：设置assigned_to（维修工ID）和status字段为'assigned'
    2. 插入Notification表：生成系统通知记录
    3. 利用get_db依赖的自动提交/回滚机制确保事务原子性
    4. 事务成功后触发WebSocket推送通知被指派的维修工
    
    事务自动提交机制：
    - get_db依赖会在yield session后自动执行await session.commit()
    - 若发生异常，会自动执行await session.rollback()
    - 无需手动调用commit()方法，依赖会处理事务管理
    """
    import logging
    import time
    
    logger = logging.getLogger(__name__)
    start_time = time.time()
    
    try:
        # 1. 获取工单
        order = await db.get(WorkOrder, order_id)
        if not order:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="工单不存在"
            )
        
        # 2. 检查被分配人是否存在且为staff角色
        assigned_user = await db.get(User, assigned_to)
        if not assigned_user or assigned_user.role not in ["staff_maintenance", "staff_venue", "staff_restaurant"]:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="被分配人不存在或不是工作人员"
            )
        
        # 3. 更新工单分配和状态
        order.assigned_to = assigned_to
        order.status = OrderStatus.ASSIGNED
        
        # 4. 创建系统通知
        from app.models.notification import Notification, NotificationType, NotificationStatus
        
        notification = Notification(
            user_id=assigned_to,
            type=NotificationType.order_status,
            title="新工单分配",
            content=f"您被分配了新工单：{order.title}",
            business_type="work_order",
            business_id=order_id,
            extra_data={
                "order_id": order_id,
                "order_title": order.title,
                "assigned_by": current_user.username,
                "assigned_at": time.strftime("%Y-%m-%d %H:%M:%S")
            },
            status=NotificationStatus.unread
        )
        
        # 添加通知到数据库会话
        db.add(notification)
        
        # 注意：这里不需要手动调用commit()
        # get_db依赖会在函数执行完成后自动提交事务
        # 若发生任何异常，会自动回滚
        
        # 计算执行时间
        execution_time = time.time() - start_time
        logger.info(f"工单分配成功，工单ID: {order_id}, 分配给: {assigned_to}, 执行时间: {execution_time:.4f}秒")
        
        # 5. 事务成功提交后，触发WebSocket推送
        # 构建通知消息
        notification_message = {
            "type": "new_assignment",
            "order_id": order_id,
            "order_title": order.title,
            "message": f"您被分配了新工单：{order.title}",
            "timestamp": time.strftime("%Y-%m-%d %H:%M:%S")
        }
        
        # 发送WebSocket通知给被指派的维修工
        await connection_manager.send_to_user(notification_message, assigned_to)
        
        # 6. 返回成功响应
        return {
            "code": 200,
            "message": "工单分配成功",
            "data": {
                "order_id": order_id,
                "assigned_to": assigned_to,
                "assigned_username": assigned_user.username,
                "status": OrderStatus.ASSIGNED.value
            }
        }
        
    except HTTPException:
        # 重新抛出HTTPException，让FastAPI处理
        raise
    except Exception as e:
        # 记录错误日志
        execution_time = time.time() - start_time
        logger.error(f"工单分配失败，工单ID: {order_id}, 分配给: {assigned_to}, 执行时间: {execution_time:.4f}秒, 错误: {str(e)}")
        
        # 抛出500错误
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail={
                "code": 500,
                "message": "工单分配失败，请稍后重试",
                "error": str(e)
            }
        )


@router.post("/{order_id}/comments", response_model=CommentResponse)
async def add_comment(
    order_id: int,
    comment_data: CommentCreate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """添加评论"""
    order = await db.get(WorkOrder, order_id)
    if not order:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="工单不存在"
        )
    
    # 权限检查
    if current_user.role == "resident" and order.reporter_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Permission denied"
        )
    elif current_user.role in [UserRole.staff_maintenance, UserRole.staff_venue, UserRole.staff_restaurant] and order.assigned_to != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Permission denied"
        )
    
    # 创建评论
    comment = Comment(
        order_id=order_id,
        sender_id=current_user.id,
        content=comment_data.content,
        images=comment_data.images or []
    )
    db.add(comment)
    await db.commit()
    await db.refresh(comment)
    
    # 广播评论通知
    await connection_manager.broadcast(
        {
            "type": "new_comment",
            "order_id": order_id,
            "comment_id": comment.id,
            "sender_id": current_user.id,
            "sender_name": current_user.username,
            "content": comment.content
        },
        order_id
    )
    
    return CommentResponse.model_validate(comment)


@router.get("/{order_id}/comments", response_model=List[CommentResponse])
async def get_comments(
    order_id: int,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """获取评论列表"""
    order = await db.get(WorkOrder, order_id)
    if not order:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="工单不存在"
        )
    
    # 权限检查
    if current_user.role == "resident" and order.reporter_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Permission denied"
        )
    elif current_user.role in [UserRole.staff_maintenance, UserRole.staff_venue, UserRole.staff_restaurant] and order.assigned_to != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Permission denied"
        )
    
    # 获取评论
    result = await db.execute(
        select(Comment).where(Comment.order_id == order_id).order_by(Comment.created_at)
    )
    comments = result.scalars().all()
    
    return [CommentResponse.model_validate(comment) for comment in comments]


@router.post("/{order_id}/reviews", response_model=ReviewResponse)
async def add_review(
    order_id: int,
    review_data: ReviewCreate,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """添加评价"""
    order = await db.get(WorkOrder, order_id)
    if not order:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="工单不存在"
        )
    
    # 只有工单创建者可以评价
    if order.reporter_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Permission denied"
        )
    
    # 只有已完成的工单可以评价
    if order.status != OrderStatus.COMPLETED:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="工单未完成，无法评价"
        )
    
    # 检查是否已评价
    result = await db.execute(select(Review).where(Review.order_id == order_id))
    if result.scalar_one_or_none():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="工单已评价"
        )
    
    # 创建评价
    review = Review(
        order_id=order_id,
        rating=review_data.rating,
        comment=review_data.comment
    )
    db.add(review)
    await db.commit()
    await db.refresh(review)
    
    return ReviewResponse.model_validate(review)


@router.websocket("/ws/orders/{order_id}")
async def websocket_endpoint(
    websocket: WebSocket,
    order_id: int
):
    """WebSocket端点"""
    # 接受连接
    await connection_manager.connect(websocket, order_id)
    
    try:
        while True:
            # 接收消息
            data = await websocket.receive_text()
            # 这里可以处理客户端发送的消息
            # 目前主要用于保持连接
    except WebSocketDisconnect:
        # 断开连接
        connection_manager.disconnect(websocket, order_id)

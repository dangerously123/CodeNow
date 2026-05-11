from fastapi import APIRouter, Depends, HTTPException, status, Query, WebSocket, WebSocketDisconnect, UploadFile, File
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from typing import List, Optional
from app.db.database import get_db
from app.api.deps import get_current_user, check_role, get_current_active_user
from app.models.user import User, UserRole
from app.models.restaurant import DishCategory, Dish, RestaurantOrder, OrderItem, Inventory
from app.schemas.restaurant import (
    DishCategoryCreate, DishCategoryUpdate, DishCategoryResponse,
    DishCreate, DishUpdate, DishResponse, DishListResponse,
    RestaurantOrderCreate, RestaurantOrderUpdate, OrderResponse, OrderListResponse,
    OrderItemResponse, InventoryCreate, InventoryUpdate, InventoryResponse,
    SalesStatsResponse, DailyStats,
    UserAddressCreate, UserAddressUpdate, UserAddressResponse
)
from app.services.restaurant_service import RestaurantService
from app.core.websocket_manager import connection_manager
import os
import uuid

router = APIRouter()
restaurant_service = RestaurantService()


# 菜品分类管理

@router.post("/categories", response_model=dict, status_code=status.HTTP_201_CREATED)
async def create_dish_category(
    category_data: DishCategoryCreate,
    current_user: User = Depends(check_role([UserRole.admin, UserRole.manager, UserRole.staff_restaurant])),
    db: AsyncSession = Depends(get_db)
):
    """
    创建菜品分类
    """
    try:
        category = await restaurant_service.create_dish_category(db, category_data)
        return {
            "code": 201,
            "message": "菜品分类创建成功",
            "data": DishCategoryResponse.model_validate(category)
        }
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail={
                "code": 500,
                "message": "创建菜品分类失败",
                "error": str(e)
            }
        )


@router.get("/categories", response_model=dict)
async def get_dish_categories(
    page: int = Query(1, ge=1, description="当前页码"),
    page_size: int = Query(10, ge=1, le=100, description="每页记录数"),
    db: AsyncSession = Depends(get_db)
):
    """
    获取菜品分类列表
    """
    # 暂时移除权限检查，允许无认证访问
    try:
        categories, total = await restaurant_service.get_dish_categories(db, page, page_size)
        items = [DishCategoryResponse.model_validate(category) for category in categories]
        return {
            "items": items,
            "total": total,
            "page": page,
            "page_size": page_size
        }
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail={
                "code": 500,
                "message": "获取菜品分类失败",
                "error": str(e)
            }
        )


@router.get("/categories/{category_id}", response_model=DishCategoryResponse)
async def get_dish_category(
    category_id: int,
    current_user: User = Depends(get_current_user),
    db: AsyncSession = Depends(get_db)
):
    """
    获取菜品分类详情
    """
    category = await restaurant_service.get_dish_category(db, category_id)
    if not category:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="菜品分类不存在"
        )
    return DishCategoryResponse.model_validate(category)


@router.put("/categories/{category_id}", response_model=DishCategoryResponse)
async def update_dish_category(
    category_id: int,
    category_data: DishCategoryUpdate,
    current_user: User = Depends(check_role([UserRole.admin, UserRole.manager, UserRole.staff_restaurant])),
    db: AsyncSession = Depends(get_db)
):
    """
    更新菜品分类
    """
    category = await restaurant_service.update_dish_category(db, category_id, category_data)
    if not category:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="菜品分类不存在"
        )
    return DishCategoryResponse.model_validate(category)


@router.delete("/categories/{category_id}", response_model=dict)
async def delete_dish_category(
    category_id: int,
    current_user: User = Depends(check_role([UserRole.admin, UserRole.manager, UserRole.staff_restaurant])),
    db: AsyncSession = Depends(get_db)
):
    """
    删除菜品分类
    """
    success = await restaurant_service.delete_dish_category(db, category_id)
    if not success:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="菜品分类不存在"
        )
    return {
        "code": 200,
        "message": "菜品分类删除成功"
    }


# 菜品管理

@router.post("/dishes", response_model=dict, status_code=status.HTTP_201_CREATED)
async def create_dish(
    dish_data: DishCreate,
    db: AsyncSession = Depends(get_db)
):
    """
    创建菜品
    """
    # 暂时移除权限检查，允许无认证访问
    # 模拟一个用户ID
    user_id = 1
    try:
        # 检查用户是否存在，如果不存在则创建
        from app.models.user import User
        from sqlalchemy import select
        result = await db.execute(select(User).where(User.id == user_id))
        user = result.scalars().first()
        if not user:
            user = User(
                id=user_id,
                username=f"user_{user_id}",
                password="password123",
                nickname=f"用户{user_id}",
                phone=f"1380013800{user_id}",
                role="user"
            )
            db.add(user)
            await db.commit()
            await db.refresh(user)
        dish = await restaurant_service.create_dish(db, dish_data)
        return {
            "code": 201,
            "message": "菜品创建成功",
            "data": DishResponse.model_validate(dish)
        }
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail={
                "code": 500,
                "message": "创建菜品失败",
                "error": str(e)
            }
        )


@router.get("/dishes", response_model=dict)
async def get_dishes(
    page: int = Query(1, ge=1, description="当前页码"),
    page_size: int = Query(10, ge=1, le=100, description="每页记录数"),
    category_id: Optional[int] = Query(None, description="分类ID"),
    keyword: Optional[str] = Query(None, description="搜索关键词"),
    db: AsyncSession = Depends(get_db)
):
    """
    获取菜品列表
    """
    # 暂时移除权限检查，允许无认证访问
    try:
        dishes, total = await restaurant_service.get_dishes(db, page, page_size, category_id, keyword)
        items = [DishResponse.model_validate(dish) for dish in dishes]
        return {
            "items": items,
            "total": total,
            "page": page,
            "page_size": page_size
        }
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail={
                "code": 500,
                "message": "获取菜品失败",
                "error": str(e)
            }
        )


@router.get("/dishes/{dish_id}", response_model=DishResponse)
async def get_dish(
    dish_id: int,
    db: AsyncSession = Depends(get_db)
):
    """
    获取菜品详情
    """
    # 暂时移除权限检查，允许无认证访问
    dish = await restaurant_service.get_dish(db, dish_id)
    if not dish:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="菜品不存在"
        )
    return DishResponse.model_validate(dish)


@router.put("/dishes/{dish_id}", response_model=DishResponse)
async def update_dish(
    dish_id: int,
    dish_data: DishUpdate,
    db: AsyncSession = Depends(get_db)
):
    """
    更新菜品
    """
    # 暂时移除权限检查，允许无认证访问
    # 模拟一个用户ID
    user_id = 1
    try:
        # 检查用户是否存在，如果不存在则创建
        from app.models.user import User
        from sqlalchemy import select
        result = await db.execute(select(User).where(User.id == user_id))
        user = result.scalars().first()
        if not user:
            user = User(
                id=user_id,
                username=f"user_{user_id}",
                password="password123",
                nickname=f"用户{user_id}",
                phone=f"1380013800{user_id}",
                role="user"
            )
            db.add(user)
            await db.commit()
            await db.refresh(user)
        dish = await restaurant_service.update_dish(db, dish_id, dish_data, user_id)
        if not dish:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="菜品不存在"
            )
        return DishResponse.model_validate(dish)
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail={
                "code": 500,
                "message": "更新菜品失败",
                "error": str(e)
            }
        )


@router.delete("/dishes/{dish_id}", response_model=dict)
async def delete_dish(
    dish_id: int,
    db: AsyncSession = Depends(get_db)
):
    """
    删除菜品
    """
    # 暂时移除权限检查，允许无认证访问
    success = await restaurant_service.delete_dish(db, dish_id)
    if not success:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="菜品不存在"
        )
    return {
        "code": 200,
        "message": "菜品删除成功"
    }


# 订单管理

@router.post("/orders", response_model=dict, status_code=status.HTTP_201_CREATED)
async def create_order(
    order_data: RestaurantOrderCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """
    创建订单
    """
    import time
    try:
        order = await restaurant_service.create_order(db, order_data, current_user.id)
        
        # 查询所有后厨人员和管理员
        from sqlalchemy import select
        kitchen_users = await db.execute(
            select(User.id).where(User.role == UserRole.kitchen)
        )
        kitchen_ids = [row[0] for row in kitchen_users.all()]
        
        # 查询所有管理员
        admin_users = await db.execute(
            select(User.id).where(User.role.in_([UserRole.manager, UserRole.admin]))
        )
        admin_ids = [row[0] for row in admin_users.all()]
        
        # 合并接收通知的用户列表
        notification_user_ids = list(set(kitchen_ids + admin_ids))
        
        # 创建订单通知
        from app.models.notification import Notification, NotificationType, NotificationStatus
        
        for user_id in notification_user_ids:
            notification = Notification(
                user_id=user_id,
                type=NotificationType.order_status,
                title="新餐厅订单",
                content=f"有新的餐厅订单：#{order.id}",
                business_type="restaurant_order",
                business_id=order.id,
                extra_data={
                    "order_id": order.id,
                    "created_at": time.strftime("%Y-%m-%d %H:%M:%S"),
                    "user_name": current_user.username
                },
                status=NotificationStatus.unread
            )
            db.add(notification)
        
        await db.commit()
        
        # 发送WebSocket通知
        notification_message = {
            "type": "order_created",
            "order_id": order.id,
            "message": f"新订单已创建: #{order.id}",
            "timestamp": time.strftime("%Y-%m-%d %H:%M:%S"),
            "user_name": current_user.username
        }
        
        for user_id in notification_user_ids:
            await connection_manager.send_to_user(notification_message, user_id)
        
        return {
            "code": 201,
            "message": "订单创建成功",
            "data": OrderResponse.model_validate(order)
        }
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail={
                "code": 500,
                "message": "创建订单失败",
                "error": str(e)
            }
        )


@router.get("/orders", response_model=dict)
async def get_orders(
    page: int = Query(1, ge=1, description="当前页码"),
    page_size: int = Query(10, ge=1, le=100, description="每页记录数"),
    status: Optional[str] = Query(None, description="订单状态"),
    keyword: Optional[str] = Query(None, description="搜索关键词"),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """
    获取订单列表 - 仅返回当前用户的订单
    """
    try:
        # 转换分页参数：page, page_size -> skip, limit
        skip = (page - 1) * page_size
        limit = page_size
        
        # 转换状态参数
        from app.models.restaurant import OrderStatus
        order_status = None
        if status:
            try:
                order_status = OrderStatus(status)
            except ValueError:
                pass
        
        # 调用服务层方法，获取当前用户的订单
        orders = await restaurant_service.get_orders(db, order_status, current_user.id, skip, limit)
        
        # 计算总数（这里简化处理，实际应该单独查询总数）
        total = len(orders)
        
        # 查询用户信息和菜品信息
        user_ids = {order["user_id"] for order in orders if order["user_id"]}
        dish_ids = set()
        for order in orders:
            for item in order["items"]:
                dish_ids.add(item["dish_id"])
        
        # 获取用户信息
        users = {}
        if user_ids:
            from app.models.user import User
            user_query = select(User).where(User.id.in_(user_ids))
            user_result = await db.execute(user_query)
            for user in user_result.scalars().all():
                users[user.id] = {"name": user.nickname or user.username, "phone": user.phone}
        
        # 获取菜品信息
        dishes = {}
        if dish_ids:
            from app.models.restaurant import Dish
            dish_query = select(Dish).where(Dish.id.in_(dish_ids))
            dish_result = await db.execute(dish_query)
            for dish in dish_result.scalars().all():
                dishes[dish.id] = dish.name
        
        # 转换为前端期望的格式
        items = []
        for order in orders:
            order_items = []
            for item in order["items"]:
                order_items.append({
                    "name": dishes.get(item["dish_id"], f"菜品{item['dish_id']}"),
                    "quantity": item["quantity"]
                })
            
            user_info = users.get(order["user_id"], {})
            items.append({
                "id": order["order_no"],
                "customerName": user_info.get("name", "未知用户"),
                "phone": user_info.get("phone", "未知"),
                "totalAmount": order["total_price"],
                "status": order["status"],
                "createTime": order["created_at"].strftime("%Y-%m-%d %H:%M:%S") if order["created_at"] else "",
                "items": order_items
            })
        
        return {
            "items": items,
            "total": total,
            "page": page,
            "page_size": page_size
        }
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail={
                "code": 500,
                "message": "获取订单失败",
                "error": str(e)
            }
        )


@router.get("/orders/all", response_model=dict)
async def get_all_orders(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """
    获取所有订单（管理员/工作人员）
    """
    try:
        # 调用服务层方法，获取所有订单
        orders = await restaurant_service.get_orders(db, None, None, 0, 1000)
        
        # 查询用户信息和菜品信息
        user_ids = {order["user_id"] for order in orders if order["user_id"]}
        dish_ids = set()
        for order in orders:
            for item in order["items"]:
                dish_ids.add(item["dish_id"])
        
        # 获取用户信息
        users = {}
        if user_ids:
            from app.models.user import User
            user_query = select(User).where(User.id.in_(user_ids))
            user_result = await db.execute(user_query)
            for user in user_result.scalars().all():
                users[user.id] = {"name": user.nickname or user.username, "phone": user.phone}
        
        # 获取菜品信息
        dishes = {}
        if dish_ids:
            from app.models.restaurant import Dish
            dish_query = select(Dish).where(Dish.id.in_(dish_ids))
            dish_result = await db.execute(dish_query)
            for dish in dish_result.scalars().all():
                dishes[dish.id] = dish.name
        
        # 转换为前端期望的格式
        items = []
        for order in orders:
            order_items = []
            for item in order["items"]:
                order_items.append({
                    "name": dishes.get(item["dish_id"], f"菜品{item['dish_id']}"),
                    "quantity": item["quantity"]
                })
            
            user_info = users.get(order["user_id"], {})
            items.append({
                "id": order["order_no"],
                "customerName": user_info.get("name", "未知用户"),
                "phone": user_info.get("phone", "未知"),
                "totalAmount": order["total_price"],
                "status": order["status"],
                "createTime": order["created_at"].strftime("%Y-%m-%d %H:%M:%S") if order["created_at"] else "",
                "items": order_items
            })
        
        return {
            "items": items,
            "total": len(items)
        }
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail={
                "code": 500,
                "message": "获取订单失败",
                "error": str(e)
            }
        )


@router.get("/orders/{order_id}", response_model=OrderResponse)
async def get_order(
    order_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """
    获取订单详情
    """
    # 管理员和所有工作人员可以查看所有订单
    # 普通用户只能查看自己的订单
    user_role = current_user.role.value if hasattr(current_user.role, 'value') else current_user.role
    order = await restaurant_service.get_order(db, order_id, current_user.id, user_role)
    if not order:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="订单不存在"
        )
    return OrderResponse.model_validate(order)


@router.put("/orders/{order_id}/status", response_model=OrderResponse)
async def update_order_status(
    order_id: int,
    status: str,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """
    更新订单状态
    """
    # 只有餐厅工作人员或管理员可以更新订单状态
    if current_user.role not in ["manager", "staff_restaurant", "admin"]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="无权操作"
        )
    
    order = await restaurant_service.update_order_status(db, order_id, status)
    if not order:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="订单不存在"
        )
    # 广播状态变更通知
    await connection_manager.broadcast(
        {
            "type": "order_status_updated",
            "order_id": order.id,
            "status": order.status.value,
            "message": f"订单状态已更新为: {order.status.value}"
        },
        "restaurant_orders"
    )
    return OrderResponse.model_validate(order)


@router.delete("/orders/{order_id}", response_model=dict)
async def delete_order(
    order_id: str,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """
    删除订单
    """
    # 先获取订单信息，检查是否属于当前用户
    from app.models.restaurant import RestaurantOrder
    from sqlalchemy import select
    
    # 支持通过订单ID（整数）或订单号（字符串如 ORDxxx）查询
    if order_id.isdigit():
        # 如果是纯数字，尝试按ID查询
        result = await db.execute(select(RestaurantOrder).where(RestaurantOrder.id == int(order_id)))
    else:
        # 否则按订单号查询
        result = await db.execute(select(RestaurantOrder).where(RestaurantOrder.order_no == order_id))
    order = result.scalars().first()
    
    if not order:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="订单不存在"
        )
    
    # 获取当前用户角色（处理枚举值）
    user_role = current_user.role.value if hasattr(current_user.role, 'value') else current_user.role
    
    # 管理员、餐厅工作人员可以删除任何订单，普通用户只能删除自己的订单
    is_admin_or_staff = user_role in ["manager", "staff_restaurant", "admin"]
    is_owner = order.user_id == current_user.id
    
    if not is_admin_or_staff and not is_owner:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="无权操作"
        )
    
    success = await restaurant_service.delete_order(db, order.id)
    if not success:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="订单不存在"
        )
    return {
        "code": 200,
        "message": "订单删除成功"
    }


# 库存管理

@router.post("/inventory", response_model=dict, status_code=status.HTTP_201_CREATED)
async def create_inventory(
    inventory_data: InventoryCreate,
    current_user: User = Depends(check_role([UserRole.admin, UserRole.manager, UserRole.staff_restaurant])),
    db: AsyncSession = Depends(get_db)
):
    """
    创建库存记录
    """
    try:
        inventory = await restaurant_service.create_inventory(db, inventory_data)
        return {
            "code": 201,
            "message": "库存记录创建成功",
            "data": InventoryResponse.model_validate(inventory)
        }
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail={
                "code": 500,
                "message": "创建库存记录失败",
                "error": str(e)
            }
        )


@router.get("/inventory", response_model=dict)
async def get_inventory(
    page: int = Query(1, ge=1, description="当前页码"),
    page_size: int = Query(10, ge=1, le=100, description="每页记录数"),
    keyword: Optional[str] = Query(None, description="搜索关键词"),
    current_user: User = Depends(check_role([UserRole.admin, UserRole.manager, UserRole.staff_restaurant])),
    db: AsyncSession = Depends(get_db)
):
    """
    获取库存列表
    """
    try:
        inventory_items, total = await restaurant_service.get_inventory(db, page, page_size, keyword)
        items = [InventoryResponse.model_validate(item) for item in inventory_items]
        return {
            "items": items,
            "total": total,
            "page": page,
            "page_size": page_size
        }
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail={
                "code": 500,
                "message": "获取库存失败",
                "error": str(e)
            }
        )


@router.put("/inventory/{inventory_id}", response_model=InventoryResponse)
async def update_inventory(
    inventory_id: int,
    inventory_data: InventoryUpdate,
    current_user: User = Depends(check_role([UserRole.admin, UserRole.manager, UserRole.staff_restaurant])),
    db: AsyncSession = Depends(get_db)
):
    """
    更新库存记录
    """
    inventory = await restaurant_service.update_inventory(db, inventory_id, inventory_data)
    if not inventory:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="库存记录不存在"
        )
    return InventoryResponse.model_validate(inventory)


# 销售统计

@router.get("/stats/sales", response_model=SalesStatsResponse)
async def get_sales_stats(
    start_date: str = Query(..., description="开始日期 (YYYY-MM-DD)"),
    end_date: str = Query(..., description="结束日期 (YYYY-MM-DD)"),
    db: AsyncSession = Depends(get_db)
):
    """
    获取销售统计数据
    """
    from datetime import datetime, timedelta
    try:
        start_datetime = datetime.strptime(start_date, '%Y-%m-%d')
        end_datetime = datetime.strptime(end_date, '%Y-%m-%d') + timedelta(days=1) - timedelta(microseconds=1)
        
        stats = await restaurant_service.get_sales_stats(db, start_datetime, end_datetime)
        top_dishes = await restaurant_service.get_hot_dishes(db, limit=10)
        daily_stats = await restaurant_service.get_daily_stats(db, days=7)
        
        return SalesStatsResponse(
            stats=stats,
            top_dishes=top_dishes,
            daily_stats=daily_stats
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail={
                "code": 500,
                "message": "获取销售统计失败",
                "error": str(e)
            }
        )


# 今日概况

@router.get("/overview/today", response_model=dict)
async def get_today_overview(
    db: AsyncSession = Depends(get_db)
):
    """
    获取今日概况数据
    """
    # 暂时移除权限检查，允许无认证访问
    try:
        overview = await restaurant_service.get_today_overview(db)
        return {
            "code": 200,
            "message": "获取今日概况成功",
            "data": overview
        }
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail={
                "code": 500,
                "message": "获取今日概况失败",
                "error": str(e)
            }
        )


# 图片上传端点

@router.post("/upload", response_model=dict)
async def upload_image(
    file: UploadFile = File(...),
    current_user: User = Depends(get_current_active_user)
):
    """
    上传菜品图片
    """
    # 验证文件类型
    allowed_types = ["image/jpeg", "image/png", "image/gif", "image/webp"]
    if file.content_type not in allowed_types:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="不支持的文件类型，仅支持JPG、PNG、GIF、WebP格式"
        )
    
    # 创建上传目录
    upload_dir = "uploads/dishes"
    os.makedirs(upload_dir, exist_ok=True)
    
    # 生成唯一文件名
    ext = os.path.splitext(file.filename)[1]
    filename = f"{uuid.uuid4().hex}{ext}"
    file_path = os.path.join(upload_dir, filename)
    
    # 保存文件
    try:
        content = await file.read()
        with open(file_path, "wb") as f:
            f.write(content)
        
        # 返回文件URL
        file_url = f"http://localhost:8000/{file_path}"
        
        return {
            "code": 200,
            "message": "图片上传成功",
            "data": {
                "url": file_url,
                "filename": filename
            }
        }
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"图片上传失败: {str(e)}"
        )


# 用户地址管理

@router.post("/addresses", response_model=dict, status_code=status.HTTP_201_CREATED)
async def create_address(
    address_data: UserAddressCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """
    创建收货地址 - 每个用户独立管理自己的地址
    """
    try:
        from app.models.restaurant import UserAddress
        
        # 创建新地址
        new_address = UserAddress(
            user_id=current_user.id,
            name=address_data.name,
            phone=address_data.phone,
            gateway=address_data.gateway,
            detail=address_data.detail,
            is_default=address_data.is_default,
            is_last_used=True
        )
        
        # 如果设置为默认地址，将其他地址的默认标记取消
        if address_data.is_default:
            await db.execute(
                select(UserAddress).where(UserAddress.user_id == current_user.id)
            )
            addresses = await db.execute(
                select(UserAddress).where(UserAddress.user_id == current_user.id)
            )
            for addr in addresses.scalars().all():
                addr.is_default = False
        
        db.add(new_address)
        await db.commit()
        await db.refresh(new_address)
        
        return {
            "code": 201,
            "message": "地址创建成功",
            "data": UserAddressResponse.model_validate(new_address)
        }
    except Exception as e:
        await db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail={
                "code": 500,
                "message": "创建地址失败",
                "error": str(e)
            }
        )


@router.get("/addresses", response_model=dict)
async def get_user_addresses(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """
    获取当前用户的收货地址列表
    """
    try:
        from app.models.restaurant import UserAddress
        from sqlalchemy import select
        
        result = await db.execute(
            select(UserAddress)
            .where(UserAddress.user_id == current_user.id)
            .order_by(UserAddress.is_default.desc(), UserAddress.is_last_used.desc(), UserAddress.created_at.desc())
        )
        addresses = result.scalars().all()
        
        items = [UserAddressResponse.model_validate(addr) for addr in addresses]
        
        return {
            "code": 200,
            "message": "获取地址列表成功",
            "data": items
        }
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail={
                "code": 500,
                "message": "获取地址列表失败",
                "error": str(e)
            }
        )


@router.get("/addresses/{address_id}", response_model=dict)
async def get_address(
    address_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """
    获取单个地址详情（仅允许访问自己的地址）
    """
    try:
        from app.models.restaurant import UserAddress
        from sqlalchemy import select
        
        result = await db.execute(
            select(UserAddress)
            .where(UserAddress.id == address_id)
            .where(UserAddress.user_id == current_user.id)
        )
        address = result.scalars().first()
        
        if not address:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="地址不存在"
            )
        
        return {
            "code": 200,
            "message": "获取地址成功",
            "data": UserAddressResponse.model_validate(address)
        }
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail={
                "code": 500,
                "message": "获取地址失败",
                "error": str(e)
            }
        )


@router.put("/addresses/{address_id}", response_model=dict)
async def update_address(
    address_id: int,
    address_data: UserAddressUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """
    更新收货地址（仅允许更新自己的地址）
    """
    try:
        from app.models.restaurant import UserAddress
        from sqlalchemy import select
        
        result = await db.execute(
            select(UserAddress)
            .where(UserAddress.id == address_id)
            .where(UserAddress.user_id == current_user.id)
        )
        address = result.scalars().first()
        
        if not address:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="地址不存在"
            )
        
        # 更新字段
        if address_data.name is not None:
            address.name = address_data.name
        if address_data.phone is not None:
            address.phone = address_data.phone
        if address_data.gateway is not None:
            address.gateway = address_data.gateway
        if address_data.detail is not None:
            address.detail = address_data.detail
        if address_data.is_default is not None:
            # 如果设置为默认地址，将其他地址的默认标记取消
            if address_data.is_default:
                other_addresses = await db.execute(
                    select(UserAddress)
                    .where(UserAddress.user_id == current_user.id)
                    .where(UserAddress.id != address_id)
                )
                for addr in other_addresses.scalars().all():
                    addr.is_default = False
            address.is_default = address_data.is_default
        
        await db.commit()
        await db.refresh(address)
        
        return {
            "code": 200,
            "message": "地址更新成功",
            "data": UserAddressResponse.model_validate(address)
        }
    except HTTPException:
        raise
    except Exception as e:
        await db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail={
                "code": 500,
                "message": "更新地址失败",
                "error": str(e)
            }
        )


@router.delete("/addresses/{address_id}", response_model=dict)
async def delete_address(
    address_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """
    删除收货地址（仅允许删除自己的地址）
    """
    try:
        from app.models.restaurant import UserAddress
        from sqlalchemy import select
        
        result = await db.execute(
            select(UserAddress)
            .where(UserAddress.id == address_id)
            .where(UserAddress.user_id == current_user.id)
        )
        address = result.scalars().first()
        
        if not address:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="地址不存在"
            )
        
        await db.delete(address)
        await db.commit()
        
        return {
            "code": 200,
            "message": "地址删除成功"
        }
    except HTTPException:
        raise
    except Exception as e:
        await db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail={
                "code": 500,
                "message": "删除地址失败",
                "error": str(e)
            }
        )


@router.post("/addresses/{address_id}/set-default", response_model=dict)
async def set_default_address(
    address_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """
    设置默认地址
    """
    try:
        from app.models.restaurant import UserAddress
        from sqlalchemy import select
        
        # 获取要设置为默认的地址
        result = await db.execute(
            select(UserAddress)
            .where(UserAddress.id == address_id)
            .where(UserAddress.user_id == current_user.id)
        )
        address = result.scalars().first()
        
        if not address:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="地址不存在"
            )
        
        # 将所有地址的默认标记取消
        other_addresses = await db.execute(
            select(UserAddress).where(UserAddress.user_id == current_user.id)
        )
        for addr in other_addresses.scalars().all():
            addr.is_default = False
        
        # 设置当前地址为默认
        address.is_default = True
        
        await db.commit()
        await db.refresh(address)
        
        return {
            "code": 200,
            "message": "设置默认地址成功",
            "data": UserAddressResponse.model_validate(address)
        }
    except HTTPException:
        raise
    except Exception as e:
        await db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail={
                "code": 500,
                "message": "设置默认地址失败",
                "error": str(e)
            }
        )


@router.post("/addresses/{address_id}/set-last-used", response_model=dict)
async def set_last_used_address(
    address_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """
    设置上次使用地址
    """
    try:
        from app.models.restaurant import UserAddress
        from sqlalchemy import select
        
        # 获取要设置为上次使用的地址
        result = await db.execute(
            select(UserAddress)
            .where(UserAddress.id == address_id)
            .where(UserAddress.user_id == current_user.id)
        )
        address = result.scalars().first()
        
        if not address:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="地址不存在"
            )
        
        # 将所有地址的上次使用标记取消
        other_addresses = await db.execute(
            select(UserAddress).where(UserAddress.user_id == current_user.id)
        )
        for addr in other_addresses.scalars().all():
            addr.is_last_used = False
        
        # 设置当前地址为上次使用
        address.is_last_used = True
        
        await db.commit()
        await db.refresh(address)
        
        return {
            "code": 200,
            "message": "设置上次使用地址成功",
            "data": UserAddressResponse.model_validate(address)
        }
    except HTTPException:
        raise
    except Exception as e:
        await db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail={
                "code": 500,
                "message": "设置上次使用地址失败",
                "error": str(e)
            }
        )


# WebSocket端点

@router.websocket("/ws/restaurant")
async def websocket_endpoint(
    websocket: WebSocket
):
    """
    餐厅管理WebSocket端点
    用于实时推送订单状态更新、库存预警等信息
    """
    # 接受连接
    await connection_manager.connect(websocket, "restaurant_orders")
    
    try:
        while True:
            # 接收消息
            data = await websocket.receive_text()
            # 这里可以处理客户端发送的消息
            # 目前主要用于保持连接
    except WebSocketDisconnect:
        # 断开连接
        connection_manager.disconnect(websocket, "restaurant_orders")

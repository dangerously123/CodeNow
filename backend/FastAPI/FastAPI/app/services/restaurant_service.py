from typing import List, Optional, Dict, Any, Tuple
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, insert, update, delete, func, or_
from datetime import datetime, timedelta
import uuid

from app.models.restaurant import (
    DishCategory, Dish, RestaurantOrder, OrderItem, Inventory, 
    PriceHistory, DishStatus, OrderStatus
)
from app.schemas.restaurant import (
    DishCategoryCreate, DishCategoryUpdate, DishCreate, DishUpdate, 
    RestaurantOrderCreate, RestaurantOrderUpdate, InventoryCreate, 
    InventoryUpdate, SalesStats, DishSales, DailyStats
)


class RestaurantService:
    """餐厅管理服务"""

    @staticmethod
    async def create_dish_category(
        db: AsyncSession, 
        category_data: DishCategoryCreate
    ) -> DishCategory:
        """创建菜品分类"""
        db_category = DishCategory(**category_data.model_dump())
        db.add(db_category)
        await db.commit()
        await db.refresh(db_category)
        return db_category

    @staticmethod
    async def get_dish_categories(
        db: AsyncSession, 
        page: int = 1,
        page_size: int = 10,
        parent_id: Optional[int] = None
    ) -> tuple:
        """获取菜品分类列表"""
        # 计算偏移量
        skip = (page - 1) * page_size
        limit = page_size
        
        # 构建查询
        query = select(DishCategory).order_by(DishCategory.sort_order, DishCategory.id)
        if parent_id is not None:
            query = query.where(DishCategory.parent_id == parent_id)
        
        # 计算总记录数
        count_query = select(func.count(DishCategory.id)).select_from(query.subquery())
        count_result = await db.execute(count_query)
        total = count_result.scalar() or 0
        
        # 应用分页并执行查询
        query = query.offset(skip).limit(limit)
        result = await db.execute(query)
        categories = result.scalars().all()
        
        return categories, total

    @staticmethod
    async def update_dish_category(
        db: AsyncSession, 
        category_id: int, 
        category_update: DishCategoryUpdate
    ) -> Optional[DishCategory]:
        """更新菜品分类"""
        db_category = await db.get(DishCategory, category_id)
        if not db_category:
            return None
        
        update_data = category_update.model_dump(exclude_unset=True)
        for field, value in update_data.items():
            setattr(db_category, field, value)
        
        await db.commit()
        await db.refresh(db_category)
        return db_category

    @staticmethod
    async def delete_dish_category(
        db: AsyncSession, 
        category_id: int
    ) -> bool:
        """删除菜品分类"""
        db_category = await db.get(DishCategory, category_id)
        if not db_category:
            return False
        
        await db.delete(db_category)
        await db.commit()
        return True

    @staticmethod
    async def create_dish(
        db: AsyncSession, 
        dish_data: DishCreate
    ) -> Dish:
        """创建菜品"""
        db_dish = Dish(**dish_data.model_dump())
        db.add(db_dish)
        await db.commit()
        await db.refresh(db_dish)
        return db_dish

    @staticmethod
    async def get_dishes(
        db: AsyncSession, 
        page: int = 1,
        page_size: int = 10,
        category_id: Optional[int] = None,
        keyword: Optional[str] = None
    ) -> tuple:
        """获取菜品列表"""
        from sqlalchemy import or_
        
        # 计算偏移量
        skip = (page - 1) * page_size
        limit = page_size
        
        # 构建查询
        query = select(Dish)
        
        # 应用筛选条件
        if category_id is not None:
            query = query.where(Dish.category_id == category_id)
        if keyword:
            query = query.where(
                or_(
                    Dish.name.ilike(f"%{keyword}%"),
                    Dish.description.ilike(f"%{keyword}%")
                )
            )
        
        # 计算总记录数
        count_query = select(func.count(Dish.id)).select_from(query.subquery())
        count_result = await db.execute(count_query)
        total = count_result.scalar() or 0
        
        # 应用分页并执行查询
        query = query.offset(skip).limit(limit)
        result = await db.execute(query)
        dishes = result.scalars().all()
        
        return dishes, total

    @staticmethod
    async def get_dish(db: AsyncSession, dish_id: int) -> Optional[Dish]:
        """获取菜品详情"""
        return await db.get(Dish, dish_id)

    @staticmethod
    async def update_dish(
        db: AsyncSession, 
        dish_id: int, 
        dish_update: DishUpdate,
        operator_id: int
    ) -> Optional[Dish]:
        """更新菜品"""
        db_dish = await db.get(Dish, dish_id)
        if not db_dish:
            return None
        
        update_data = dish_update.model_dump(exclude_unset=True)
        
        # 如果价格发生变化，记录价格历史
        if 'price' in update_data and update_data['price'] != db_dish.price:
            price_history = PriceHistory(
                dish_id=dish_id,
                old_price=db_dish.price,
                new_price=update_data['price'],
                operator_id=operator_id
            )
            db.add(price_history)
        
        for field, value in update_data.items():
            setattr(db_dish, field, value)
        
        await db.commit()
        await db.refresh(db_dish)
        return db_dish

    @staticmethod
    async def delete_dish(db: AsyncSession, dish_id: int) -> bool:
        """删除菜品"""
        db_dish = await db.get(Dish, dish_id)
        if not db_dish:
            return False
        
        await db.delete(db_dish)
        await db.commit()
        return True

    @staticmethod
    async def create_order(
        db: AsyncSession, 
        order_data: RestaurantOrderCreate,
        user_id: int
    ) -> RestaurantOrder:
        """创建订单"""
        # 生成订单号
        order_no = f"ORD{datetime.now().strftime('%Y%m%d%H%M%S')}{uuid.uuid4().hex[:8].upper()}"
        
        # 计算总价
        total_price = sum(item.price * item.quantity for item in order_data.items)
        
        # 创建订单
        db_order = RestaurantOrder(
            order_no=order_no,
            user_id=user_id,
            total_price=total_price,
            status=OrderStatus.PENDING,
            address=order_data.address,
            remark=order_data.remark
        )
        db.add(db_order)
        await db.flush()  # 获取订单ID
        
        # 创建订单明细
        for item in order_data.items:
            db_order_item = OrderItem(
                order_id=db_order.id,
                dish_id=item.dish_id,
                quantity=item.quantity,
                price=item.price,
                specification=item.specification
            )
            db.add(db_order_item)
        
        await db.commit()
        await db.refresh(db_order)
        return db_order

    @staticmethod
    async def get_orders(
        db: AsyncSession, 
        status: Optional[OrderStatus] = None,
        user_id: Optional[int] = None,
        skip: int = 0,
        limit: int = 100
    ) -> List[Dict[str, Any]]:
        """获取订单列表（包含订单明细）"""
        query = select(RestaurantOrder).order_by(RestaurantOrder.created_at.desc()).offset(skip).limit(limit)
        
        if status is not None:
            query = query.where(RestaurantOrder.status == status)
        if user_id is not None:
            query = query.where(RestaurantOrder.user_id == user_id)
        
        result = await db.execute(query)
        orders = result.scalars().all()
        
        # 为每个订单获取订单明细
        orders_with_items = []
        for order in orders:
            order_dict = {
                "id": order.id,
                "order_no": order.order_no,
                "user_id": order.user_id,
                "total_price": order.total_price,
                "status": order.status.value if order.status else None,
                "address": order.address,
                "remark": order.remark,
                "created_at": order.created_at,
                "updated_at": order.updated_at,
                "items": []
            }
            
            # 查询订单明细
            order_items_query = select(OrderItem).where(OrderItem.order_id == order.id)
            order_items_result = await db.execute(order_items_query)
            order_items = order_items_result.scalars().all()
            
            for item in order_items:
                order_dict["items"].append({
                    "id": item.id,
                    "order_id": item.order_id,
                    "dish_id": item.dish_id,
                    "quantity": item.quantity,
                    "price": item.price,
                    "specification": item.specification,
                    "created_at": item.created_at
                })
            
            orders_with_items.append(order_dict)
        
        return orders_with_items

    @staticmethod
    async def get_order(db: AsyncSession, order_id: int, user_id: int = None, user_role: str = None) -> Optional[Dict[str, Any]]:
        """获取订单详情（包含订单明细）"""
        # 先尝试按ID查找
        db_order = await db.get(RestaurantOrder, order_id)
        
        # 如果没找到，尝试按订单号查找
        if not db_order:
            result = await db.execute(select(RestaurantOrder).where(RestaurantOrder.order_no == str(order_id)))
            db_order = result.scalar_one_or_none()
        
        if not db_order:
            return None
        
        # 权限检查：普通用户只能查看自己的订单
        if user_role not in ['admin', 'manager', 'kitchen', 'venue_staff'] and db_order.user_id != user_id:
            return None
        
        # 查询订单明细
        order_items_query = select(OrderItem).where(OrderItem.order_id == db_order.id)
        order_items_result = await db.execute(order_items_query)
        order_items = order_items_result.scalars().all()
        
        # 查询菜品信息
        dish_ids = {item.dish_id for item in order_items}
        dishes = {}
        if dish_ids:
            dish_query = select(Dish).where(Dish.id.in_(dish_ids))
            dish_result = await db.execute(dish_query)
            for dish in dish_result.scalars().all():
                dishes[dish.id] = {
                    "name": dish.name,
                    "image": dish.image,
                    "price": dish.price
                }
        
        # 查询用户信息
        from app.models.user import User
        user = await db.get(User, db_order.user_id)
        user_info = {
            "id": user.id,
            "nickname": user.nickname or user.username,
            "phone": user.phone
        } if user else {}
        
        # 构建订单详情
        order_dict = {
            "id": db_order.id,
            "order_no": db_order.order_no,
            "user_id": db_order.user_id,
            "total_price": db_order.total_price,
            "status": db_order.status.value if db_order.status else None,
            "address": db_order.address,
            "remark": db_order.remark,
            "created_at": db_order.created_at,
            "updated_at": db_order.updated_at,
            "user_info": user_info,
            "items": []
        }
        
        for item in order_items:
            dish_info = dishes.get(item.dish_id, {})
            order_dict["items"].append({
                "id": item.id,
                "order_id": item.order_id,
                "dish_id": item.dish_id,
                "name": dish_info.get("name", f"菜品{item['dish_id']}"),
                "image": dish_info.get("image"),
                "quantity": item.quantity,
                "price": item.price,
                "specification": item.specification,
                "created_at": item.created_at
            })
        
        return order_dict

    @staticmethod
    async def update_order_status(
        db: AsyncSession, 
        order_id: int, 
        status: OrderStatus
    ) -> Optional[RestaurantOrder]:
        """更新订单状态"""
        db_order = await db.get(RestaurantOrder, order_id)
        if not db_order:
            return None
        
        # 如果订单状态更新为已完成，更新菜品销量
        if status == OrderStatus.COMPLETED:
            # 获取订单明细
            order_items_query = select(OrderItem).where(OrderItem.order_id == order_id)
            order_items_result = await db.execute(order_items_query)
            order_items = order_items_result.scalars().all()
            
            # 更新每个菜品的销量
            for item in order_items:
                await db.execute(
                    update(Dish)
                    .where(Dish.id == item.dish_id)
                    .values(sales=Dish.sales + item.quantity)
                )
        
        db_order.status = status
        await db.commit()
        await db.refresh(db_order)
        return db_order

    @staticmethod
    async def delete_order(db: AsyncSession, order_id: int) -> bool:
        """删除订单"""
        db_order = await db.get(RestaurantOrder, order_id)
        if not db_order:
            return False
        
        # 先删除订单明细
        await db.execute(delete(OrderItem).where(OrderItem.order_id == order_id))
        # 再删除订单
        await db.delete(db_order)
        await db.commit()
        return True

    @staticmethod
    async def create_inventory(
        db: AsyncSession, 
        inventory_data: InventoryCreate
    ) -> Inventory:
        """创建库存"""
        db_inventory = Inventory(**inventory_data.model_dump())
        db.add(db_inventory)
        await db.commit()
        await db.refresh(db_inventory)
        return db_inventory

    @staticmethod
    async def get_inventory(
        db: AsyncSession, 
        page: int = 1,
        page_size: int = 10,
        keyword: Optional[str] = None
    ) -> Tuple[List[Inventory], int]:
        """获取库存列表"""
        query = select(Inventory)
        if keyword:
            query = query.filter(
                or_(
                    Inventory.item_name.contains(keyword),
                    Inventory.supplier.contains(keyword)
                )
            )
        total_result = await db.execute(select(func.count()).select_from(query.subquery()))
        total = total_result.scalar_one()
        skip = (page - 1) * page_size
        query = query.offset(skip).limit(page_size)
        result = await db.execute(query)
        return result.scalars().all(), total

    @staticmethod
    async def update_inventory(
        db: AsyncSession, 
        inventory_id: int, 
        inventory_update: InventoryUpdate
    ) -> Optional[Inventory]:
        """更新库存"""
        db_inventory = await db.get(Inventory, inventory_id)
        if not db_inventory:
            return None
        
        update_data = inventory_update.model_dump(exclude_unset=True)
        for field, value in update_data.items():
            setattr(db_inventory, field, value)
        
        await db.commit()
        await db.refresh(db_inventory)
        return db_inventory

    @staticmethod
    async def get_sales_stats(
        db: AsyncSession, 
        start_date: Optional[datetime] = None,
        end_date: Optional[datetime] = None
    ) -> SalesStats:
        """获取销售统计"""
        if not end_date:
            end_date = datetime.now()
        if not start_date:
            start_date = end_date - timedelta(days=30)
        
        # 总销量和总收入
        sales_query = select(
            func.sum(OrderItem.quantity).label('total_sales'),
            func.sum(OrderItem.quantity * OrderItem.price).label('total_revenue'),
            func.count(RestaurantOrder.id).label('total_orders')
        ).join(
            RestaurantOrder, OrderItem.order_id == RestaurantOrder.id
        ).where(
            RestaurantOrder.created_at >= start_date,
            RestaurantOrder.created_at <= end_date
        )
        
        result = await db.execute(sales_query)
        sales_data = result.first()
        
        total_sales = sales_data.total_sales or 0
        total_revenue = sales_data.total_revenue or 0
        total_orders = sales_data.total_orders or 0
        average_order = total_revenue / total_orders if total_orders > 0 else 0
        
        # 订单完成率
        from sqlalchemy import case
        completion_query = select(
            func.count(RestaurantOrder.id).label('total'),
            func.count(
                case(
                    (RestaurantOrder.status == OrderStatus.COMPLETED, 1),
                    else_=None
                )
            ).label('completed')
        ).where(
            RestaurantOrder.created_at >= start_date,
            RestaurantOrder.created_at <= end_date
        )
        
        completion_result = await db.execute(completion_query)
        completion_data = completion_result.first()
        
        total = completion_data.total or 0
        completed = completion_data.completed or 0
        order_completion_rate = (completed / total * 100) if total > 0 else 0
        
        return SalesStats(
            total_sales=total_sales,
            total_revenue=total_revenue,
            average_order=average_order,
            order_completion_rate=order_completion_rate
        )

    @staticmethod
    async def get_hot_dishes(
        db: AsyncSession, 
        limit: int = 10
    ) -> List[DishSales]:
        """获取热门菜品"""
        query = select(
            Dish.id,
            Dish.name,
            func.sum(OrderItem.quantity).label('sales'),
            func.sum(OrderItem.quantity * OrderItem.price).label('revenue')
        ).join(
            OrderItem, Dish.id == OrderItem.dish_id
        ).join(
            RestaurantOrder, OrderItem.order_id == RestaurantOrder.id
        ).where(
            RestaurantOrder.status == OrderStatus.COMPLETED
        ).group_by(
            Dish.id, Dish.name
        ).order_by(
            func.sum(OrderItem.quantity).desc()
        ).limit(limit)
        
        result = await db.execute(query)
        dishes = result.all()
        
        return [
            DishSales(
                dish_id=dish.id,
                dish_name=dish.name,
                sales=dish.sales or 0,
                revenue=dish.revenue or 0
            )
            for dish in dishes
        ]

    @staticmethod
    async def get_daily_stats(
        db: AsyncSession, 
        days: int = 7
    ) -> List[DailyStats]:
        """获取每日统计"""
        end_date = datetime.now()
        start_date = end_date - timedelta(days=days - 1)
        
        # 这里使用原生SQL实现日期分组
        from sqlalchemy import text
        query = text("""
            SELECT 
                DATE(created_at) as date,
                SUM(quantity) as sales,
                SUM(quantity * price) as revenue,
                COUNT(DISTINCT order_id) as orders
            FROM order_items
            JOIN restaurant_orders ON order_items.order_id = restaurant_orders.id
            WHERE restaurant_orders.created_at >= :start_date
              AND restaurant_orders.created_at <= :end_date
            GROUP BY DATE(created_at)
            ORDER BY date
        """)
        
        result = await db.execute(query, {
            'start_date': start_date,
            'end_date': end_date
        })
        stats = result.all()
        
        return [
            DailyStats(
                date=stat.date.strftime('%Y-%m-%d'),
                sales=stat.sales or 0,
                revenue=stat.revenue or 0,
                orders=stat.orders or 0
            )
            for stat in stats
        ]

    @staticmethod
    async def get_today_overview(
        db: AsyncSession
    ) -> Dict[str, Any]:
        """获取今日概况"""
        today = datetime.now().date()
        start_of_day = datetime.combine(today, datetime.min.time())
        end_of_day = datetime.combine(today, datetime.max.time())
        
        # 今日订单数
        today_orders_query = select(
            func.count(RestaurantOrder.id)
        ).where(
            RestaurantOrder.created_at >= start_of_day,
            RestaurantOrder.created_at <= end_of_day
        )
        today_orders_result = await db.execute(today_orders_query)
        today_orders = today_orders_result.scalar() or 0
        
        # 今日营收
        today_revenue_query = select(
            func.sum(OrderItem.quantity * OrderItem.price)
        ).join(
            RestaurantOrder, OrderItem.order_id == RestaurantOrder.id
        ).where(
            RestaurantOrder.created_at >= start_of_day,
            RestaurantOrder.created_at <= end_of_day
        )
        today_revenue_result = await db.execute(today_revenue_query)
        today_revenue = today_revenue_result.scalar() or 0
        
        # 待处理订单数
        pending_orders_query = select(
            func.count(RestaurantOrder.id)
        ).where(
            RestaurantOrder.status.in_([OrderStatus.PENDING, OrderStatus.ACCEPTED, OrderStatus.PREPARING, OrderStatus.DELIVERING])
        )
        pending_orders_result = await db.execute(pending_orders_query)
        pending_orders = pending_orders_result.scalar() or 0
        
        return {
            "today_orders": today_orders,
            "today_revenue": round(float(today_revenue), 2),
            "pending_orders": pending_orders
        }

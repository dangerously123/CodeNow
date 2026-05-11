from pydantic import BaseModel, Field
from datetime import datetime
from typing import List, Optional, Dict, Any
from enum import Enum


class DishStatus(str, Enum):
    PUBLISHED = "PUBLISHED"
    UNPUBLISHED = "UNPUBLISHED"


class OrderStatus(str, Enum):
    PENDING = "PENDING"
    ACCEPTED = "ACCEPTED"
    PREPARING = "PREPARING"
    DELIVERING = "DELIVERING"
    COMPLETED = "COMPLETED"
    CANCELLED = "CANCELLED"


# 菜品分类相关
try:
    from app.models.restaurant import DishCategory
    class DishCategoryBase(BaseModel):
        name: str
        parent_id: Optional[int] = None
        level: int = 1
        sort_order: int = 0

    class DishCategoryCreate(DishCategoryBase):
        pass

    class DishCategoryUpdate(BaseModel):
        name: Optional[str] = None
        parent_id: Optional[int] = None
        level: Optional[int] = None
        sort_order: Optional[int] = None

    class DishCategoryInDB(DishCategoryBase):
        id: int
        created_at: datetime
        updated_at: Optional[datetime] = None

        class Config:
            from_attributes = True

except ImportError:
    # 避免循环导入
    pass


# 菜品相关
try:
    from app.models.restaurant import Dish
    class DishBase(BaseModel):
        name: str
        description: Optional[str] = None
        price: float
        category_id: int
        status: DishStatus = DishStatus.PUBLISHED
        image: Optional[str] = None
        images: Optional[List[str]] = None
        stock: int = 0
        specifications: Optional[List[Dict[str, Any]]] = None

    class DishCreate(DishBase):
        pass

    class DishUpdate(BaseModel):
        name: Optional[str] = None
        description: Optional[str] = None
        price: Optional[float] = None
        category_id: Optional[int] = None
        status: Optional[DishStatus] = None
        image: Optional[str] = None
        images: Optional[List[str]] = None
        stock: Optional[int] = None
        specifications: Optional[List[Dict[str, Any]]] = None

    class DishInDB(DishBase):
        id: int
        sales: int
        created_at: datetime
        updated_at: Optional[datetime] = None

        class Config:
            from_attributes = True

except ImportError:
    # 避免循环导入
    pass


# 订单相关
try:
    from app.models.restaurant import RestaurantOrder, OrderItem
    class OrderItemBase(BaseModel):
        dish_id: int
        quantity: int
        price: float
        specification: Optional[Dict[str, Any]] = None

    class OrderItemCreate(OrderItemBase):
        pass

    class OrderItemInDB(OrderItemBase):
        id: int
        order_id: int
        created_at: datetime

        class Config:
            from_attributes = True

    class RestaurantOrderBase(BaseModel):
        order_no: str
        user_id: int
        total_price: float
        status: OrderStatus = OrderStatus.PENDING
        address: str
        remark: Optional[str] = None

    class RestaurantOrderCreate(BaseModel):
        address: str
        remark: Optional[str] = None
        items: List[OrderItemCreate]

    class RestaurantOrderUpdate(BaseModel):
        status: Optional[OrderStatus] = None
        remark: Optional[str] = None

    class RestaurantOrderInDB(RestaurantOrderBase):
        id: int
        created_at: datetime
        updated_at: Optional[datetime] = None
        items: List[OrderItemInDB] = []

        class Config:
            from_attributes = True

except ImportError:
    # 避免循环导入
    pass


# 库存相关
try:
    from app.models.restaurant import Inventory
    class InventoryBase(BaseModel):
        name: str
        stock: int
        unit: str
        warning_threshold: int = 10

    class InventoryCreate(InventoryBase):
        pass

    class InventoryUpdate(BaseModel):
        name: Optional[str] = None
        stock: Optional[int] = None
        unit: Optional[str] = None
        warning_threshold: Optional[int] = None

    class InventoryInDB(InventoryBase):
        id: int
        created_at: datetime
        updated_at: Optional[datetime] = None

        class Config:
            from_attributes = True

except ImportError:
    # 避免循环导入
    pass


# 价格历史相关
try:
    from app.models.restaurant import PriceHistory
    class PriceHistoryBase(BaseModel):
        dish_id: int
        old_price: float
        new_price: float
        operator_id: int

    class PriceHistoryInDB(PriceHistoryBase):
        id: int
        created_at: datetime

        class Config:
            from_attributes = True

except ImportError:
    # 避免循环导入
    pass


# 用户地址相关
try:
    from app.models.restaurant import UserAddress
    class UserAddressBase(BaseModel):
        name: str
        phone: str
        gateway: Optional[str] = None
        detail: str
        is_default: bool = False

    class UserAddressCreate(UserAddressBase):
        pass

    class UserAddressUpdate(BaseModel):
        name: Optional[str] = None
        phone: Optional[str] = None
        gateway: Optional[str] = None
        detail: Optional[str] = None
        is_default: Optional[bool] = None

    class UserAddressInDB(UserAddressBase):
        id: int
        user_id: int
        is_last_used: bool = False
        created_at: datetime
        updated_at: Optional[datetime] = None

        class Config:
            from_attributes = True

except ImportError:
    # 避免循环导入
    pass


# 地址响应模型
class UserAddressResponse(UserAddressInDB):
    pass


# 统计相关
class SalesStats(BaseModel):
    total_sales: int
    total_revenue: float
    average_order: float
    order_completion_rate: float


class DishSales(BaseModel):
    dish_id: int
    dish_name: str
    sales: int
    revenue: float


class DailyStats(BaseModel):
    date: str
    sales: int
    revenue: float
    orders: int


# 响应模型
class DishCategoryResponse(DishCategoryInDB):
    pass


class DishResponse(DishInDB):
    pass


class OrderItemResponse(OrderItemInDB):
    name: Optional[str] = None
    image: Optional[str] = None


class UserInfo(BaseModel):
    id: int
    nickname: Optional[str] = None
    phone: Optional[str] = None


class OrderResponse(RestaurantOrderInDB):
    items: List[OrderItemResponse] = []
    user_info: Optional[UserInfo] = None


class InventoryResponse(InventoryInDB):
    pass


class SalesStatsResponse(BaseModel):
    stats: SalesStats
    top_dishes: List[DishSales]
    daily_stats: List[DailyStats]


class DishListResponse(BaseModel):
    items: List[DishResponse]
    total: int
    page: int
    page_size: int


class OrderListResponse(BaseModel):
    items: List[OrderResponse]
    total: int
    page: int
    page_size: int

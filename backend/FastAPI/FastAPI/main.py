from fastapi import FastAPI, Depends, WebSocket, WebSocketDisconnect, Response, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from contextlib import asynccontextmanager
import os
import json
from datetime import datetime, timezone, timedelta
from sqlalchemy.ext.asyncio import AsyncSession

from app.db.database import init_db, get_db
from app.core.config import settings
from app.api.v1 import auth, feedbacks, notifications, announcements, home, staff, manager, orders, db_health, users, roles, audit_logs, problem_feedbacks, reservations, restaurant, venue, upload, venue_types, venue_staff, port_switch, maintenance, food_safety, permission, statistics, entrances, data_backup
from app.core.websocket_manager import connection_manager
from app.api.deps import get_current_user
from app.models.user import User
# 导入所有模型，确保 Base.metadata 能感知到所有表
from app.models import (
    User,
    DishCategory,
    Dish,
    RestaurantOrder,
    OrderItem,
    Inventory,
    PriceHistory,
    UserAddress
)


@asynccontextmanager
async def lifespan(app: FastAPI):
    # 启动时初始化数据库
    await init_db()
    yield
    # 关闭时的清理操作


def custom_json_encoder(obj):
    if isinstance(obj, datetime):
        # 确保时间带有时区信息，如果没有则假设为UTC
        if obj.tzinfo is None:
            obj = obj.replace(tzinfo=timezone.utc)
        # 转换为北京时间（UTC+8）
        beijing_tz = timezone(timedelta(hours=8), "CST")
        beijing_time = obj.astimezone(beijing_tz)
        return beijing_time.strftime("%Y-%m-%d %H:%M:%S")
    raise TypeError(f"Object of type {obj.__class__.__name__} is not JSON serializable")

app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    lifespan=lifespan,
    json_encoders={
        datetime: custom_json_encoder
    }
)

# CORS配置
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 自定义中间件：处理OPTIONS预检请求
@app.middleware("http")
async def handle_options_request(request: Request, call_next):
    if request.method == "OPTIONS":
        response = Response(status_code=200)
        response.headers["Access-Control-Allow-Origin"] = "*"
        response.headers["Access-Control-Allow-Methods"] = "GET, POST, PUT, DELETE, OPTIONS, PATCH"
        response.headers["Access-Control-Allow-Headers"] = "Authorization, Content-Type, X-Requested-With, Accept, Origin"
        response.headers["Access-Control-Allow-Credentials"] = "true"
        response.headers["Access-Control-Max-Age"] = "3600"
        return response
    response = await call_next(request)
    return response


# 自定义中间件：确保JSON响应正确设置UTF-8编码
@app.middleware("http")
async def set_encoding_header(request, call_next):
    response = await call_next(request)
    # 只对JSON响应设置Content-Type，不覆盖静态文件的Content-Type
    content_type = response.headers.get("Content-Type", "")
    if content_type.startswith("application/json") or not content_type:
        response.headers["Content-Type"] = "application/json; charset=utf-8"
    return response



# 静态文件服务（上传的文件）
os.makedirs(settings.UPLOAD_DIR, exist_ok=True)

# 自定义静态文件服务，支持视频流传输
from fastapi.staticfiles import StaticFiles
from starlette.responses import FileResponse
from starlette.background import BackgroundTask
import mimetypes

class VideoStaticFiles(StaticFiles):
    async def get_response(self, path: str, scope):
        response = await super().get_response(path, scope)
        # 添加支持视频流的HTTP头（对所有响应类型都生效）
        response.headers["Accept-Ranges"] = "bytes"
        response.headers["Cache-Control"] = "public, max-age=31536000"
        # 设置正确的MIME类型
        content_type, _ = mimetypes.guess_type(path)
        if content_type:
            response.headers["Content-Type"] = content_type
        return response

app.mount("/uploads", VideoStaticFiles(directory=settings.UPLOAD_DIR), name="uploads")

# 注册路由
app.include_router(auth.router, prefix="/api/v1/auth", tags=["认证"])
app.include_router(feedbacks.router, prefix="/api/v1/feedbacks", tags=["问题反馈"])
app.include_router(problem_feedbacks.router, prefix="/api/v1/problem-feedbacks", tags=["问题反馈"])
app.include_router(notifications.router, prefix="/api/v1/notifications", tags=["消息通知"])
app.include_router(announcements.router, prefix="/api/v1/announcements", tags=["公告"])
app.include_router(food_safety.router, prefix="/api/v1/food-safety", tags=["食品安全"])
app.include_router(home.router, prefix="/api/v1", tags=["首页"])
app.include_router(orders.router, prefix="/api/v1/orders", tags=["工单管理"])
app.include_router(staff.router, prefix="/api/v1/staff", tags=["工作人员"])
app.include_router(manager.router, prefix="/api/v1/manager", tags=["主任/科长"])
app.include_router(users.router, prefix="/api/v1/users", tags=["用户管理"])
app.include_router(roles.router, prefix="/api/v1/roles", tags=["角色管理"])
app.include_router(audit_logs.router, prefix="/api/v1/audit-logs", tags=["操作日志"])
app.include_router(reservations.router, prefix="/api/v1/reservations", tags=["预约管理"])
app.include_router(restaurant.router, prefix="/api/v1/restaurant", tags=["餐厅管理"])
app.include_router(upload.router, prefix="/api/v1/upload", tags=["上传"])
app.include_router(venue.router, prefix="/api/v1/venue", tags=["场馆管理"])
app.include_router(venue_types.router, prefix="/api/v1", tags=["场景类型管理"])
app.include_router(venue_staff.router, prefix="/api/v1", tags=["场馆工作人员管理"])
app.include_router(port_switch.router, prefix="/api/v1/port-switch", tags=["端口切换日志"])
app.include_router(db_health.router, prefix="/api/v1", tags=["数据库健康检查"])
app.include_router(maintenance.router, prefix="/api/v1/maintenance", tags=["物业维修"])
app.include_router(permission.router, prefix="/api/v1/permission", tags=["权限管理"])
app.include_router(statistics.router, prefix="/api/v1/statistics", tags=["数据统计"])
app.include_router(entrances.router, prefix="/api/v1/entrances", tags=["入口管理"])
app.include_router(data_backup.router, prefix="/api/v1/backup", tags=["数据备份"])


@app.get("/")
async def root():
    return {
        "message": f"欢迎使用{settings.APP_NAME}",
        "version": settings.APP_VERSION,
        "docs": "/docs"
    }


@app.get("/health")
async def health_check():
    return {"status": "healthy"}


@app.get("/test-db")
async def test_database_connection(db: AsyncSession = Depends(get_db)):
    """
    测试数据库连接
    
    Args:
        db: 数据库会话
        
    Returns:
        dict: 测试结果
    """
    try:
        # 执行简单的SELECT查询以验证数据库连接
        from sqlalchemy import text
        result = await db.execute(text("SELECT 1 + 1 as result"))
        value = result.scalar()
        return {"status": "success", "result": value, "message": "Database connection test passed"}
    except Exception as e:
        return {"status": "error", "message": f"Database connection test failed: {str(e)}"}


# WebSocket路由
@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    """WebSocket端点"""
    # 从请求头获取token
    token = websocket.headers.get("Authorization")
    if not token:
        await websocket.close(code=1008, reason="Missing token")
        return
    
    # 验证token
    try:
        from app.core.security import decode_jwt_token
        token_data = decode_jwt_token(token.replace("Bearer ", ""))
        user_id = token_data.get("sub")
        if not user_id:
            await websocket.close(code=1008, reason="Invalid token")
            return
        
        # 连接WebSocket
        await connection_manager.connect(websocket, int(user_id))
        
        # 处理消息
        while True:
            data = await websocket.receive_json()
            # 这里可以处理客户端发送的消息
            print(f"收到消息: {data}")
    except Exception as e:
        print(f"WebSocket错误: {e}")
    finally:
        # 断开连接
        connection_manager.disconnect(websocket)





if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "main:app", 
        host="0.0.0.0", 
        port=6000, 
        reload=True
    )

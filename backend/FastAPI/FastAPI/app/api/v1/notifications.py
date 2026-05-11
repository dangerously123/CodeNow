from fastapi import APIRouter, WebSocket, WebSocketDisconnect, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List, Optional, Dict, Any
from app.core.websocket_manager import connection_manager
from app.db.database import get_db
from app.models.user import User
from app.core.security import decode_access_token
from fastapi import HTTPException, status
from app.services.notification_service import notification_service
from app.models.notification import NotificationType
from app.api.deps import get_current_user_optional

router = APIRouter(tags=["notifications"])


@router.websocket("/ws/notifications/{user_id}")
async def websocket_notification_endpoint(
    websocket: WebSocket,
    user_id: int,
    db: AsyncSession = Depends(get_db)
):
    """
    WebSocket通知端点
    路径: /ws/notifications/{user_id}
    功能: 为特定用户提供实时通知
    """
    # 验证用户身份
    try:
        # 从WebSocket查询参数获取token
        token = websocket.query_params.get("token")
        if not token:
            await websocket.close(code=1008, reason="Missing authentication token")
            return
        
        # 解码token并验证用户ID
        payload = decode_access_token(token)
        if not payload or payload.get("sub") != str(user_id):
            await websocket.close(code=1008, reason="Invalid authentication token")
            return
        
        # 验证用户是否存在
        user = await db.get(User, user_id)
        if not user:
            await websocket.close(code=1008, reason="User not found")
            return
            
    except Exception as e:
        await websocket.close(code=1008, reason="Authentication failed")
        return
    
    # 接受连接并添加到管理器
    await connection_manager.connect(websocket, user_id)
    
    try:
        while True:
            # 接收消息（用于保持连接和心跳）
            data = await websocket.receive_text()
            # 可以处理客户端发送的消息，如心跳响应
            if data == "ping":
                await websocket.send_json({"type": "pong", "timestamp": "2023-01-01T00:00:00"})
    except WebSocketDisconnect:
        # 断开连接
        connection_manager.disconnect(websocket)
    except Exception as e:
        # 其他异常
        connection_manager.disconnect(websocket)


@router.get("", response_model=List[Dict[str, Any]])
async def get_notifications(
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100),
    notification_type: Optional[NotificationType] = Query(None),
    unread_only: bool = Query(False),
    db: AsyncSession = Depends(get_db),
    current_user: Optional[User] = Depends(get_current_user_optional)
):
    """获取通知列表 - 未登录用户返回空列表"""
    if not current_user:
        return []
    
    user_id = current_user.id
    
    notifications = await notification_service.get_user_notifications(
        db=db,
        user_id=user_id,
        skip=skip,
        limit=limit,
        notification_type=notification_type,
        unread_only=unread_only
    )
    
    # 转换为响应格式
    result = []
    for notification in notifications:
        result.append({
            "id": notification.id,
            "type": notification.type.value,
            "title": notification.title,
            "content": notification.content,
            "status": notification.status.value,
            "created_at": notification.created_at,
            "business_type": notification.business_type,
            "business_id": notification.business_id
        })
    
    return result


@router.get("/unread-count", response_model=Dict[str, Any])
async def get_unread_count(
    db: AsyncSession = Depends(get_db),
    current_user: Optional[User] = Depends(get_current_user_optional)
):
    """获取未读通知数量 - 未登录用户返回0"""
    if not current_user:
        return {"total": 0, "by_type": {}}
    
    user_id = current_user.id
    
    result = await notification_service.get_unread_count(db=db, user_id=user_id)
    return result


@router.post("/mark-read")
async def mark_as_read(
    data: Dict[str, List[int]],
    db: AsyncSession = Depends(get_db),
    current_user: Optional[User] = Depends(get_current_user_optional)
):
    """标记通知为已读 - 未登录用户返回0"""
    if not current_user:
        return {"message": "已标记 0 条通知为已读"}
    
    user_id = current_user.id
    
    notification_ids = data.get("notification_ids", [])
    
    count = await notification_service.mark_as_read(
        db=db,
        user_id=user_id,
        notification_ids=notification_ids
    )
    
    return {"message": f"已标记 {count} 条通知为已读"}


@router.post("/test-push")
async def test_notification_push(
    user_id: int = Query(None, description="目标用户ID，不传则推送给所有在线用户"),
    message_type: str = Query("new_order", description="消息类型: new_order, order_created, reservation_created"),
    title: str = Query("测试通知", description="通知标题"),
    content: str = Query("这是一条测试通知", description="通知内容")
):
    """
    测试通知推送接口 - 用于测试WebSocket通知功能
    """
    import time
    
    # 构建通知消息
    message = {
        "type": message_type,
        "message": content,
        "timestamp": time.strftime("%Y-%m-%d %H:%M:%S"),
        "title": title
    }
    
    if message_type == "new_order":
        message["order_id"] = int(time.time())
        message["order_title"] = title
    elif message_type == "order_created":
        message["order_id"] = int(time.time())
    elif message_type == "reservation_created":
        message["reservation_id"] = int(time.time())
    
    if user_id:
        # 推送给指定用户
        await connection_manager.send_to_user(message, user_id)
        return {"message": f"通知已推送给用户 {user_id}", "data": message}
    else:
        # 广播给所有在线用户
        await connection_manager.broadcast(message)
        return {"message": "通知已广播给所有在线用户", "data": message}
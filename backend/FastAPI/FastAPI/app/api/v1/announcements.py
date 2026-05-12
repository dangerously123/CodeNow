from fastapi import APIRouter, Depends, HTTPException, status, Query, WebSocket, WebSocketDisconnect
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List, Optional, Dict, Any
from app.db.database import get_db
from app.api.deps import get_current_active_user, get_current_user_optional
from app.models.user import User, UserRole
from app.models.announcement import AnnouncementStatus
from app.schemas.announcement import (
    AnnouncementCreate, AnnouncementUpdate,
    AnnouncementResponse, AnnouncementListResponse,
    parse_images
)
from app.services.announcement_service import announcement_service
from app.utils.time_utils import utc_to_beijing_str
from app.core.websocket_manager import connection_manager

router = APIRouter()


@router.get("/latest", response_model=List[Dict[str, Any]])
async def get_latest_announcements(
    limit: int = Query(5, ge=1, le=20, description="获取数量"),
    latitude: Optional[float] = Query(None, description="用户纬度"),
    longitude: Optional[float] = Query(None, description="用户经度"),
    db: AsyncSession = Depends(get_db),
    current_user: Optional[User] = Depends(get_current_user_optional)
):
    """获取最新公告（首页用）- 所有用户都可以查看"""
    announcements = await announcement_service.get_published_announcements(
        db=db, skip=0, limit=limit
    )
    
    result = []
    for announcement in announcements:
        published_at_str = utc_to_beijing_str(announcement.published_at)
        result.append({
            "id": announcement.id,
            "title": announcement.title,
            "summary": announcement.summary,
            "content": announcement.content,
            "images": parse_images(announcement.images),
            "is_top": announcement.is_top,
            "published_at": published_at_str,
            "author_name": announcement.author.nickname if announcement.author else "管理员"
        })
    return result


@router.get("", response_model=Dict[str, Any])
async def get_announcements(
    page: int = Query(1, ge=1),
    limit: int = Query(10, ge=1, le=50),
    latitude: Optional[float] = Query(None, description="用户纬度"),
    longitude: Optional[float] = Query(None, description="用户经度"),
    db: AsyncSession = Depends(get_db),
    current_user: Optional[User] = Depends(get_current_user_optional)
):
    """获取公告列表 - 所有用户都可以查看"""
    skip = (page - 1) * limit
    announcements = await announcement_service.get_published_announcements(
        db=db, skip=skip, limit=limit
    )
    total = await announcement_service.get_published_announcement_count(db)
    
    items = []
    for announcement in announcements:
        items.append({
            "id": announcement.id,
            "title": announcement.title,
            "summary": announcement.summary,
            "content": announcement.content,
            "images": parse_images(announcement.images),
            "is_top": announcement.is_top,
            "published_at": utc_to_beijing_str(announcement.published_at),
            "author_name": announcement.author.nickname if announcement.author else "管理员"
        })
    return {
        "items": items,
        "total": len(items)
    }


@router.get("/{announcement_id}", response_model=AnnouncementResponse)
async def get_announcement_detail(
    announcement_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: Optional[User] = Depends(get_current_user_optional)
):
    """获取公告详情 - 所有用户都可以查看"""
    announcement = await announcement_service.get_announcement_by_id(
        db, announcement_id
    )
    if not announcement or announcement.status != AnnouncementStatus.published:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="公告不存在"
        )
    
    response_data = AnnouncementResponse.model_validate(announcement)
    response_data.author_name = announcement.author.nickname if announcement.author else "管理员"
    return response_data


# ========== 管理员接口 ==========

@router.post("/admin", response_model=AnnouncementResponse)
async def create_announcement(
    announcement_data: AnnouncementCreate,
    db: AsyncSession = Depends(get_db)
):
    """创建公告（管理员用）"""
    # 移除认证依赖，使用默认用户ID
    author_id = 1  # 默认用户ID
    
    announcement = await announcement_service.create_announcement(
        db=db,
        author_id=author_id,
        announcement_data=announcement_data
    )
    
    # 获取作者信息
    from app.models.user import User
    from sqlalchemy import select
    
    result = await db.execute(select(User).where(User.id == author_id))
    author = result.scalar_one_or_none()
    
    response_data = AnnouncementResponse.model_validate(announcement)
    response_data.author_name = author.nickname if author else "管理员"
    return response_data


@router.get("/admin/all", response_model=Dict[str, Any])
async def get_all_announcements(
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100),
    status: Optional[AnnouncementStatus] = Query(None),
    keyword: Optional[str] = Query(None, description="关键词搜索"),
    db: AsyncSession = Depends(get_db)
):
    """获取所有公告（管理员用）"""
    # 移除认证依赖
    announcements = await announcement_service.get_all_announcements(
        db=db, skip=skip, limit=limit, status=status, keyword=keyword
    )
    
    total = await announcement_service.get_all_announcement_count(
        db=db, status=status, keyword=keyword
    )
    
    result = []
    for announcement in announcements:
        result.append({
            "id": announcement.id,
            "title": announcement.title,
            "summary": announcement.summary,
            "content": announcement.content,
            "images": parse_images(announcement.images),
            "is_top": announcement.is_top,
            "status": announcement.status.value if announcement.status else None,
            "created_at": utc_to_beijing_str(announcement.created_at),
            "updated_at": utc_to_beijing_str(announcement.updated_at),
            "published_at": utc_to_beijing_str(announcement.published_at)
        })
    return {
        "items": result,
        "total": total
    }


@router.get("/admin/{announcement_id}", response_model=AnnouncementResponse)
async def get_announcement_detail_for_admin(
    announcement_id: int,
    db: AsyncSession = Depends(get_db)
):
    """获取公告详情（管理员用，用于编辑）"""
    announcement = await announcement_service.get_announcement_by_id(
        db, announcement_id
    )
    if not announcement:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="公告不存在"
        )
    
    response_data = AnnouncementResponse.model_validate(announcement)
    response_data.author_name = announcement.author.nickname if announcement.author else "管理员"
    return response_data


@router.put("/admin/{announcement_id}", response_model=AnnouncementResponse)
async def update_announcement(
    announcement_id: int,
    update_data: AnnouncementUpdate,
    db: AsyncSession = Depends(get_db)
):
    """更新公告（管理员用）"""
    # 移除认证依赖
    announcement = await announcement_service.get_announcement_by_id(
        db, announcement_id
    )
    if not announcement:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="公告不存在"
        )
    
    updated = await announcement_service.update_announcement(
        db, announcement, update_data
    )
    
    response_data = AnnouncementResponse.model_validate(updated)
    response_data.author_name = updated.author.nickname if updated.author else None
    return response_data


@router.delete("/admin/{announcement_id}")
async def delete_announcement(
    announcement_id: int,
    db: AsyncSession = Depends(get_db)
):
    """删除公告（管理员用）"""
    # 移除认证依赖
    announcement = await announcement_service.get_announcement_by_id(
        db, announcement_id
    )
    if not announcement:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="公告不存在"
        )
    
    await announcement_service.delete_announcement(db, announcement)
    return {"message": "公告已删除"}


@router.websocket("/ws")
async def websocket_announcement_endpoint(
    websocket: WebSocket,
    user_id: int = Query(None)
):
    """
    公告实时推送WebSocket端点
    路径: /api/v1/announcements/ws?user_id={user_id}
    功能: 接收公告实时更新通知
    """
    # 接受连接（不强制认证，允许匿名连接）
    await websocket.accept()
    
    # 如果提供了user_id，注册到连接管理器
    if user_id:
        await connection_manager.connect(websocket, user_id)
    else:
        # 匿名连接，使用特殊标识
        await connection_manager.connect(websocket, 0)
    
    try:
        while True:
            # 保持连接，接收心跳消息
            data = await websocket.receive_text()
            if data == "ping":
                await websocket.send_json({"type": "pong", "timestamp": "2023-01-01T00:00:00"})
    except WebSocketDisconnect:
        # 断开连接
        if user_id:
            connection_manager.disconnect(websocket)
        else:
            connection_manager.disconnect(websocket)
    except Exception as e:
        # 其他异常
        if user_id:
            connection_manager.disconnect(websocket)
        else:
            connection_manager.disconnect(websocket)

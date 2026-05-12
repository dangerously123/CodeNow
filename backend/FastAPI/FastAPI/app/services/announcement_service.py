from typing import Optional, List
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, desc, update
from datetime import datetime, timezone
from app.models.announcement import Announcement, AnnouncementStatus
from app.schemas.announcement import AnnouncementCreate, AnnouncementUpdate
from app.models.user import User
from app.models.notification import NotificationType
from app.schemas.notification import NotificationCreate
from app.services.notification_service import notification_service
from app.core.websocket_manager import connection_manager


def images_list_to_string(images: Optional[List[str]]) -> Optional[str]:
    """将图片列表转换为逗号分隔的字符串"""
    if not images:
        return None
    return ",".join(images)


class AnnouncementService:
    """公告服务"""
    
    @staticmethod
    async def _send_announcement_notification(
        db: AsyncSession,
        announcement: Announcement
    ):
        """发送公告通知给所有活跃用户"""
        users_result = await db.execute(select(User.id).where(User.is_active == True))
        user_ids = [row[0] for row in users_result.all()]
        
        for user_id in user_ids:
            notification_data = NotificationCreate(
                user_id=user_id,
                type=NotificationType.system_notice,
                title="新公告发布",
                content=f"【{announcement.title}】\n{announcement.summary or announcement.content[:100]}...",
                business_type="announcement",
                business_id=announcement.id,
                extra_data={"announcement_id": announcement.id}
            )
            await notification_service.create_notification(db, notification_data)
    
    @staticmethod
    async def _broadcast_announcement_update(
        action: str,
        announcement_id: int,
        announcement_title: str,
        announcement_summary: str = None
    ):
        """向所有连接的客户端广播公告更新消息"""
        message = {
            "type": "announcement_update",
            "action": action,
            "announcement_id": announcement_id,
            "title": announcement_title,
            "summary": announcement_summary,
            "timestamp": datetime.now(timezone.utc).isoformat()
        }
        await connection_manager.broadcast(message)

    @staticmethod
    async def create_announcement(
        db: AsyncSession,
        author_id: int,
        announcement_data: AnnouncementCreate
    ) -> Announcement:
        """创建公告"""
        status = announcement_data.status if announcement_data.status else AnnouncementStatus.published
        now = datetime.now(timezone.utc)
        
        announcement = Announcement(
            title=announcement_data.title,
            content=announcement_data.content,
            summary=announcement_data.summary,
            images=images_list_to_string(announcement_data.images),
            author_id=author_id,
            is_top=announcement_data.is_top,
            status=status,
            published_at=now,
            created_at=now
        )
        db.add(announcement)
        await db.commit()
        await db.refresh(announcement)
        
        if status == AnnouncementStatus.published:
            await AnnouncementService._send_announcement_notification(db, announcement)
            await AnnouncementService._broadcast_announcement_update(
                action="created",
                announcement_id=announcement.id,
                announcement_title=announcement.title,
                announcement_summary=announcement.summary or announcement.content[:50] + "..."
            )
        
        return announcement
    
    @staticmethod
    async def get_announcement_by_id(
        db: AsyncSession,
        announcement_id: int
    ) -> Optional[Announcement]:
        """获取公告详情"""
        result = await db.execute(
            select(Announcement).where(Announcement.id == announcement_id)
        )
        return result.scalar_one_or_none()
    
    @staticmethod
    async def get_published_announcements(
        db: AsyncSession,
        skip: int = 0,
        limit: int = 10
    ) -> List[Announcement]:
        """获取已发布的公告列表"""
        query = select(Announcement).where(
            Announcement.status == AnnouncementStatus.published
        ).order_by(
            desc(Announcement.is_top),
            desc(Announcement.published_at)
        ).offset(skip).limit(limit)
        
        result = await db.execute(query)
        return result.scalars().all()
    
    @staticmethod
    async def get_published_announcement_count(
        db: AsyncSession
    ) -> int:
        """获取已发布的公告数量"""
        from sqlalchemy import func
        
        result = await db.execute(
            select(func.count(Announcement.id)).where(
                Announcement.status == AnnouncementStatus.published
            )
        )
        return result.scalar() or 0
    
    @staticmethod
    async def get_all_announcements(
        db: AsyncSession,
        skip: int = 0,
        limit: int = 20,
        status: Optional[AnnouncementStatus] = None,
        keyword: Optional[str] = None
    ) -> List[Announcement]:
        """获取所有公告（管理员用）"""
        query = select(Announcement)
        
        if status:
            query = query.where(Announcement.status == status)
        
        if keyword:
            query = query.where(
                Announcement.title.like(f"%{keyword}%") |
                Announcement.content.like(f"%{keyword}%")
            )
        
        query = query.order_by(
            desc(Announcement.is_top),
            desc(Announcement.created_at)
        ).offset(skip).limit(limit)
        
        result = await db.execute(query)
        return result.scalars().all()
    
    @staticmethod
    async def get_all_announcement_count(
        db: AsyncSession,
        status: Optional[AnnouncementStatus] = None,
        keyword: Optional[str] = None
    ) -> int:
        """获取所有公告数量（管理员用）"""
        from sqlalchemy import func
        
        query = select(func.count(Announcement.id))
        
        if status:
            query = query.where(Announcement.status == status)
        
        if keyword:
            query = query.where(
                Announcement.title.like(f"%{keyword}%") |
                Announcement.content.like(f"%{keyword}%")
            )
        
        result = await db.execute(query)
        return result.scalar() or 0
    
    @staticmethod
    async def update_announcement(
        db: AsyncSession,
        announcement: Announcement,
        update_data: AnnouncementUpdate
    ) -> Announcement:
        """更新公告"""
        old_status = announcement.status
        
        if update_data.title is not None:
            announcement.title = update_data.title
        if update_data.content is not None:
            announcement.content = update_data.content
        if update_data.summary is not None:
            announcement.summary = update_data.summary
        if update_data.images is not None:
            announcement.images = images_list_to_string(update_data.images)
        if update_data.is_top is not None:
            announcement.is_top = update_data.is_top
        if update_data.status is not None:
            announcement.status = update_data.status
            if update_data.status == AnnouncementStatus.published and announcement.published_at is None:
                announcement.published_at = datetime.now(timezone.utc)
        
        await db.commit()
        await db.refresh(announcement)
        
        if old_status != AnnouncementStatus.published and announcement.status == AnnouncementStatus.published:
            await AnnouncementService._send_announcement_notification(db, announcement)
        
        return announcement
    
    @staticmethod
    async def delete_announcement(
        db: AsyncSession,
        announcement: Announcement
    ) -> bool:
        """删除公告"""
        announcement_id = announcement.id
        announcement_title = announcement.title
        
        await db.delete(announcement)
        await db.commit()
        
        await AnnouncementService._broadcast_announcement_update(
            action="deleted",
            announcement_id=announcement_id,
            announcement_title=announcement_title
        )
        
        return True


announcement_service = AnnouncementService()

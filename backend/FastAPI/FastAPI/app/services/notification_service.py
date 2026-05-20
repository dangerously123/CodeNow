from typing import Optional, List, Dict, Any
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, update, func
from datetime import datetime
from app.models.notification import Notification, NotificationType, NotificationStatus
from app.schemas.notification import NotificationCreate


class NotificationService:
    """通知服务"""
    
    @staticmethod
    async def create_notification(
        db: AsyncSession,
        notification_data: NotificationCreate
    ) -> Notification:
        """创建通知"""
        notification = Notification(
            user_id=notification_data.user_id,
            type=notification_data.type,
            title=notification_data.title,
            content=notification_data.content,
            business_type=notification_data.business_type,
            business_id=notification_data.business_id,
            extra_data=notification_data.extra_data,
            status=NotificationStatus.unread
        )
        db.add(notification)
        await db.commit()
        await db.refresh(notification)
        return notification
    
    @staticmethod
    async def get_user_notifications(
        db: AsyncSession,
        user_id: int,
        skip: int = 0,
        limit: int = 20,
        notification_type: Optional[NotificationType] = None,
        unread_only: bool = False
    ) -> List[Notification]:
        """获取用户通知列表"""
        query = select(Notification).where(
            Notification.user_id == user_id,
            Notification.status != NotificationStatus.deleted
        )
        
        if notification_type:
            query = query.where(Notification.type == notification_type)
        
        if unread_only:
            query = query.where(Notification.status == NotificationStatus.unread)
        
        query = query.order_by(Notification.created_at.desc()).offset(skip).limit(limit)
        result = await db.execute(query)
        return result.scalars().all()
    
    @staticmethod
    async def get_user_notification_count(
        db: AsyncSession,
        user_id: int,
        unread_only: bool = False
    ) -> int:
        """获取用户通知数量"""
        query = select(func.count(Notification.id)).where(
            Notification.user_id == user_id,
            Notification.status != NotificationStatus.deleted
        )
        
        if unread_only:
            query = query.where(Notification.status == NotificationStatus.unread)
        
        result = await db.execute(query)
        return result.scalar() or 0
    
    @staticmethod
    async def get_notification_by_id(
        db: AsyncSession,
        notification_id: int,
        user_id: int
    ) -> Optional[Notification]:
        """获取通知详情"""
        result = await db.execute(
            select(Notification).where(
                Notification.id == notification_id,
                Notification.user_id == user_id,
                Notification.status != NotificationStatus.deleted
            )
        )
        return result.scalar_one_or_none()
    
    @staticmethod
    async def mark_as_read(
        db: AsyncSession,
        user_id: int,
        notification_ids: Optional[List[int]] = None
    ) -> int:
        """标记通知为已读"""
        query = update(Notification).where(
            Notification.user_id == user_id,
            Notification.status == NotificationStatus.unread
        )
        
        if notification_ids:
            query = query.where(Notification.id.in_(notification_ids))
        
        query = query.values(
            status=NotificationStatus.read,
            read_at=datetime.utcnow()
        )
        
        result = await db.execute(query)
        await db.commit()
        return result.rowcount
    
    @staticmethod
    async def get_unread_count(
        db: AsyncSession,
        user_id: int
    ) -> Dict[str, Any]:
        """获取未读通知数量"""
        # 总数
        total_result = await db.execute(
            select(func.count(Notification.id)).where(
                Notification.user_id == user_id,
                Notification.status == NotificationStatus.unread
            )
        )
        total = total_result.scalar()
        
        # 按类型统计
        by_type_result = await db.execute(
            select(Notification.type, func.count(Notification.id)).where(
                Notification.user_id == user_id,
                Notification.status == NotificationStatus.unread
            ).group_by(Notification.type)
        )
        by_type = {row[0].value: row[1] for row in by_type_result.all()}
        
        return {
            "total": total,
            "by_type": by_type
        }
    
    @staticmethod
    async def delete_notification(
        db: AsyncSession,
        notification_id: int,
        user_id: int
    ) -> bool:
        """删除通知（软删除）"""
        result = await db.execute(
            update(Notification).where(
                Notification.id == notification_id,
                Notification.user_id == user_id
            ).values(status=NotificationStatus.deleted)
        )
        await db.commit()
        return result.rowcount > 0
    
    @staticmethod
    async def delete_notifications_by_business(
        db: AsyncSession,
        business_type: str,
        business_id: int
    ) -> int:
        """
        根据业务类型和业务ID删除相关通知（软删除）
        用于工单完成后删除相关通知
        """
        result = await db.execute(
            update(Notification).where(
                Notification.business_type == business_type,
                Notification.business_id == business_id,
                Notification.status != NotificationStatus.deleted
            ).values(status=NotificationStatus.deleted)
        )
        await db.commit()
        return result.rowcount
    
    @staticmethod
    async def create_feedback_notification(
        db: AsyncSession,
        user_id: int,
        feedback_id: int,
        feedback_no: str,
        status: str
    ) -> Notification:
        """创建报修进度更新通知"""
        status_map = {
            "submitted": "已提交",
            "assigned": "已派单",
            "processing": "处理中",
            "pending_review": "待审核",
            "completed": "已完成",
            "rejected": "已驳回"
        }
        
        notification_data = NotificationCreate(
            user_id=user_id,
            type=NotificationType.feedback_update,
            title="报修进度更新",
            content=f"您的报修工单 {feedback_no} 状态已更新为：{status_map.get(status, status)}",
            business_type="feedback",
            business_id=feedback_id,
            extra_data={"feedback_no": feedback_no, "status": status}
        )
        
        notification = await NotificationService.create_notification(db, notification_data)
        return notification


notification_service = NotificationService()

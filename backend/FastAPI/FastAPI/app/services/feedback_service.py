from typing import Optional, List
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, update, desc
from datetime import datetime
import random
import string
import logging
from app.models.feedback import (
    Feedback, FeedbackMedia, FeedbackComment, FeedbackCategory,
    FeedbackType, FeedbackStatus, FeedbackPriority
)
from app.schemas.feedback import (
    FeedbackCreate, FeedbackUpdate, FeedbackStatusUpdate,
    FeedbackAssign, FeedbackReview, FeedbackCommentCreate
)
from app.services.notification_service import notification_service
from app.models.user import User, UserRole
from app.core.websocket_manager import connection_manager
from app.models.notification import Notification, NotificationType, NotificationStatus


class FeedbackService:
    """问题反馈服务"""
    
    @staticmethod
    def generate_feedback_no() -> str:
        """生成工单编号: BX + 年月日 + 4位随机数"""
        date_str = datetime.now().strftime("%Y%m%d")
        random_str = ''.join(random.choices(string.digits, k=4))
        return f"BX{date_str}{random_str}"
    
    @staticmethod
    async def create_feedback(
        db: AsyncSession,
        user_id: int,
        feedback_data: FeedbackCreate
    ) -> Feedback:
        """创建问题反馈（支持腾讯地图精确定位）"""
        location = feedback_data.location
        
        # 创建工单
        feedback = Feedback(
            feedback_no=FeedbackService.generate_feedback_no(),
            user_id=user_id,
            type=feedback_data.type,
            title=feedback_data.title,
            description=feedback_data.description,
            
            # 位置信息（基础坐标）
            latitude=location.latitude or None,
            longitude=location.longitude or None,
            
            # 腾讯地图坐标（GCJ-02）
            lat=location.lat or None,
            lng=location.lng or None,
            
            # 地址信息
            address=location.address or None,
            formatted_address=location.formatted_address or None,
            
            # 行政区划
            province=location.province or None,
            city=location.city or None,
            district=location.district or None,
            street=location.street or None,
            street_number=location.street_number or None,
            
            # POI信息
            poi_name=location.poi_name or None,
            poi_address=location.poi_address or None,
            poi_type=location.poi_type or None,
            
            # 室内定位
            building=location.building or None,
            unit=location.unit or None,
            room=location.room or None,
            floor=location.floor or None,
            
            # 公共区域
            is_public_area=location.is_public_area,
            public_area_name=location.public_area_name or None,
            
            # 定位精度
            accuracy=location.accuracy or None,
            location_type=location.location_type or None,
            
            # 腾讯地图ID
            adcode=location.adcode or None,
            poi_id=location.poi_id or None,
            
            # 联系信息
            contact_phone=feedback_data.contact.contact_phone or None,
            contact_name=feedback_data.contact.contact_name or None,
            
            # 补充信息
            location_remark=feedback_data.location_remark or None,
            household_number=feedback_data.household_number or None,
            
            # 物业维修专用字段
            repair_time=feedback_data.repair_time,
            entrance_info=feedback_data.entrance_info,
            is_maintenance=feedback_data.is_maintenance,
            
            # 状态
            status=FeedbackStatus.submitted,
            priority=FeedbackPriority.normal
        )
        
        db.add(feedback)
        await db.flush()  # 获取feedback.id
        
        # 添加媒体文件
        if feedback_data.media_files:
            for media_data in feedback_data.media_files:
                file_url = media_data.file_url
                
                if file_url and file_url.startswith('wxfile://'):
                    logging.warning(f"[FeedbackService] 检测到微信临时文件路径: {file_url}，将跳过保存")
                    continue
                
                if not file_url:
                    logging.warning(f"[FeedbackService] 媒体文件URL为空，跳过保存")
                    continue
                
                media = FeedbackMedia(
                    feedback_id=feedback.id,
                    media_type=media_data.media_type,
                    file_url=file_url,
                    thumbnail_url=media_data.thumbnail_url or None,
                    file_size=media_data.file_size or None,
                    duration=media_data.duration or None
                )
                db.add(media)
        
        await db.commit()
        await db.refresh(feedback)
        
        # 发送通知给管理员
        await FeedbackService._send_notification_to_admins(db, feedback)
        
        return feedback
    
    @staticmethod
    async def get_feedback_by_id(
        db: AsyncSession,
        feedback_id: int,
        user_id: Optional[int] = None
    ) -> Optional[Feedback]:
        """获取工单详情"""
        query = select(Feedback).where(Feedback.id == feedback_id)
        if user_id:
            query = query.where(Feedback.user_id == user_id)
        
        result = await db.execute(query)
        return result.scalar_one_or_none()
    
    @staticmethod
    async def get_user_feedbacks(
        db: AsyncSession,
        user_id: int,
        skip: int = 0,
        limit: int = 20,
        status: Optional[FeedbackStatus] = None
    ) -> List[Feedback]:
        """获取用户工单列表"""
        query = select(Feedback).where(Feedback.user_id == user_id)
        
        if status:
            query = query.where(Feedback.status == status)
        
        query = query.order_by(desc(Feedback.created_at)).offset(skip).limit(limit)
        result = await db.execute(query)
        return result.scalars().all()
    
    @staticmethod
    async def get_user_feedback_count(
        db: AsyncSession,
        user_id: int,
        status: Optional[FeedbackStatus] = None
    ) -> int:
        """获取用户工单数量"""
        from sqlalchemy import func
        
        query = select(func.count(Feedback.id)).where(Feedback.user_id == user_id)
        
        if status:
            query = query.where(Feedback.status == status)
        
        result = await db.execute(query)
        return result.scalar() or 0
    
    @staticmethod
    async def update_feedback(
        db: AsyncSession,
        feedback: Feedback,
        feedback_data: FeedbackUpdate
    ) -> Feedback:
        """更新工单信息"""
        if feedback_data.title:
            feedback.title = feedback_data.title
        if feedback_data.description:
            feedback.description = feedback_data.description
        
        await db.commit()
        await db.refresh(feedback)
        return feedback
    
    @staticmethod
    async def update_status(
        db: AsyncSession,
        feedback: Feedback,
        status_data: FeedbackStatusUpdate,
        operator_id: Optional[int] = None
    ) -> Feedback:
        """更新工单状态"""
        old_status = feedback.status
        feedback.status = status_data.status
        feedback.updated_at = datetime.utcnow()
        
        # 根据状态更新相关字段
        if status_data.status == FeedbackStatus.assigned:
            feedback.assigned_at = datetime.utcnow()
        elif status_data.status == FeedbackStatus.completed:
            feedback.completed_at = datetime.utcnow()
            if status_data.solution:
                feedback.solution = status_data.solution
        elif status_data.status == FeedbackStatus.processing:
            if status_data.solution:
                feedback.solution = status_data.solution
        elif status_data.status == FeedbackStatus.rejected:
            feedback.rejected_at = datetime.utcnow()
            if status_data.reason:
                feedback.rejected_reason = status_data.reason
        
        await db.commit()
        await db.refresh(feedback)
        
        # 发送状态变更通知
        if old_status != status_data.status:
            await notification_service.create_feedback_notification(
                db=db,
                user_id=feedback.user_id,
                feedback_id=feedback.id,
                feedback_no=feedback.feedback_no,
                status=status_data.status.value
            )
        
        # 工单完成时，删除相关通知（避免通知中心消息堆积）
        if status_data.status == FeedbackStatus.completed:
            await notification_service.delete_notifications_by_business(
                db=db,
                business_type="feedback",
                business_id=feedback.id
            )
        
        return feedback
    
    @staticmethod
    async def assign_feedback(
        db: AsyncSession,
        feedback: Feedback,
        assign_data: FeedbackAssign
    ) -> Feedback:
        """派单"""
        feedback.assignee_id = assign_data.assignee_id
        feedback.status = FeedbackStatus.assigned
        feedback.assigned_at = datetime.utcnow()
        
        await db.commit()
        await db.refresh(feedback)
        
        # 发送通知
        await notification_service.create_feedback_notification(
            db=db,
            user_id=feedback.user_id,
            feedback_id=feedback.id,
            feedback_no=feedback.feedback_no,
            status="assigned"
        )
        
        return feedback
    
    @staticmethod
    async def add_review(
        db: AsyncSession,
        feedback: Feedback,
        review_data: FeedbackReview
    ) -> Feedback:
        """添加评价"""
        feedback.rating = review_data.rating
        feedback.review = review_data.review
        feedback.reviewed_at = datetime.utcnow()
        
        await db.commit()
        await db.refresh(feedback)
        return feedback
    
    @staticmethod
    async def add_comment(
        db: AsyncSession,
        feedback_id: int,
        user_id: int,
        comment_data: FeedbackCommentCreate,
        comment_type: str = "user"
    ) -> FeedbackComment:
        """添加评论"""
        comment = FeedbackComment(
            feedback_id=feedback_id,
            user_id=user_id,
            content=comment_data.content,
            media_urls=comment_data.media_urls,
            comment_type=comment_type
        )
        db.add(comment)
        await db.commit()
        await db.refresh(comment)
        return comment
    
    @staticmethod
    async def get_comments(
        db: AsyncSession,
        feedback_id: int
    ) -> List[FeedbackComment]:
        """获取工单评论列表"""
        result = await db.execute(
            select(FeedbackComment)
            .where(FeedbackComment.feedback_id == feedback_id)
            .order_by(FeedbackComment.created_at)
        )
        return result.scalars().all()
    
    @staticmethod
    def get_timeline(feedback: Feedback) -> List[dict]:
        """获取工单时间轴（按业务流程）"""
        timeline = [
            {
                "status": "submitted",
                "title": "待派单",
                "description": "您的报修已提交，等待派单",
                "timestamp": feedback.created_at,
                "is_current": feedback.status == FeedbackStatus.submitted,
                "is_completed": True
            },
            {
                "status": "assigned",
                "title": "已派单/待接单",
                "description": "已安排维修人员，等待接单",
                "timestamp": feedback.assigned_at,
                "is_current": feedback.status == FeedbackStatus.assigned,
                "is_completed": feedback.status in [
                    FeedbackStatus.processing, FeedbackStatus.pending_review,
                    FeedbackStatus.completed, FeedbackStatus.rejected, FeedbackStatus.rework
                ] or feedback.assigned_at is not None
            },
            {
                "status": "processing",
                "title": "维修中",
                "description": "维修人员正在处理",
                "timestamp": feedback.updated_at if feedback.status >= FeedbackStatus.processing else None,
                "is_current": feedback.status == FeedbackStatus.processing,
                "is_completed": feedback.status in [
                    FeedbackStatus.pending_review, FeedbackStatus.completed, FeedbackStatus.rejected, FeedbackStatus.rework
                ]
            },
            {
                "status": "pending_review",
                "title": "待验收/待评价",
                "description": "维修完成，请确认验收",
                "timestamp": feedback.completed_at if feedback.status >= FeedbackStatus.pending_review else None,
                "is_current": feedback.status == FeedbackStatus.pending_review,
                "is_completed": feedback.status in [FeedbackStatus.completed, FeedbackStatus.rework]
            },
            {
                "status": "completed",
                "title": "已完成",
                "description": "工单已处理完成",
                "timestamp": feedback.completed_at if feedback.status >= FeedbackStatus.completed else None,
                "is_current": feedback.status == FeedbackStatus.completed,
                "is_completed": feedback.status == FeedbackStatus.completed
            }
        ]
        
        # 如果有重新返修记录，添加返修节点
        if feedback.status == FeedbackStatus.rework:
            timeline.append({
                "status": "rework",
                "title": "重新返修",
                "description": "用户不满意或驳回，重新维修",
                "timestamp": feedback.updated_at,
                "is_current": True,
                "is_completed": False
            })
        
        # 如果已驳回，添加驳回节点
        if feedback.status == FeedbackStatus.rejected:
            timeline.append({
                "status": "rejected",
                "title": "已驳回/挂起",
                "description": "无法修复或其他原因",
                "timestamp": feedback.updated_at,
                "is_current": True,
                "is_completed": False
            })
        
        return timeline
    
    @staticmethod
    async def get_feedbacks_by_assignee(
        db: AsyncSession,
        assignee_id: int,
        skip: int = 0,
        limit: int = 20,
        status: Optional[FeedbackStatus] = None
    ) -> List[Feedback]:
        """获取处理人员的工单列表"""
        query = select(Feedback).where(Feedback.assignee_id == assignee_id)
        
        if status:
            query = query.where(Feedback.status == status)
        
        query = query.order_by(desc(Feedback.created_at)).offset(skip).limit(limit)
        result = await db.execute(query)
        return result.scalars().all()
    
    @staticmethod
    async def get_all_feedbacks(
        db: AsyncSession,
        skip: int = 0,
        limit: int = 20,
        status: Optional[FeedbackStatus] = None,
        feedback_types: Optional[List[str]] = None
    ) -> List[Feedback]:
        """获取所有工单（管理员用）"""
        query = select(Feedback)
        
        if status:
            query = query.where(Feedback.status == status)
        if feedback_types:
            # 支持多个类型的过滤
            from sqlalchemy import or_
            type_conditions = [Feedback.type == ft for ft in feedback_types]
            query = query.where(or_(*type_conditions))
        
        query = query.order_by(desc(Feedback.created_at)).offset(skip).limit(limit)
        result = await db.execute(query)
        return result.scalars().all()
    
    @staticmethod
    async def create_feedback_category(
        db: AsyncSession,
        category_data
    ) -> FeedbackCategory:
        """创建反馈分类"""
        category = FeedbackCategory(
            name=category_data.name,
            code=category_data.code,
            description=category_data.description
        )
        db.add(category)
        await db.commit()
        await db.refresh(category)
        return category
    
    @staticmethod
    async def get_feedback_categories(
        db: AsyncSession,
        skip: int = 0,
        limit: int = 100
    ) -> tuple:
        """获取反馈分类列表"""
        # 获取总数
        from sqlalchemy import func
        count_query = select(func.count(FeedbackCategory.id))
        count_result = await db.execute(count_query)
        total = count_result.scalar() or 0
        
        # 获取分类列表
        query = select(FeedbackCategory).order_by(FeedbackCategory.id).offset(skip).limit(limit)
        result = await db.execute(query)
        categories = result.scalars().all()
        
        return categories, total
    
    @staticmethod
    async def get_feedback_category(
        db: AsyncSession,
        category_id: int
    ) -> Optional[FeedbackCategory]:
        """获取反馈分类详情"""
        query = select(FeedbackCategory).where(FeedbackCategory.id == category_id)
        result = await db.execute(query)
        return result.scalar_one_or_none()
    
    @staticmethod
    async def update_feedback_category(
        db: AsyncSession,
        category_id: int,
        category_data
    ) -> Optional[FeedbackCategory]:
        """更新反馈分类"""
        # 获取分类
        category = await FeedbackService.get_feedback_category(db, category_id)
        if not category:
            return None
        
        # 更新字段
        if category_data.name:
            category.name = category_data.name
        if category_data.code:
            category.code = category_data.code
        if category_data.description:
            category.description = category_data.description
        
        await db.commit()
        await db.refresh(category)
        return category
    
    @staticmethod
    async def delete_feedback_category(
        db: AsyncSession,
        category_id: int
    ) -> bool:
        """删除反馈分类"""
        # 获取分类
        category = await FeedbackService.get_feedback_category(db, category_id)
        if not category:
            return False
        
        # 删除分类
        await db.delete(category)
        await db.commit()
        return True
    
    @staticmethod
    async def _send_notification_to_admins(db: AsyncSession, feedback: Feedback):
        """发送通知给所有管理员"""
        logger = logging.getLogger(__name__)
        
        # 根据是否是物业维修订单设置不同的标题
        if feedback.is_maintenance:
            notification_title = "新物业维修订单"
            message_prefix = "有新的物业维修订单"
        else:
            notification_title = "新随手拍反馈"
            message_prefix = "有新的随手拍反馈"
        
        logger.info(f"准备发送通知: title={notification_title}, feedback_id={feedback.id}")
        
        # 查询所有管理员用户
        query = select(User.id).where(User.role.in_([UserRole.manager, UserRole.admin]))
        result = await db.execute(query)
        manager_ids = [row[0] for row in result.all()]
        
        logger.info(f"查询到的管理员ID列表: {manager_ids}")
        
        # 为每个管理员创建通知
        for manager_id in manager_ids:
            notification = Notification(
                user_id=manager_id,
                type=NotificationType.order_status,
                title=notification_title,
                content=f"【{feedback.type}】{feedback.title}",
                business_type="feedback",
                business_id=feedback.id,
                status=NotificationStatus.unread
            )
            db.add(notification)
        
        await db.commit()
        logger.info("数据库通知已创建")
        
        # 发送WebSocket通知
        notification_message = {
            "type": "new_feedback",
            "feedback_id": feedback.id,
            "feedback_no": feedback.feedback_no,
            "title": notification_title,
            "feedback_type": feedback.type,
            "message": f"{message_prefix}：【{feedback.type}】{feedback.title}",
            "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        }
        
        logger.info(f"WebSocket消息内容: {notification_message}")
        
        for manager_id in manager_ids:
            logger.info(f"发送消息给用户 {manager_id}")
            await connection_manager.send_to_user(notification_message, manager_id)
        
        logger.info("通知发送完成")


feedback_service = FeedbackService()

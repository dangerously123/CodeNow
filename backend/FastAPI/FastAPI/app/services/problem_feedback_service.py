from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, or_
from typing import List, Optional, Dict, Any
from datetime import datetime
import uuid
from app.models.problem_feedback import ProblemFeedback, ProblemFeedbackMedia, ProblemFeedbackComment, ProblemFeedbackStatus
from app.models.user import User, UserRole
from app.models.entrance import Entrance
from app.schemas.problem_feedback import ProblemFeedbackCreate, ProblemFeedbackUpdate, ProblemFeedbackStatusUpdate, ProblemFeedbackAssign, PROBLEM_FEEDBACK_TYPE_MAP, PROBLEM_FEEDBACK_STATUS_MAP, PROBLEM_FEEDBACK_PRIORITY_MAP
from app.core.config import settings
from app.core.websocket_manager import connection_manager
from app.models.notification import Notification, NotificationType, NotificationStatus


class ProblemFeedbackService:
    """问题反馈服务类"""
    
    def __init__(self):
        pass
    
    async def _get_entrance_name(self, db: AsyncSession, entrance_code: Optional[str]) -> Optional[str]:
        """根据入口编码获取入口中文名称"""
        if not entrance_code:
            return None
        
        query = select(Entrance.name).where(Entrance.code == entrance_code, Entrance.is_deleted == False)
        result = await db.execute(query)
        entrance_name = result.scalar_one_or_none()
        
        return entrance_name or entrance_code
    
    async def create_feedback(
        self,
        db: AsyncSession,
        user_id: int,
        feedback_data: ProblemFeedbackCreate,
        repair_time: Optional[datetime] = None,
        entrance_info: Optional[str] = None,
        room_number: Optional[str] = None,
        is_maintenance: bool = False
    ) -> dict:
        """创建问题反馈"""
        # 生成反馈编号
        feedback_no = self._generate_feedback_no()
        
        # 获取当前时间
        now = datetime.utcnow()
        
        # 创建反馈对象
        feedback = ProblemFeedback(
            feedback_no=feedback_no,
            user_id=user_id,
            type=feedback_data.type,
            title=feedback_data.title,
            description=feedback_data.description,
            contact_info=feedback_data.contact_info,
            priority=feedback_data.priority,
            repair_time=repair_time,
            entrance_info=entrance_info,
            room_number=room_number,
            is_maintenance=is_maintenance
        )
        
        # 添加媒体文件
        if feedback_data.media_files:
            for media_data in feedback_data.media_files:
                file_url = media_data.file_url
                
                if file_url and file_url.startswith('wxfile://'):
                    logging.warning(f"[ProblemFeedbackService] 检测到微信临时文件路径: {file_url}，将跳过保存")
                    continue
                
                if not file_url:
                    logging.warning(f"[ProblemFeedbackService] 媒体文件URL为空，跳过保存")
                    continue
                
                media = ProblemFeedbackMedia(
                    media_type=media_data.media_type,
                    file_url=file_url,
                    thumbnail_url=media_data.thumbnail_url,
                    file_size=media_data.file_size,
                    duration=media_data.duration
                )
                feedback.media_files.append(media)
        
        db.add(feedback)
        await db.flush()
        await db.commit()
        await db.refresh(feedback)
        
        # 发送通知给管理员
        await self._send_notification_to_admins(db, feedback)
        
        # 转换为字典，避免序列化时的 MissingGreenlet 错误
        # 使用当前时间作为 created_at 和 updated_at，避免访问可能未加载的属性
        return {
            "id": feedback.id,
            "feedback_no": feedback.feedback_no,
            "user_id": feedback.user_id,
            "type": feedback.type,
            "title": feedback.title,
            "description": feedback.description,
            "contact_info": feedback.contact_info,
            "priority": feedback.priority,
            "status": feedback.status,
            "created_at": now,
            "updated_at": now,
            "assignee_id": feedback.assignee_id,
            "assigned_at": feedback.assigned_at,
            "solution": feedback.solution,
            "completed_at": feedback.completed_at,
            "repair_time": feedback.repair_time,
            "entrance_info": feedback.entrance_info,
            "room_number": feedback.room_number,
            "is_maintenance": feedback.is_maintenance,
            "media_files": [
                {
                    "id": media.id,
                    "media_type": media.media_type,
                    "file_url": media.file_url,
                    "thumbnail_url": media.thumbnail_url,
                    "file_size": media.file_size,
                    "duration": media.duration,
                    "created_at": now
                }
                for media in feedback.media_files
            ]
        }
    
    async def get_feedback_by_id(
        self,
        db: AsyncSession,
        feedback_id: int,
        user_id: Optional[int] = None
    ) -> Optional[dict]:
        """根据ID获取问题反馈"""
        query = select(ProblemFeedback).where(ProblemFeedback.id == feedback_id)
        
        # 如果指定了用户ID，只返回该用户的反馈
        if user_id:
            query = query.where(ProblemFeedback.user_id == user_id)
        
        result = await db.execute(query)
        feedback = result.scalar_one_or_none()
        
        if not feedback:
            return None
        
        # 获取入口中文名称
        entrance_name = await self._get_entrance_name(db, feedback.entrance_info)
        
        # 分离用户上传和维修人员上传的媒体文件
        user_media = []
        staff_media = []
        now = datetime.utcnow()
        
        for media in feedback.media_files:
            media_dict = {
                "id": media.id,
                "media_type": media.media_type,
                "file_url": media.file_url,
                "thumbnail_url": media.thumbnail_url,
                "file_size": media.file_size,
                "duration": media.duration,
                "created_at": now
            }
            if getattr(media, 'uploader_type', 'user') == 'staff':
                staff_media.append(media_dict)
            else:
                user_media.append(media_dict)
        
        # 转换为字典，避免序列化时的 MissingGreenlet 错误
        return {
            "id": feedback.id,
            "feedback_no": feedback.feedback_no,
            "user_id": feedback.user_id,
            "type": feedback.type,
            "title": feedback.title,
            "description": feedback.description,
            "contact_info": feedback.contact_info,
            "priority": feedback.priority,
            "status": feedback.status,
            "created_at": feedback.created_at,
            "updated_at": feedback.updated_at,
            "assignee_id": feedback.assignee_id,
            "assigned_at": feedback.assigned_at,
            "solution": feedback.solution,
            "completed_at": feedback.completed_at,
            "repair_time": feedback.repair_time,
            "entrance_info": feedback.entrance_info,
            "entrance_name": entrance_name,
            "room_number": feedback.room_number,
            "is_maintenance": feedback.is_maintenance,
            "media_files": user_media,
            "repair_media_files": staff_media
        }
    
    async def get_user_feedbacks(
        self,
        db: AsyncSession,
        user_id: int,
        skip: int = 0,
        limit: int = 10,
        status: Optional[str] = None,
        feedback_type: Optional[str] = None,
        priority: Optional[str] = None
    ) -> List[dict]:
        """获取用户的问题反馈列表"""
        query = select(ProblemFeedback).where(ProblemFeedback.user_id == user_id)
        
        # 应用过滤条件
        if status:
            query = query.where(ProblemFeedback.status == status)
        if feedback_type:
            query = query.where(ProblemFeedback.type == feedback_type)
        if priority:
            query = query.where(ProblemFeedback.priority == priority)
        
        # 按创建时间倒序排序
        query = query.order_by(ProblemFeedback.created_at.desc())
        
        # 分页
        query = query.offset(skip).limit(limit)
        
        result = await db.execute(query)
        feedbacks = result.scalars().all()
        
        # 转换为字典列表，避免序列化时的 MissingGreenlet 错误
        now = datetime.utcnow()
        result_list = []
        
        for feedback in feedbacks:
            # 获取入口中文名称
            entrance_name = await self._get_entrance_name(db, feedback.entrance_info)
            
            # 获取类型、状态、优先级的中文显示名称
            type_value = feedback.type.value if hasattr(feedback.type, 'value') else str(feedback.type)
            status_value = feedback.status.value if hasattr(feedback.status, 'value') else str(feedback.status)
            priority_value = feedback.priority.value if hasattr(feedback.priority, 'value') else str(feedback.priority)
            
            result_list.append({
                "id": feedback.id,
                "feedback_no": feedback.feedback_no,
                "user_id": feedback.user_id,
                "type": feedback.type,
                "type_display": PROBLEM_FEEDBACK_TYPE_MAP.get(type_value, type_value),
                "title": feedback.title,
                "description": feedback.description,
                "contact_info": feedback.contact_info,
                "priority": feedback.priority,
                "priority_display": PROBLEM_FEEDBACK_PRIORITY_MAP.get(priority_value, priority_value),
                "status": feedback.status,
                "status_display": PROBLEM_FEEDBACK_STATUS_MAP.get(status_value, status_value),
                "created_at": feedback.created_at,
                "updated_at": feedback.updated_at,
                "assignee_id": feedback.assignee_id,
                "assigned_at": feedback.assigned_at,
                "solution": feedback.solution,
                "completed_at": feedback.completed_at,
                "repair_time": feedback.repair_time,
                "entrance_info": feedback.entrance_info,
                "entrance_name": entrance_name,
                "room_number": feedback.room_number,
                "is_maintenance": feedback.is_maintenance,
                "media_files": [
                    {
                        "id": media.id,
                        "media_type": media.media_type,
                        "file_url": media.file_url,
                        "thumbnail_url": media.thumbnail_url,
                        "file_size": media.file_size,
                        "duration": media.duration,
                        "created_at": now
                    }
                    for media in feedback.media_files
                ]
            })
        
        return result_list
    
    async def get_all_feedbacks(
        self,
        db: AsyncSession,
        skip: int = 0,
        limit: int = 10,
        status: Optional[str] = None,
        feedback_type: Optional[str] = None,
        priority: Optional[str] = None,
        assignee_id: Optional[int] = None
    ) -> List[dict]:
        """获取所有问题反馈（管理员/职工用）"""
        query = select(ProblemFeedback)
        
        # 应用过滤条件
        if status:
            query = query.where(ProblemFeedback.status == status)
        if feedback_type:
            query = query.where(ProblemFeedback.type == feedback_type)
        if priority:
            query = query.where(ProblemFeedback.priority == priority)
        if assignee_id:
            query = query.where(ProblemFeedback.assignee_id == assignee_id)
        
        # 按创建时间倒序排序
        query = query.order_by(ProblemFeedback.created_at.desc())
        
        # 分页
        query = query.offset(skip).limit(limit)
        
        result = await db.execute(query)
        feedbacks = result.scalars().all()
        
        # 转换为字典列表，避免序列化时的MissingGreenlet错误
        result_list = []
        
        # 导入User模型
        from app.models.user import User
        
        for feedback in feedbacks:
            # 获取用户信息，使用nickname作为用户姓名
            user = await db.get(User, feedback.user_id)
            user_nickname = user.nickname if user else "匿名用户"
            
            # 获取处理人信息
            assignee_name = None
            if feedback.assignee_id:
                assignee = await db.get(User, feedback.assignee_id)
                assignee_name = assignee.nickname if assignee else None
            
            # 获取入口中文名称
            entrance_name = await self._get_entrance_name(db, feedback.entrance_info)
            
            # 获取类型、状态、优先级的中文显示名称
            type_value = feedback.type.value if hasattr(feedback.type, 'value') else str(feedback.type)
            status_value = feedback.status.value if hasattr(feedback.status, 'value') else str(feedback.status)
            priority_value = feedback.priority.value if hasattr(feedback.priority, 'value') else str(feedback.priority)
            
            result_list.append({
                "id": feedback.id,
                "feedback_no": feedback.feedback_no,
                "user_id": feedback.user_id,
                "user_nickname": user_nickname,  # 添加用户昵称
                "type": feedback.type,
                "type_display": PROBLEM_FEEDBACK_TYPE_MAP.get(type_value, type_value),
                "title": feedback.title,
                "description": feedback.description,
                "contact_info": feedback.contact_info,
                "priority": feedback.priority,
                "priority_display": PROBLEM_FEEDBACK_PRIORITY_MAP.get(priority_value, priority_value),
                "status": feedback.status,
                "status_display": PROBLEM_FEEDBACK_STATUS_MAP.get(status_value, status_value),
                "created_at": feedback.created_at,
                "updated_at": feedback.updated_at,
                "assignee_id": feedback.assignee_id,
                "assignee_name": assignee_name,  # 添加处理人昵称
                "assigned_at": feedback.assigned_at,
                "solution": feedback.solution,
                "completed_at": feedback.completed_at,
                "repair_time": feedback.repair_time,
                "entrance_info": feedback.entrance_info,
                "entrance_name": entrance_name,
                "room_number": feedback.room_number,
                "is_maintenance": feedback.is_maintenance,
                "media_files": [
                    {
                        "id": media.id,
                        "media_type": media.media_type,
                        "file_url": media.file_url,
                        "thumbnail_url": media.thumbnail_url,
                        "file_size": media.file_size,
                        "duration": media.duration,
                        "created_at": media.created_at
                    }
                    for media in feedback.media_files
                ]
            })
        
        return result_list
    
    async def get_user_feedback_count(
        self,
        db: AsyncSession,
        user_id: int,
        status: Optional[str] = None,
        feedback_type: Optional[str] = None,
        priority: Optional[str] = None
    ) -> int:
        """获取用户的问题反馈数量"""
        query = select(func.count(ProblemFeedback.id)).where(ProblemFeedback.user_id == user_id)
        
        # 应用过滤条件
        if status:
            query = query.where(ProblemFeedback.status == status)
        if feedback_type:
            query = query.where(ProblemFeedback.type == feedback_type)
        if priority:
            query = query.where(ProblemFeedback.priority == priority)
        
        result = await db.execute(query)
        return result.scalar() or 0
    
    async def get_all_feedback_count(
        self,
        db: AsyncSession,
        status: Optional[str] = None,
        feedback_type: Optional[str] = None,
        priority: Optional[str] = None,
        assignee_id: Optional[int] = None
    ) -> int:
        """获取所有问题反馈数量（管理员/职工用）"""
        query = select(func.count(ProblemFeedback.id))
        
        # 应用过滤条件
        if status:
            query = query.where(ProblemFeedback.status == status)
        if feedback_type:
            query = query.where(ProblemFeedback.type == feedback_type)
        if priority:
            query = query.where(ProblemFeedback.priority == priority)
        if assignee_id:
            query = query.where(ProblemFeedback.assignee_id == assignee_id)
        
        result = await db.execute(query)
        return result.scalar() or 0
    
    async def update_feedback(
        self,
        db: AsyncSession,
        feedback: ProblemFeedback,
        feedback_data: ProblemFeedbackUpdate
    ) -> dict:
        """更新问题反馈"""
        # 更新字段
        if feedback_data.title is not None:
            feedback.title = feedback_data.title
        if feedback_data.description is not None:
            feedback.description = feedback_data.description
        if feedback_data.contact_info is not None:
            feedback.contact_info = feedback_data.contact_info
        if feedback_data.priority is not None:
            feedback.priority = feedback_data.priority
        if feedback_data.status is not None:
            feedback.status = feedback_data.status
            if feedback_data.status == ProblemFeedbackStatus.completed:
                feedback.completed_at = datetime.utcnow()
        
        await db.flush()
        await db.commit()
        
        # 转换为字典，避免序列化时的MissingGreenlet错误
        now = datetime.utcnow()
        return {
            "id": feedback.id,
            "feedback_no": feedback.feedback_no,
            "user_id": feedback.user_id,
            "type": feedback.type,
            "title": feedback.title,
            "description": feedback.description,
            "contact_info": feedback.contact_info,
            "priority": feedback.priority,
            "status": feedback.status,
            "created_at": now,
            "updated_at": now,
            "assignee_id": feedback.assignee_id,
            "assigned_at": feedback.assigned_at,
            "solution": feedback.solution,
            "completed_at": feedback.completed_at,
            "media_files": [
                {
                    "id": media.id,
                    "media_type": media.media_type,
                    "file_url": media.file_url,
                    "thumbnail_url": media.thumbnail_url,
                    "file_size": media.file_size,
                    "duration": media.duration,
                    "created_at": now
                }
                for media in feedback.media_files
            ]
        }
    
    async def update_status(
        self,
        db: AsyncSession,
        feedback: ProblemFeedback,
        status_data: ProblemFeedbackStatusUpdate,
        user_id: int
    ) -> dict:
        """更新问题反馈状态"""
        # 更新状态
        feedback.status = status_data.status
        
        # 如果提供了解决方案，更新解决方案
        if status_data.solution:
            feedback.solution = status_data.solution
        
        # 如果状态是已解决、已关闭或已完成，记录完成时间
        if status_data.status in [ProblemFeedbackStatus.resolved, ProblemFeedbackStatus.closed, ProblemFeedbackStatus.completed]:
            feedback.completed_at = datetime.utcnow()
        
        await db.flush()
        await db.commit()
        
        # 获取当前时间
        now = datetime.utcnow()
        
        # 转换为字典，避免序列化时的MissingGreenlet错误
        return {
            "id": feedback.id,
            "feedback_no": feedback.feedback_no,
            "user_id": feedback.user_id,
            "type": feedback.type,
            "title": feedback.title,
            "description": feedback.description,
            "contact_info": feedback.contact_info,
            "priority": feedback.priority,
            "status": feedback.status,
            "created_at": now,
            "updated_at": now,
            "assignee_id": feedback.assignee_id,
            "assigned_at": feedback.assigned_at,
            "solution": feedback.solution,
            "completed_at": feedback.completed_at,
            "media_files": [
                {
                    "id": media.id,
                    "media_type": media.media_type,
                    "file_url": media.file_url,
                    "thumbnail_url": media.thumbnail_url,
                    "file_size": media.file_size,
                    "duration": media.duration,
                    "created_at": now
                }
                for media in feedback.media_files
            ]
        }
    
    async def complete_feedback(
        self,
        db: AsyncSession,
        feedback: ProblemFeedback,
        solution: Optional[str] = None,
        media_files: Optional[List[dict]] = None
    ) -> dict:
        """完成工单"""
        feedback.status = ProblemFeedbackStatus.completed
        feedback.completed_at = datetime.utcnow()
        
        if solution:
            feedback.solution = solution
        
        # 添加维修人员上传的媒体文件
        if media_files and isinstance(media_files, list):
            for media_data in media_files:
                file_url = media_data.get('file_url')
                
                if file_url and file_url.startswith('wxfile://'):
                    logging.warning(f"[ProblemFeedbackService] 检测到微信临时文件路径: {file_url}，将跳过保存")
                    continue
                
                if not file_url:
                    logging.warning(f"[ProblemFeedbackService] 媒体文件URL为空，跳过保存")
                    continue
                
                media = ProblemFeedbackMedia(
                    media_type=media_data.get('media_type', 'image'),
                    file_url=file_url,
                    thumbnail_url=media_data.get('thumbnail_url'),
                    file_size=media_data.get('file_size'),
                    duration=media_data.get('duration'),
                    uploader_type='staff'
                )
                feedback.media_files.append(media)
        
        await db.flush()
        await db.commit()
        
        now = datetime.utcnow()
        
        return {
            "id": feedback.id,
            "feedback_no": feedback.feedback_no,
            "user_id": feedback.user_id,
            "type": feedback.type,
            "title": feedback.title,
            "description": feedback.description,
            "contact_info": feedback.contact_info,
            "priority": feedback.priority,
            "status": feedback.status,
            "created_at": feedback.created_at,
            "updated_at": now,
            "assignee_id": feedback.assignee_id,
            "assigned_at": feedback.assigned_at,
            "solution": feedback.solution,
            "completed_at": feedback.completed_at,
            "media_files": [
                {
                    "id": media.id,
                    "media_type": media.media_type,
                    "file_url": media.file_url,
                    "thumbnail_url": media.thumbnail_url,
                    "file_size": media.file_size,
                    "duration": media.duration,
                    "created_at": now
                }
                for media in feedback.media_files
            ]
        }
    
    async def assign_feedback(
        self,
        db: AsyncSession,
        feedback: ProblemFeedback,
        assign_data: ProblemFeedbackAssign
    ) -> dict:
        """分配问题反馈"""
        feedback.assignee_id = assign_data.assignee_id
        feedback.assigned_at = datetime.utcnow()
        
        # 自动将状态更新为处理中
        feedback.status = ProblemFeedbackStatus.processing
        
        await db.flush()
        
        # 获取当前时间
        now = datetime.utcnow()
        
        # 转换为字典，避免序列化时的MissingGreenlet错误
        return {
            "id": feedback.id,
            "feedback_no": feedback.feedback_no,
            "user_id": feedback.user_id,
            "type": feedback.type,
            "title": feedback.title,
            "description": feedback.description,
            "contact_info": feedback.contact_info,
            "priority": feedback.priority,
            "status": feedback.status,
            "created_at": now,
            "updated_at": now,
            "assignee_id": feedback.assignee_id,
            "assigned_at": feedback.assigned_at,
            "solution": feedback.solution,
            "completed_at": feedback.completed_at,
            "media_files": [
                {
                    "id": media.id,
                    "media_type": media.media_type,
                    "file_url": media.file_url,
                    "thumbnail_url": media.thumbnail_url,
                    "file_size": media.file_size,
                    "duration": media.duration,
                    "created_at": now
                }
                for media in feedback.media_files
            ]
        }
    
    async def add_comment(
        self,
        db: AsyncSession,
        feedback_id: int,
        user_id: int,
        content: str,
        media_urls: Optional[List[str]] = None
    ) -> dict:
        """添加评论"""
        comment = ProblemFeedbackComment(
            feedback_id=feedback_id,
            user_id=user_id,
            content=content,
            media_urls=media_urls
        )
        
        db.add(comment)
        await db.flush()
        
        # 获取当前时间
        now = datetime.utcnow()
        
        # 转换为字典，避免序列化时的MissingGreenlet错误
        return {
            "id": comment.id,
            "feedback_id": comment.feedback_id,
            "user_id": comment.user_id,
            "content": comment.content,
            "media_urls": comment.media_urls,
            "comment_type": comment.comment_type,
            "created_at": now
        }
    
    async def get_comments(
        self,
        db: AsyncSession,
        feedback_id: int
    ) -> List[dict]:
        """获取评论列表"""
        query = select(ProblemFeedbackComment).where(
            ProblemFeedbackComment.feedback_id == feedback_id
        ).order_by(ProblemFeedbackComment.created_at.desc())
        
        result = await db.execute(query)
        comments = result.scalars().all()
        
        # 获取当前时间
        now = datetime.utcnow()
        
        # 转换为字典列表，避免序列化时的MissingGreenlet错误
        return [
            {
                "id": comment.id,
                "feedback_id": comment.feedback_id,
                "user_id": comment.user_id,
                "content": comment.content,
                "media_urls": comment.media_urls,
                "comment_type": comment.comment_type,
                "created_at": now
            }
            for comment in comments
        ]
    
    def get_timeline(self, feedback: dict) -> List[Dict[str, Any]]:
        """获取问题反馈处理时间轴"""
        timeline = []
        
        # 待处理状态
        timeline.append({
            "status": "pending",
            "title": "待处理",
            "description": "问题已提交，等待处理",
            "timestamp": feedback.get("created_at"),
            "is_current": feedback.get("status") == ProblemFeedbackStatus.pending,
            "is_completed": feedback.get("status") != ProblemFeedbackStatus.pending
        })
        
        # 处理中状态
        timeline.append({
            "status": "processing",
            "title": "处理中",
            "description": "工作人员正在处理问题",
            "timestamp": feedback.get("assigned_at"),
            "is_current": feedback.get("status") == ProblemFeedbackStatus.processing,
            "is_completed": feedback.get("status") in [ProblemFeedbackStatus.resolved, ProblemFeedbackStatus.closed]
        })
        
        # 已解决状态
        timeline.append({
            "status": "resolved",
            "title": "已解决",
            "description": "问题已解决",
            "timestamp": feedback.get("completed_at") if feedback.get("status") in [ProblemFeedbackStatus.resolved, ProblemFeedbackStatus.closed] else None,
            "is_current": feedback.get("status") == ProblemFeedbackStatus.resolved,
            "is_completed": feedback.get("status") == ProblemFeedbackStatus.closed
        })
        
        # 已关闭状态
        timeline.append({
            "status": "closed",
            "title": "已关闭",
            "description": "问题已关闭",
            "timestamp": feedback.get("completed_at") if feedback.get("status") == ProblemFeedbackStatus.closed else None,
            "is_current": feedback.get("status") == ProblemFeedbackStatus.closed,
            "is_completed": feedback.get("status") == ProblemFeedbackStatus.closed
        })
        
        return timeline
    
    def _generate_feedback_no(self) -> str:
        """生成反馈编号"""
        # 生成格式：PB + 年月日 + 6位随机数
        date_str = datetime.now().strftime("%Y%m%d")
        random_str = str(uuid.uuid4().hex)[:6].upper()
        return f"PB{date_str}{random_str}"
    
    async def _send_notification_to_admins(self, db: AsyncSession, feedback: ProblemFeedback):
        """发送通知给所有管理员"""
        import logging
        logger = logging.getLogger(__name__)
        
        # 获取类型显示名称
        type_value = feedback.type.value if hasattr(feedback.type, 'value') else str(feedback.type)
        type_display = PROBLEM_FEEDBACK_TYPE_MAP.get(type_value, type_value)
        
        # 根据是否是物业维修订单设置不同的标题
        if feedback.is_maintenance:
            notification_title = "新物业维修订单"
            message_prefix = "有新的物业维修订单"
        else:
            notification_title = "新随手拍反馈"
            message_prefix = "有新的随手拍反馈"
        
        logger.info(f"准备发送通知: title={notification_title}, type_display={type_display}, feedback_id={feedback.id}")
        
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
                content=f"【{type_display}】{feedback.title}",
                business_type="problem_feedback",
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
            "feedback_type": type_display,
            "message": f"{message_prefix}：【{type_display}】{feedback.title}",
            "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        }
        
        logger.info(f"WebSocket消息内容: {notification_message}")
        
        for manager_id in manager_ids:
            logger.info(f"发送消息给用户 {manager_id}")
            await connection_manager.send_to_user(notification_message, manager_id)
        
        logger.info("通知发送完成")


# 创建服务实例
problem_feedback_service = ProblemFeedbackService()

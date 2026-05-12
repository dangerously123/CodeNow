from fastapi import HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.models.order import WorkOrder, OrderStatus, Comment, CommentType
from app.models.user import User, UserRole
from app.models.notification import Notification, NotificationType, NotificationStatus
from app.core.websocket_manager import connection_manager
from datetime import datetime, timezone


class OrderStateMachine:
    """工单状态机引擎"""
    
    @staticmethod
    async def transition(
        db: AsyncSession,
        order_id: int,
        new_status: OrderStatus,
        user_id: int,
        user_role: UserRole,
        reject_reason: str = None
    ) -> WorkOrder:
        """
        状态转换方法
        
        Args:
            db: 数据库会话
            order_id: 工单ID
            new_status: 新状态
            user_id: 操作用户ID
            user_role: 操作用户角色
            reject_reason: 驳回原因（仅在REJECTED状态时需要）
            
        Returns:
            更新后的工单对象
            
        Raises:
            HTTPException: 状态转换失败时抛出
        """
        # 获取工单
        order = await db.get(WorkOrder, order_id)
        if not order:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="工单不存在"
            )
        
        # 检查状态转换规则
        await OrderStateMachine._check_transition_rule(
            order, new_status, user_id, user_role
        )
        
        # 记录旧状态
        old_status = order.status
        
        # 更新状态
        order.status = new_status
        
        # 处理特殊状态
        if new_status == OrderStatus.REJECTED:
            if not reject_reason:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="驳回状态需要提供驳回原因"
                )
            order.reject_reason = reject_reason
        
        # 提交更新
        await db.commit()
        await db.refresh(order)
        
        # 生成系统通知
        await OrderStateMachine._generate_system_notification(
            db, order, old_status, new_status, user_id
        )
        
        # 发送WebSocket通知
        await OrderStateMachine._send_websocket_notification(
            order, new_status, user_id
        )
        
        return order
    
    @staticmethod
    async def _check_transition_rule(
        order: WorkOrder,
        new_status: OrderStatus,
        user_id: int,
        user_role: UserRole
    ):
        """检查状态转换规则"""
        current_status = order.status
        
        # 状态转换规则检查
        if current_status == OrderStatus.SUBMITTED:
            if new_status == OrderStatus.ASSIGNED:
                # 仅允许manager角色
                if user_role != UserRole.manager:
                    raise HTTPException(
                        status_code=status.HTTP_403_FORBIDDEN,
                        detail="Invalid status transition for this role"
                    )
            else:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Invalid status transition from SUBMITTED"
                )
        
        elif current_status == OrderStatus.ASSIGNED:
            if new_status == OrderStatus.PROCESSING:
                # 仅允许staff角色，且必须是当前指派的工作人员
                if user_role not in ["staff_maintenance", "staff_venue", "staff_restaurant"] or order.assigned_to != user_id:
                    raise HTTPException(
                        status_code=status.HTTP_403_FORBIDDEN,
                        detail="Invalid status transition for this role"
                    )
            else:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Invalid status transition from ASSIGNED"
                )
        
        elif current_status == OrderStatus.PROCESSING:
            if new_status == OrderStatus.PENDING_AUDIT:
                # 仅允许staff角色
                if user_role not in ["staff_maintenance", "staff_venue", "staff_restaurant"]:
                    raise HTTPException(
                        status_code=status.HTTP_403_FORBIDDEN,
                        detail="Invalid status transition for this role"
                    )
            else:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Invalid status transition from PROCESSING"
                )
        
        elif current_status == OrderStatus.PENDING_AUDIT:
            if new_status in [OrderStatus.COMPLETED, OrderStatus.REJECTED]:
                # 仅允许manager角色
                if user_role != UserRole.manager:
                    raise HTTPException(
                        status_code=status.HTTP_403_FORBIDDEN,
                        detail="Invalid status transition for this role"
                    )
            else:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Invalid status transition from PENDING_AUDIT"
                )
        
        elif current_status in [OrderStatus.COMPLETED, OrderStatus.REJECTED]:
            # 已完成或已驳回的工单不能再转换状态
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Cannot transition from COMPLETED or REJECTED status"
            )
    
    @staticmethod
    async def _generate_system_notification(
        db: AsyncSession,
        order: WorkOrder,
        old_status: OrderStatus,
        new_status: OrderStatus,
        user_id: int
    ):
        """生成系统通知"""
        # 获取操作用户信息
        user = await db.get(User, user_id)
        user_name = user.username if user else "未知用户"
        
        # 生成通知内容
        content = OrderStateMachine._generate_notification_content(
            old_status, new_status, user_name, order
        )
        
        # 创建系统评论
        system_comment = Comment(
            order_id=order.id,
            sender_id=user_id,
            content=content,
            type=CommentType.SYSTEM_NOTICE
        )
        db.add(system_comment)
        
        # 发送通知给工单提交人
        if order.reporter_id:
            notification = Notification(
                user_id=order.reporter_id,
                type=NotificationType.order_status,
                title="工单状态更新",
                content=content,
                business_type="work_order",
                business_id=order.id,
                extra_data={"order_id": order.id, "status": new_status.value},
                status=NotificationStatus.unread
            )
            db.add(notification)
        
        await db.commit()
    
    @staticmethod
    def _generate_notification_content(
        old_status: OrderStatus,
        new_status: OrderStatus,
        user_name: str,
        order: WorkOrder
    ) -> str:
        """生成通知内容"""
        if old_status == OrderStatus.SUBMITTED and new_status == OrderStatus.ASSIGNED:
            assigned_user = order.assigned_to
            return f"{user_name}已将工单派给工作人员（ID: {assigned_user}）"
        
        elif old_status == OrderStatus.ASSIGNED and new_status == OrderStatus.PROCESSING:
            return f"{user_name}已开始处理工单"
        
        elif old_status == OrderStatus.PROCESSING and new_status == OrderStatus.PENDING_AUDIT:
            return f"{user_name}已完成工单处理，等待审核"
        
        elif old_status == OrderStatus.PENDING_AUDIT and new_status == OrderStatus.COMPLETED:
            return f"{user_name}已审核通过，工单完成"
        
        elif old_status == OrderStatus.PENDING_AUDIT and new_status == OrderStatus.REJECTED:
            return f"{user_name}已驳回工单，理由：{order.reject_reason}"
        
        else:
            return f"{user_name}将工单状态从{old_status}变更为{new_status}"
    
    @staticmethod
    async def _send_websocket_notification(
        order: WorkOrder,
        new_status: OrderStatus,
        user_id: int
    ):
        """发送WebSocket通知"""
        # 确定需要通知的用户ID列表
        user_ids = set()
        
        # 添加工单提交人
        if order.reporter_id:
            user_ids.add(order.reporter_id)
        
        # 添加工单负责人
        if order.assigned_to:
            user_ids.add(order.assigned_to)
        
        # 添加操作用户
        user_ids.add(user_id)
        
        # 构建通知消息
        message = {
            "type": "status_change",
            "order_id": order.id,
            "new_status": new_status.value,
            "timestamp": datetime.now(timezone.utc).isoformat(),
            "message": f"工单状态已更新为{new_status.value}"
        }
        
        # 发送通知
        for user_id in user_ids:
            await connection_manager.send_to_user(message, user_id)


order_state_machine = OrderStateMachine()

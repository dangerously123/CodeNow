from typing import Optional
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, update
from datetime import datetime
from app.models.user import User, UserRole, UserStatus
from app.schemas.user import UserBindInfo


class UserService:
    """用户服务"""
    
    @staticmethod
    async def get_by_id(db: AsyncSession, user_id: int) -> Optional[User]:
        """通过ID获取用户"""
        result = await db.execute(select(User).where(User.id == user_id))
        return result.scalar_one_or_none()
    
    @staticmethod
    async def get_by_phone(db: AsyncSession, phone: str) -> Optional[User]:
        """通过手机号获取用户"""
        result = await db.execute(select(User).where(User.phone == phone))
        return result.scalar_one_or_none()
    
    @staticmethod
    async def get_by_username(db: AsyncSession, username: str) -> Optional[User]:
        """通过用户名获取用户"""
        result = await db.execute(select(User).where(User.username == username))
        return result.scalar_one_or_none()
    
    @staticmethod
    async def get_by_email(db: AsyncSession, email: str) -> Optional[User]:
        """通过邮箱获取用户"""
        result = await db.execute(select(User).where(User.email == email))
        return result.scalar_one_or_none()
    
    @staticmethod
    async def update_login_info(db: AsyncSession, user: User) -> User:
        """更新用户登录信息"""
        user.last_login_at = datetime.utcnow()
        await db.commit()
        await db.refresh(user)
        return user
    
    @staticmethod
    def determine_role(bind_info: UserBindInfo) -> UserRole:
        """
        根据绑定信息判断用户角色
        - 有工号 -> 内部职工或管理人员（根据工号规则判断）
        - 有户号 -> 普通住户
        """
        if bind_info.employee_number:
            # 简单规则：工号以M开头的是管理人员
            if bind_info.employee_number.upper().startswith("M"):
                return "manager"
            return "staff_maintenance"
        return "resident"
    
    @staticmethod
    async def bind_user_info(
        db: AsyncSession,
        user: User,
        bind_info: UserBindInfo
    ) -> User:
        """绑定用户信息"""
        # 更新基本信息
        user.phone = bind_info.phone
        user.house_number = bind_info.house_number
        user.employee_number = bind_info.employee_number
        user.building = bind_info.building
        user.unit = bind_info.unit
        user.room = bind_info.room
        
        # 判断角色
        user.role = UserService.determine_role(bind_info)
        
        # 更新状态
        user.binding_completed = True
        user.is_first_login = False
        user.status = UserStatus.active
        
        await db.commit()
        await db.refresh(user)
        return user
    
    @staticmethod
    async def update_user(
        db: AsyncSession,
        user: User,
        **kwargs
    ) -> User:
        """更新用户信息"""
        for key, value in kwargs.items():
            if hasattr(user, key):
                setattr(user, key, value)
        
        await db.commit()
        await db.refresh(user)
        return user
    



user_service = UserService()

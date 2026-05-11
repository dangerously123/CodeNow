"""
用户管理API接口
- 获取用户列表
- 创建用户
- 更新用户
- 删除用户
"""

from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, desc
from typing import Dict, Any, List, Optional
from pydantic import BaseModel, Field
from app.db.database import get_db
from app.api.deps import get_current_active_user, get_current_staff
from app.models.user import User, UserRole, UserStatus
from app.core.security import get_password_hash, verify_password

router = APIRouter()


def check_admin_permission(user: User):
    """检查用户是否有管理员权限"""
    if user.role not in [UserRole.admin]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="无权访问，仅系统管理员可用"
        )


class UserCreate(BaseModel):
    """创建用户请求"""
    username: str = Field(..., description="用户名")
    password: str = Field(..., description="密码")
    nickname: str = Field(..., description="姓名")
    role: str = Field(..., description="角色")
    phone: Optional[str] = Field(None, description="手机号")
    email: Optional[str] = Field(None, description="邮箱")


class UserUpdate(BaseModel):
    """更新用户请求"""
    nickname: Optional[str] = Field(None, description="姓名")
    role: Optional[str] = Field(None, description="角色")
    phone: Optional[str] = Field(None, description="手机号")
    email: Optional[str] = Field(None, description="邮箱")
    password: Optional[str] = Field(None, description="密码")


@router.get("/", response_model=Dict[str, Any])
async def get_users(
    phone: Optional[str] = Query(None, description="联系电话搜索"),
    role: Optional[UserRole] = Query(None, description="角色筛选"),
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100),
    db: AsyncSession = Depends(get_db)
):
    """
    获取用户列表
    """
    # 暂时移除权限检查，允许无认证访问
    
    query = select(User)
    
    if phone:
        query = query.where(User.phone.like(f"%{phone}%"))
    
    if role:
        query = query.where(User.role == role)
    
    # 计算总数
    total_query = select(func.count(User.id))
    if phone:
        total_query = total_query.where(User.phone.like(f"%{phone}%"))
    if role:
        total_query = total_query.where(User.role == role)
    
    total = await db.scalar(total_query)
    
    # 获取分页数据
    query = query.order_by(desc(User.created_at)).offset(skip).limit(limit)
    result = await db.execute(query)
    users = result.scalars().all()
    
    # 构建返回数据
    user_list = []
    for user in users:
        user_list.append({
            "id": user.id,
            "username": user.username,
            "name": user.nickname,
            "nickname": user.nickname,
            "phone": user.phone,
            "role": user.role,
            "status": user.status,
            "createdAt": user.created_at.strftime("%Y-%m-%d %H:%M:%S") if user.created_at else None
        })
    
    return {
        "list": user_list,
        "total": total or 0
    }


@router.post("/", response_model=Dict[str, Any])
async def create_user(
    user_data: UserCreate,
    db: AsyncSession = Depends(get_db)
):
    """
    创建用户
    """
    # 暂时移除权限检查，允许无认证访问
    
    # 检查用户名是否已存在
    existing_user = await db.scalar(select(User).where(User.username == user_data.username))
    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="用户名已存在"
        )
    
    # 检查手机号是否已存在
    if user_data.phone:
        existing_phone = await db.scalar(select(User).where(User.phone == user_data.phone))
        if existing_phone:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="手机号已存在"
            )
    
    # 检查邮箱是否已存在
    if user_data.email:
        existing_email = await db.scalar(select(User).where(User.email == user_data.email))
        if existing_email:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="邮箱已存在"
            )
    
    # 创建新用户
    new_user = User(
        username=user_data.username,
        password_hash=get_password_hash(user_data.password),
        nickname=user_data.nickname,
        role=user_data.role,
        phone=user_data.phone,
        email=user_data.email,
        status=UserStatus.active,
        is_active=True
    )
    
    db.add(new_user)
    await db.commit()
    await db.refresh(new_user)
    
    return {
        "id": new_user.id,
        "username": new_user.username,
        "name": new_user.nickname,
        "role": new_user.role,
        "createdAt": new_user.created_at.strftime("%Y-%m-%d %H:%M:%S") if new_user.created_at else None
    }


@router.get("/me", response_model=Dict[str, Any])
async def get_current_user_info(
    current_user: User = Depends(get_current_staff),
    db: AsyncSession = Depends(get_db)
):
    """
    获取当前登录用户信息
    """
    return {
        "id": current_user.id,
        "name": current_user.nickname,
        "employee_id": current_user.username,  # 使用用户名作为工号
        "phone": current_user.phone,
        "email": current_user.email,
        "department": "场馆管理部",  # 默认部门
        "role": current_user.role
    }


@router.get("/info", response_model=Dict[str, Any])
async def get_user_info(
    current_user: User = Depends(get_current_staff),
    db: AsyncSession = Depends(get_db)
):
    """
    获取用户信息（兼容旧接口）
    """
    return {
        "id": current_user.id,
        "name": current_user.nickname,
        "employee_id": current_user.username,  # 使用用户名作为工号
        "phone": current_user.phone,
        "email": current_user.email,
        "department": "场馆管理部",  # 默认部门
        "role": current_user.role
    }


@router.put("/info", response_model=Dict[str, Any])
async def update_user_info(
    user_data: Dict[str, Any],
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db)
):
    """
    更新用户信息（兼容旧接口）
    """
    user = current_user
    
    # 更新用户信息
    if "name" in user_data:
        user.nickname = user_data["name"]
    
    if "nickname" in user_data:
        user.nickname = user_data["nickname"]
    
    if "phone" in user_data:
        # 检查手机号是否已被其他用户使用
        existing_phone = await db.scalar(
            select(User).where(User.phone == user_data["phone"], User.id != current_user.id)
        )
        if existing_phone:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="手机号已被其他用户使用"
            )
        user.phone = user_data["phone"]
    
    if "email" in user_data:
        # 检查邮箱是否已被其他用户使用
        existing_email = await db.scalar(
            select(User).where(User.email == user_data["email"], User.id != current_user.id)
        )
        if existing_email:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="邮箱已被其他用户使用"
            )
        user.email = user_data["email"]
    
    if "department" in user_data:
        # 部门信息暂时只存储在返回中，不存储在数据库
        pass
    
    await db.commit()
    await db.refresh(user)
    
    return {
        "name": user.nickname,
        "employee_id": user.username,  # 使用用户名作为工号
        "phone": user.phone,
        "email": user.email,
        "department": "场馆管理部"  # 默认部门
    }


@router.put("/{user_id}", response_model=Dict[str, Any])
async def update_user(
    user_id: int,
    user_data: UserUpdate,
    db: AsyncSession = Depends(get_db)
):
    """
    更新用户
    """
    # 暂时移除权限检查，允许无认证访问
    
    # 查找用户
    user = await db.get(User, user_id)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="用户不存在"
        )
    
    # 更新用户信息
    if user_data.nickname:
        user.nickname = user_data.nickname
    
    if user_data.role:
        user.role = user_data.role
    
    if user_data.phone:
        # 检查手机号是否已被其他用户使用
        existing_phone = await db.scalar(
            select(User).where(User.phone == user_data.phone, User.id != user_id)
        )
        if existing_phone:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="手机号已被其他用户使用"
            )
        user.phone = user_data.phone
    
    if user_data.email:
        # 检查邮箱是否已被其他用户使用
        existing_email = await db.scalar(
            select(User).where(User.email == user_data.email, User.id != user_id)
        )
        if existing_email:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="邮箱已被其他用户使用"
            )
        user.email = user_data.email
    
    if user_data.password:
        user.password_hash = get_password_hash(user_data.password)
    
    await db.commit()
    await db.refresh(user)
    
    return {
        "id": user.id,
        "username": user.username,
        "name": user.nickname,
        "role": user.role,
        "createdAt": user.created_at.strftime("%Y-%m-%d %H:%M:%S") if user.created_at else None
    }


@router.delete("/{user_id}", response_model=Dict[str, Any])
async def delete_user(
    user_id: int,
    db: AsyncSession = Depends(get_db)
):
    """
    删除用户
    """
    # 暂时移除权限检查，允许无认证访问
    
    # 查找用户
    user = await db.get(User, user_id)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="用户不存在"
        )
    
    # 删除用户
    await db.delete(user)
    await db.commit()
    
    return {
        "message": "用户删除成功",
        "user_id": user_id
    }

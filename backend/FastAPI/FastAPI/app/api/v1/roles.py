"""
角色管理API接口
- 角色的CRUD操作
- 权限管理
- 小程序端口映射
"""

import logging
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, desc
from typing import Dict, Any, List, Optional
from pydantic import BaseModel, Field
from app.db.database import get_db
from app.api.deps import get_current_active_user
from app.models.user import User, UserRole
from app.models.role import Role, Permission
from app.models.audit_log import AuditLog, LogAction

router = APIRouter()

# 配置日志
logger = logging.getLogger(__name__)


def check_admin_permission(user: User):
    """检查用户是否有管理员权限"""
    if user.role not in [UserRole.admin]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="无权访问，仅系统管理员可用"
        )


class RoleCreate(BaseModel):
    """创建角色请求"""
    name: str = Field(..., description="角色名称")
    code: str = Field(..., description="角色代码")
    description: Optional[str] = Field(None, description="角色描述")
    permissions: List[str] = Field(default_factory=list, description="权限列表")
    miniprogram_port: Optional[str] = Field(None, description="小程序端口")


class RoleUpdate(BaseModel):
    """更新角色请求"""
    name: Optional[str] = Field(None, description="角色名称")
    description: Optional[str] = Field(None, description="角色描述")
    permissions: Optional[List[str]] = Field(None, description="权限列表")
    miniprogram_port: Optional[str] = Field(None, description="小程序端口")
    is_active: Optional[bool] = Field(None, description="是否活跃")


@router.get("/", response_model=Dict[str, Any])
async def get_roles(
    name: Optional[str] = Query(None, description="角色名称搜索"),
    skip: int = Query(0, ge=0),
    limit: int = Query(20, ge=1, le=100),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """
    获取角色列表
    """
    check_admin_permission(current_user)
    
    query = select(Role)
    
    if name:
        query = query.where(Role.name.like(f"%{name}%"))
    
    # 计算总数
    total_query = select(func.count(Role.id))
    if name:
        total_query = total_query.where(Role.name.like(f"%{name}%"))
    
    total = await db.scalar(total_query)
    
    # 获取分页数据
    query = query.order_by(desc(Role.created_at)).offset(skip).limit(limit)
    result = await db.execute(query)
    roles = result.scalars().all()
    
    # 构建返回数据
    role_list = []
    for role in roles:
        role_list.append({
            "id": role.id,
            "name": role.name,
            "code": role.code,
            "description": role.description,
            "permissions": role.permissions,
            "miniprogram_port": role.miniprogram_port,
            "is_active": role.is_active,
            "created_at": role.created_at.isoformat() if role.created_at else None
        })
    
    return {
        "list": role_list,
        "total": total or 0
    }


@router.post("/", response_model=Dict[str, Any])
async def create_role(
    role_data: RoleCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """
    创建角色
    """
    check_admin_permission(current_user)
    
    # 检查角色名称是否已存在
    existing_role = await db.scalar(select(Role).where(Role.name == role_data.name))
    if existing_role:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="角色名称已存在"
        )
    
    # 允许不同角色名称使用相同的角色代码
    # 这样可以实现不同显示名称但相同权限的角色
    
    # 创建新角色
    new_role = Role(
        name=role_data.name,
        code=role_data.code,
        description=role_data.description,
        permissions=role_data.permissions,
        miniprogram_port=role_data.miniprogram_port
    )
    
    db.add(new_role)
    await db.commit()
    await db.refresh(new_role)
    
    # 记录操作日志
    audit_log = AuditLog(
        user_id=current_user.id,
        username=current_user.username,
        action=LogAction.CREATE,
        resource_type="role",
        resource_id=new_role.id,
        resource_name=new_role.name,
        new_value={
            "name": new_role.name,
            "code": new_role.code,
            "description": new_role.description,
            "permissions": new_role.permissions,
            "miniprogram_port": new_role.miniprogram_port
        }
    )
    db.add(audit_log)
    await db.commit()
    
    return {
        "id": new_role.id,
        "name": new_role.name,
        "code": new_role.code,
        "description": new_role.description,
        "permissions": new_role.permissions,
        "miniprogram_port": new_role.miniprogram_port,
        "is_active": new_role.is_active,
        "created_at": new_role.created_at.isoformat() if new_role.created_at else None
    }


@router.get("/{role_id}", response_model=Dict[str, Any])
async def get_role_detail(
    role_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """
    获取角色详情
    """
    check_admin_permission(current_user)
    
    role = await db.get(Role, role_id)
    if not role:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="角色不存在"
        )
    
    return {
        "id": role.id,
        "name": role.name,
        "code": role.code,
        "description": role.description,
        "permissions": role.permissions,
        "miniprogram_port": role.miniprogram_port,
        "is_active": role.is_active,
        "created_at": role.created_at.isoformat() if role.created_at else None,
        "updated_at": role.updated_at.isoformat() if role.updated_at else None
    }


@router.put("/{role_id}", response_model=Dict[str, Any])
async def update_role(
    role_id: int,
    role_data: RoleUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """
    更新角色
    """
    check_admin_permission(current_user)
    
    # 查找角色
    role = await db.get(Role, role_id)
    if not role:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="角色不存在"
        )
    
    # 记录旧值
    old_value = {
        "name": role.name,
        "description": role.description,
        "permissions": role.permissions,
        "miniprogram_port": role.miniprogram_port,
        "is_active": role.is_active
    }
    
    # 更新角色信息
    if role_data.name:
        # 检查角色名称是否已被其他角色使用
        existing_role = await db.scalar(
            select(Role).where(Role.name == role_data.name, Role.id != role_id)
        )
        if existing_role:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="角色名称已被其他角色使用"
            )
        role.name = role_data.name
    
    if role_data.description is not None:
        role.description = role_data.description
    
    if role_data.permissions is not None:
        role.permissions = role_data.permissions
    
    if role_data.miniprogram_port is not None:
        role.miniprogram_port = role_data.miniprogram_port
    
    if role_data.is_active is not None:
        role.is_active = role_data.is_active
    
    await db.commit()
    await db.refresh(role)
    
    # 记录操作日志
    new_value = {
        "name": role.name,
        "description": role.description,
        "permissions": role.permissions,
        "miniprogram_port": role.miniprogram_port,
        "is_active": role.is_active
    }
    
    audit_log = AuditLog(
        user_id=current_user.id,
        username=current_user.username,
        action=LogAction.UPDATE,
        resource_type="role",
        resource_id=role.id,
        resource_name=role.name,
        old_value=old_value,
        new_value=new_value
    )
    db.add(audit_log)
    await db.commit()
    
    return {
        "id": role.id,
        "name": role.name,
        "code": role.code,
        "description": role.description,
        "permissions": role.permissions,
        "miniprogram_port": role.miniprogram_port,
        "is_active": role.is_active,
        "created_at": role.created_at.isoformat() if role.created_at else None,
        "updated_at": role.updated_at.isoformat() if role.updated_at else None
    }


@router.delete("/{role_id}", response_model=Dict[str, Any])
async def delete_role(
    role_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """
    删除角色
    """
    check_admin_permission(current_user)
    
    # 查找角色
    role = await db.get(Role, role_id)
    if not role:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="角色不存在"
        )
    
    # 检查是否有用户使用此角色
    from app.models.user import User
    user_count = await db.scalar(
        select(func.count(User.id)).where(User.role == role.code)
    )
    if user_count > 0:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"该角色已被 {user_count} 个用户使用，无法删除"
        )
    
    # 记录操作日志
    audit_log = AuditLog(
        user_id=current_user.id,
        username=current_user.username,
        action=LogAction.DELETE,
        resource_type="role",
        resource_id=role.id,
        resource_name=role.name,
        old_value={
            "name": role.name,
            "code": role.code,
            "description": role.description,
            "permissions": role.permissions,
            "miniprogram_port": role.miniprogram_port
        }
    )
    db.add(audit_log)
    
    # 删除角色
    await db.delete(role)
    await db.commit()
    
    return {
        "message": "角色删除成功",
        "role_id": role_id
    }


@router.get("/permissions/list", response_model=List[Dict[str, Any]])
async def get_permissions_list(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """
    获取权限列表
    """
    check_admin_permission(current_user)
    
    permissions = []
    for perm in Permission:
        permissions.append({
            "value": perm.value,
            "label": perm.value.replace("_", " ").title()
        })
    
    return permissions


@router.get("/code/{role_code}", response_model=Dict[str, Any])
async def get_role_by_code(
    role_code: str,
    db: AsyncSession = Depends(get_db)
):
    """
    根据角色代码获取角色信息（公开接口，用于登录后获取权限）
    """
    role = await db.scalar(select(Role).where(Role.code == role_code))
    
    if not role:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="角色不存在"
        )
    
    return {
        "id": role.id,
        "name": role.name,
        "code": role.code,
        "description": role.description,
        "permissions": role.permissions,
        "miniprogram_port": role.miniprogram_port,
        "is_active": role.is_active,
        "created_at": role.created_at.isoformat() if role.created_at else None,
        "updated_at": role.updated_at.isoformat() if role.updated_at else None
    }

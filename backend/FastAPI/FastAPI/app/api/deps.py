from typing import List, Optional
from fastapi import Depends, HTTPException, status, Request
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.ext.asyncio import AsyncSession
from app.db.database import get_db
from app.core.security import decode_access_token
from app.models.user import User, UserRole

# OAuth2密码承载令牌
oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/v1/auth/login")


async def get_token_from_header(request: Request) -> Optional[str]:
    """从请求头获取token（不强制要求）"""
    authorization = request.headers.get("Authorization")
    if authorization and authorization.startswith("Bearer "):
        return authorization[7:]
    return None


async def get_current_user(
    token: str = Depends(oauth2_scheme),
    db: AsyncSession = Depends(get_db)
) -> User:
    """获取当前用户"""
    credentials_exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Could not validate credentials",
        headers={"WWW-Authenticate": "Bearer"},
    )
    
    # 解码令牌
    payload = decode_access_token(token)
    if payload is None:
        raise credentials_exception
    
    # 获取用户ID和角色
    user_id_str: str = payload.get("sub")
    if user_id_str is None:
        raise credentials_exception
    
    # 将用户ID转换为整数
    try:
        user_id: int = int(user_id_str)
    except ValueError:
        raise credentials_exception
    
    # 查询用户
    user = await db.get(User, user_id)
    if user is None:
        raise credentials_exception
    
    # 检查用户是否活跃（管理员和主任角色不受此限制）
    if not user.is_active and user.role not in ['admin', 'manager', 'director']:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Inactive user"
        )
    
    return user


def check_role(required_roles: List[UserRole]):
    """检查用户角色"""
    async def role_checker(current_user: User = Depends(get_current_user)) -> User:
        if current_user.role not in required_roles:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Permission denied"
            )
        return current_user
    return role_checker


async def get_current_active_user(
    current_user: User = Depends(get_current_user)
) -> User:
    """获取当前活跃用户"""
    # 管理员和主任角色不受is_active限制
    if not current_user.is_active and current_user.role not in ['admin', 'manager', 'director']:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Inactive user",
            headers={"WWW-Authenticate": "Bearer"},
        )
    return current_user


async def get_current_staff(
    current_user: User = Depends(get_current_user)
) -> User:
    """获取当前工作人员用户"""
    if current_user.role not in ["staff_venue", "staff_restaurant", "staff_maintenance", "manager", "admin", "reception"]:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Permission denied"
        )
    return current_user


async def get_current_user_optional(
    token: Optional[str] = Depends(get_token_from_header),
    db: AsyncSession = Depends(get_db)
) -> Optional[User]:
    """获取当前用户（可选）- 认证失败时返回None，允许未登录用户访问"""
    if not token:
        return None
    
    try:
        # 解码令牌
        payload = decode_access_token(token)
        if payload is None:
            return None
        
        # 获取用户ID
        user_id_str: str = payload.get("sub")
        if user_id_str is None:
            return None
        
        # 转换为整数
        try:
            user_id: int = int(user_id_str)
        except ValueError:
            return None
        
        # 查询用户
        user = await db.get(User, user_id)
        if user is None:
            return None
        
        return user
    except Exception:
        return None

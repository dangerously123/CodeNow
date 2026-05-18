from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.ext.asyncio import AsyncSession
from datetime import timedelta
import re
from app.db.database import get_db
from app.core.security import verify_password, create_access_token, get_password_hash
from app.core.config import settings
from app.core.ports import get_port_url
from app.models.user import User, UserRole, UserStatus
from app.schemas.order import TokenResponse, UserResponse
from app.api.deps import get_current_user, get_current_active_user

router = APIRouter()


def validate_password(password: str) -> bool:
    """验证密码强度"""
    # 至少8位，包含大小写字母、数字和特殊符号
    if len(password) < 8:
        return False
    if not re.search(r'[A-Z]', password):
        return False
    if not re.search(r'[a-z]', password):
        return False
    if not re.search(r'[0-9]', password):
        return False
    if not re.search(r'[!@#$%^&*(),.?":{}|<>]', password):
        return False
    return True


def validate_email(email: str) -> bool:
    """验证邮箱格式"""
    email_regex = r'^[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+$'
    return re.match(email_regex, email) is not None


def validate_phone(phone: str) -> bool:
    """验证手机号格式"""
    phone_regex = r'^1[3-9]\d{9}$'
    return re.match(phone_regex, phone) is not None


from pydantic import BaseModel


class LoginRequest(BaseModel):
    username: str
    password: str


@router.post("/login", response_model=TokenResponse)
async def login(
    form_data: LoginRequest,
    db: AsyncSession = Depends(get_db)
):
    """用户登录"""
    # 查询用户 - 支持用户名、邮箱或手机号登录
    from sqlalchemy import select, or_
    
    identifier = form_data.username
    query = select(User).where(
        or_(
            User.username == identifier,
            User.phone == identifier,
            User.email == identifier
        )
    )
    
    result = await db.execute(query)
    user = result.scalar_one_or_none()
    
    # 验证用户和密码
    if not user or not verify_password(form_data.password, user.password_hash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Incorrect username/email/phone or password",
            headers={"WWW-Authenticate": "Bearer"},
        )
    
    # 检查用户是否活跃
    if not user.is_active:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Inactive user"
        )
    
    # 创建访问令牌
    access_token_expires = timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
    access_token = create_access_token(
        data={"sub": str(user.id), "role": user.role},
        expires_delta=access_token_expires
    )
    
    # 根据角色确定跳转URL
    # 使用统一的端口配置管理
    redirect_url = get_port_url(user.role)
    
    return TokenResponse(
        access_token=access_token,
        token_type="bearer",
        user=UserResponse(
            id=user.id,
            nickname=user.nickname,
            username=user.username,
            phone=user.phone,
            email=user.email,
            role=user.role,
            status=user.status,
            is_active=user.is_active,
            binding_completed=user.binding_completed,
            avatar_url=user.avatar_url,
            created_at=user.created_at,
            updated_at=user.updated_at
        ),
        redirect_url=redirect_url
    )


from pydantic import BaseModel, Field


class RegisterRequest(BaseModel):
    username: str
    password: str
    confirm_password: str
    email: str = None
    phone: str = None
    agree_terms: bool = False
    role: UserRole = UserRole.resident


@router.post("/register")
async def register(
    request: RegisterRequest,
    db: AsyncSession = Depends(get_db)
):
    username = request.username
    password = request.password
    confirm_password = request.confirm_password
    email = request.email
    phone = request.phone
    agree_terms = request.agree_terms
    role = request.role
    """用户注册"""
    from sqlalchemy import select, or_
    
    # 检查是否同意协议
    if not agree_terms:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="You must agree to the terms and conditions"
        )
    
    # 验证密码
    if password != confirm_password:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Passwords do not match"
        )
    
    if not validate_password(password):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Password must be at least 8 characters and include uppercase, lowercase, numbers, and special characters"
        )
    
    # 验证邮箱格式
    if email and not validate_email(email):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid email format"
        )
    
    # 验证手机号格式
    if phone and not validate_phone(phone):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Invalid phone number format"
        )
    
    # 检查用户名是否已存在
    result = await db.execute(select(User).where(User.username == username))
    if result.scalar_one_or_none():
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Username already registered"
        )
    
    # 检查手机号是否已存在
    if phone:
        result = await db.execute(select(User).where(User.phone == phone))
        if result.scalar_one_or_none():
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Phone number already registered"
            )
    
    # 检查邮箱是否已存在
    if email:
        result = await db.execute(select(User).where(User.email == email))
        if result.scalar_one_or_none():
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Email already registered"
            )
    
    # 创建新用户
    user = User(
        username=username,
        password_hash=get_password_hash(password),
        phone=phone,
        email=email if email else None,
        role=role,
        status=UserStatus.active,
        is_active=True
    )
    db.add(user)
    await db.commit()
    await db.refresh(user)
    
    return {"message": "User registered successfully", "user_id": user.id}


@router.post("/forgot-password")
async def forgot_password(
    email: str,
    db: AsyncSession = Depends(get_db)
):
    """忘记密码"""
    # 这里可以实现发送重置密码邮件的功能
    # 暂时返回成功消息
    return {"message": "Password reset email sent"}


@router.get("/profile", response_model=UserResponse)
async def get_profile(
    current_user: User = Depends(get_current_active_user)
):
    """获取个人信息"""
    # 返回当前登录用户的信息
    from app.schemas.order import UserResponse
    return UserResponse(
        id=current_user.id,
        nickname=current_user.nickname,
        username=current_user.username,
        phone=current_user.phone,
        email=current_user.email,
        role=current_user.role,
        status=current_user.status,
        is_active=current_user.is_active,
        binding_completed=current_user.binding_completed,
        avatar_url=current_user.avatar_url,
        created_at=current_user.created_at,
        updated_at=current_user.updated_at
    )


import httpx
import asyncio
from datetime import datetime

@router.post("/wechat/login")
async def wechat_login(
    code: str,
    db: AsyncSession = Depends(get_db)
):
    """微信登录 - 支持登录即注册"""
    from sqlalchemy import select
    
    try:
        # 1. 使用 code 换取微信 openid
        wechat_api_url = f"https://api.weixin.qq.com/sns/jscode2session"
        params = {
            "appid": settings.WECHAT_APPID,
            "secret": settings.WECHAT_SECRET,
            "js_code": code,
            "grant_type": "authorization_code"
        }
        
        result = None
        max_retries = 3
        retry_delay = 2
        
        for attempt in range(max_retries):
            try:
                async with httpx.AsyncClient(timeout=httpx.Timeout(30.0)) as client:
                    response = await client.get(wechat_api_url, params=params)
                    response.raise_for_status()
                    result = response.json()
                    break
            except httpx.HTTPError as e:
                if attempt < max_retries - 1:
                    await asyncio.sleep(retry_delay * (2 ** attempt))
                else:
                    raise
        
        print(f"微信API响应: {result}")
        
        if "errcode" in result and result["errcode"] != 0:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"微信登录失败: {result.get('errmsg', '未知错误')}"
            )
        
        openid = result.get("openid")
        unionid = result.get("unionid")
        
        if not openid:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="获取微信OpenID失败"
            )
        
        # 2. 查询数据库中是否存在该用户
        query = select(User).where(User.openid == openid)
        result = await db.execute(query)
        user = result.scalar_one_or_none()
        
        # 3. 如果用户不存在，自动创建新用户（登录即注册）
        if not user:
            print(f"用户不存在，自动创建新用户: openid={openid}")
            
            # 生成唯一用户名
            username = f"wx_{openid[:16]}"
            
            # 创建新用户
            user = User(
                openid=openid,
                unionid=unionid,
                username=username,
                nickname="微信用户",
                role=UserRole.resident,
                status=UserStatus.active,
                is_active=True,
                is_first_login=True,
                binding_completed=False
            )
            db.add(user)
            await db.commit()
            await db.refresh(user)
            print(f"新用户创建成功: id={user.id}")
        else:
            print(f"用户已存在: id={user.id}, openid={openid}")
            # 更新最后登录时间
            user.last_login_at = datetime.now()
            await db.commit()
            await db.refresh(user)
        
        # 4. 创建访问令牌
        access_token_expires = timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
        access_token = create_access_token(
            data={"sub": str(user.id), "role": user.role},
            expires_delta=access_token_expires
        )
        
        # 5. 根据角色确定跳转URL
        redirect_url = get_port_url(user.role)
        
        return TokenResponse(
            access_token=access_token,
            token_type="bearer",
            user=UserResponse(
                id=user.id,
                nickname=user.nickname,
                username=user.username,
                phone=user.phone,
                email=user.email,
                role=user.role,
                status=user.status,
                is_active=user.is_active,
                binding_completed=user.binding_completed,
                avatar_url=user.avatar_url,
                created_at=user.created_at,
                updated_at=user.updated_at
            ),
            redirect_url=redirect_url
        )
        
    except httpx.HTTPError as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"连接微信服务器失败: {str(e)}"
        )
    except Exception as e:
        print(f"微信登录异常: {str(e)}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"登录处理失败: {str(e)}"
        )


@router.post("/wechat/one-click-login")
async def wechat_one_click_login(
    code: str,
    nickname: str,
    avatar_url: str,
    db: AsyncSession = Depends(get_db)
):
    """微信一键登录（新版）"""
    # 这里可以实现微信一键登录逻辑
    # 暂时返回模拟数据
    return {
        "access_token": "mock_token",
        "user": {
            "id": 1,
            "nickname": nickname,
            "role": "resident",
            "avatar_url": avatar_url
        }
    }


@router.post("/bind")
async def bind_user_info(
    data: dict,
    current_user: User = Depends(get_current_active_user),
    db: AsyncSession = Depends(get_db)
):
    """绑定用户信息"""
    # 更新用户信息
    if "nickname" in data:
        current_user.nickname = data["nickname"]
    if "phone" in data:
        # 验证手机号格式
        if not validate_phone(data["phone"]):
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Invalid phone number format"
            )
        current_user.phone = data["phone"]
    if "avatar_url" in data:
        current_user.avatar_url = data["avatar_url"]
    
    # 保存更新
    await db.commit()
    await db.refresh(current_user)
    
    return UserResponse(
        id=current_user.id,
        nickname=current_user.nickname,
        username=current_user.username,
        phone=current_user.phone,
        email=current_user.email,
        role=current_user.role,
        status=current_user.status,
        is_active=current_user.is_active,
        binding_completed=current_user.binding_completed,
        avatar_url=current_user.avatar_url,
        created_at=current_user.created_at,
        updated_at=current_user.updated_at
    )

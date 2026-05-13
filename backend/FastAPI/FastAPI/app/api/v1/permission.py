from fastapi import APIRouter, Depends, HTTPException, status, File, UploadFile, Query
from starlette.responses import StreamingResponse
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, insert, update, delete
from sqlalchemy.sql import func
from app.db.database import get_db
from app.models.whitelist import Whitelist, SystemSettings
from app.models.user import User
from app.models.announcement import Announcement
from app.schemas.base import BaseResponse
from pydantic import BaseModel
from app.api.v1.auth import get_current_active_user
from io import BytesIO
import pandas as pd

router = APIRouter(tags=["权限管理"])

# 院区默认配置
DEFAULT_CENTER_LAT = 34.7546
DEFAULT_CENTER_LNG = 113.6289
DEFAULT_RADIUS_KM = 5.0


class PermissionRequest(BaseModel):
    latitude: float
    longitude: float
    check_functions: list = None


class PermissionResponse(BaseModel):
    is_whitelist: bool
    within_radius: bool
    can_use_app: bool
    functions: dict
    message: str


class WhitelistCreate(BaseModel):
    user_id: int
    phone: str = None


class WhitelistUpdate(BaseModel):
    phone: str = None


class SystemSettingCreate(BaseModel):
    key: str
    value: str
    description: str = None


def calculate_distance(lat1, lng1, lat2, lng2):
    from math import radians, sin, cos, sqrt, atan2
    R = 6371.0
    lat1, lng1, lat2, lng2 = map(radians, [lat1, lng1, lat2, lng2])
    dlat = lat2 - lat1
    dlng = lng2 - lng1
    a = sin(dlat/2)**2 + cos(lat1) * cos(lat2) * sin(dlng/2)**2
    c = 2 * atan2(sqrt(a), sqrt(1-a))
    distance = R * c
    return distance


async def get_system_setting(db: AsyncSession, key: str, default=None):
    result = await db.execute(select(SystemSettings).where(SystemSettings.key == key))
    setting = result.scalars().first()
    return setting.value if setting else default


async def is_user_whitelist(db: AsyncSession, user_id: int) -> bool:
    result = await db.execute(select(Whitelist).where(Whitelist.user_id == user_id))
    return result.scalars().first() is not None


@router.post("/validate", response_model=PermissionResponse)
async def validate_permission(
    request: PermissionRequest,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    is_whitelist = await is_user_whitelist(db, current_user.id)
    
    center_lat = float(await get_system_setting(db, "location_center_lat", DEFAULT_CENTER_LAT))
    center_lng = float(await get_system_setting(db, "location_center_lng", DEFAULT_CENTER_LNG))
    radius_km = float(await get_system_setting(db, "location_radius_km", DEFAULT_RADIUS_KM))
    
    distance = calculate_distance(request.latitude, request.longitude, center_lat, center_lng)
    within_radius = distance <= radius_km
    
    can_use_app = is_whitelist or within_radius
    
    functions = {
        "feedback": True,
        "maintenance": is_whitelist,
        "announcement": True
    }
    
    if request.check_functions:
        functions = {k: functions.get(k, True) for k in request.check_functions}
    
    message = ""
    if is_whitelist:
        message = "您已在白名单中，不受地理位置限制"
    elif within_radius:
        message = f"您在院区范围内（距离约{distance:.2f}km）"
    else:
        message = f"您超出院区范围（距离约{distance:.2f}km，超出{radius_km}km限制）"
    
    return PermissionResponse(
        is_whitelist=is_whitelist,
        within_radius=within_radius,
        can_use_app=can_use_app,
        functions=functions,
        message=message
    )


@router.get("/whitelist", response_model=BaseResponse)
async def get_whitelist(
    skip: int = 0,
    limit: int = 20,
    db: AsyncSession = Depends(get_db)
):
    try:
        result = await db.execute(
            select(Whitelist.id, Whitelist.user_id, Whitelist.phone)
            .where(Whitelist.user_id.isnot(None))
            .offset(skip)
            .limit(limit)
        )
        whitelist = result.all()
        
        whitelist_list = []
        for item in whitelist:
            whitelist_list.append({
                "id": item[0],
                "user_id": int(item[1]),
                "phone": item[2] or ""
            })
        
        return BaseResponse(code=200, message="success", data={"items": whitelist_list, "total": len(whitelist_list)})
    except Exception as e:
        print(f"Error in get_whitelist: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/whitelist", response_model=BaseResponse)
async def add_whitelist(
    request: WhitelistCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    if current_user.role not in ["manager", "admin"]:
        raise HTTPException(status_code=403, detail="无权操作")
    
    result = await db.execute(select(Whitelist).where(Whitelist.user_id == request.user_id))
    if result.scalars().first():
        raise HTTPException(status_code=400, detail="用户已在白名单中")
    
    new_entry = Whitelist(
        user_id=request.user_id,
        phone=request.phone,
        created_by=current_user.id
    )
    db.add(new_entry)
    await db.commit()
    
    return BaseResponse(code=201, message="添加成功")


@router.put("/whitelist/{id}", response_model=BaseResponse)
async def update_whitelist(
    id: int,
    request: WhitelistUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    if current_user.role not in ["manager", "admin"]:
        raise HTTPException(status_code=403, detail="无权操作")
    
    result = await db.execute(select(Whitelist).where(Whitelist.id == id))
    entry = result.scalars().first()
    if not entry:
        raise HTTPException(status_code=404, detail="记录不存在")
    
    if request.phone is not None:
        entry.phone = request.phone
    
    await db.commit()
    return BaseResponse(code=200, message="更新成功")


@router.delete("/whitelist/{id}", response_model=BaseResponse)
async def delete_whitelist(
    id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    if current_user.role not in ["manager", "admin"]:
        raise HTTPException(status_code=403, detail="无权操作")
    
    result = await db.execute(select(Whitelist).where(Whitelist.id == id))
    entry = result.scalars().first()
    if not entry:
        raise HTTPException(status_code=404, detail="记录不存在")
    
    await db.delete(entry)
    await db.commit()
    return BaseResponse(code=200, message="删除成功")


@router.post("/whitelist/import", response_model=BaseResponse)
async def import_whitelist_from_excel(
    file: UploadFile = File(...),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    if current_user.role not in ["manager", "admin"]:
        raise HTTPException(status_code=403, detail="无权操作")
    
    if not file.filename.endswith(('.xlsx', '.xls')):
        raise HTTPException(status_code=400, detail="仅支持Excel文件(.xlsx, .xls)")
    
    try:
        contents = await file.read()
        df = pd.read_excel(BytesIO(contents))
        
        success_count = 0
        failed_records = []
        
        for idx, row in df.iterrows():
            try:
                phone = str(row.get('手机号', row.get('phone', ''))).strip()
                
                if not phone:
                    failed_records.append({
                        "row": idx + 2,
                        "reason": "缺少手机号"
                    })
                    continue
                
                phone = phone.replace(' ', '').replace('-', '')
                if len(phone) != 11:
                    failed_records.append({
                        "row": idx + 2,
                        "value": phone,
                        "reason": "手机号格式不正确"
                    })
                    continue
                
                existing = await db.execute(
                    select(Whitelist).where(Whitelist.phone == phone)
                )
                if existing.scalars().first():
                    failed_records.append({
                        "row": idx + 2,
                        "value": phone,
                        "reason": "手机号已在白名单中"
                    })
                    continue
                
                result = await db.execute(select(User).where(User.phone == phone))
                user = result.scalars().first()
                
                new_entry = Whitelist(
                    user_id=user.id if user else None,
                    phone=phone,
                    status="active" if user else "pending",
                    created_by=current_user.id
                )
                db.add(new_entry)
                success_count += 1
            
            except Exception as e:
                failed_records.append({
                    "row": idx + 2,
                    "reason": str(e)
                })
        
        await db.commit()
        
        return BaseResponse(
            code=200,
            message="导入完成",
            data={
                "success_count": success_count,
                "failed_count": len(failed_records),
                "failed_records": failed_records
            }
        )
    
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"文件解析失败: {str(e)}")


@router.get("/whitelist/template")
async def download_whitelist_template():
    df = pd.DataFrame({
        "手机号": ["13800138000", "13800138001", "13800138002"],
        "备注": ["可选：用户备注信息", "", ""]
    })
    
    output = BytesIO()
    df.to_excel(output, index=False, sheet_name="白名单导入")
    output.seek(0)
    
    headers = {
        "Content-Disposition": 'attachment; filename="whitelist_template.xlsx"',
        "Content-Type": "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
    }
    
    return StreamingResponse(output, headers=headers)


@router.post("/whitelist/activate")
async def activate_whitelist_by_phone(
    phone: str,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    result = await db.execute(
        select(Whitelist)
        .where(Whitelist.phone == phone)
        .where(Whitelist.status == "pending")
        .where(Whitelist.user_id.is_(None))
    )
    record = result.scalars().first()
    
    if record:
        record.user_id = current_user.id
        record.status = "active"
        await db.commit()
        return BaseResponse(code=200, message="白名单已激活", data={"activated": True})
    
    return BaseResponse(code=200, message="未找到待激活的白名单记录", data={"activated": False})


@router.get("/settings", response_model=BaseResponse)
async def get_settings(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    if current_user.role not in ["manager", "admin"]:
        raise HTTPException(status_code=403, detail="无权访问")
    
    result = await db.execute(select(SystemSettings))
    settings = result.scalars().all()
    
    settings_dict = {s.key: s.value for s in settings}
    return BaseResponse(code=200, message="success", data=settings_dict)


@router.post("/settings", response_model=BaseResponse)
async def create_setting(
    request: SystemSettingCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    if current_user.role not in ["manager", "admin"]:
        raise HTTPException(status_code=403, detail="无权操作")
    
    result = await db.execute(select(SystemSettings).where(SystemSettings.key == request.key))
    if result.scalars().first():
        raise HTTPException(status_code=400, detail="配置已存在")
    
    new_setting = SystemSettings(
        key=request.key,
        value=request.value,
        description=request.description
    )
    db.add(new_setting)
    await db.commit()
    
    return BaseResponse(code=201, message="创建成功")


@router.put("/settings/{key}", response_model=BaseResponse)
async def update_setting(
    key: str,
    value: str,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    if current_user.role not in ["manager", "admin"]:
        raise HTTPException(status_code=403, detail="无权操作")
    
    result = await db.execute(select(SystemSettings).where(SystemSettings.key == key))
    setting = result.scalars().first()
    if not setting:
        raise HTTPException(status_code=404, detail="配置不存在")
    
    setting.value = value
    await db.commit()
    return BaseResponse(code=200, message="更新成功")


@router.delete("/settings/{key}", response_model=BaseResponse)
async def delete_setting(
    key: str,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    if current_user.role not in ["manager", "admin"]:
        raise HTTPException(status_code=403, detail="无权操作")
    
    result = await db.execute(select(SystemSettings).where(SystemSettings.key == key))
    setting = result.scalars().first()
    if not setting:
        raise HTTPException(status_code=404, detail="配置不存在")
    
    await db.delete(setting)
    await db.commit()
    return BaseResponse(code=200, message="删除成功")


# ========== 功能模块权限控制 ==========

@router.get("/module-permissions", response_model=BaseResponse)
async def get_module_permissions(
    db: AsyncSession = Depends(get_db)
):
    """
    获取功能模块权限配置（用于控制小程序管理端模块的显示/隐藏）
    """
    result = await db.execute(select(SystemSettings))
    settings = result.scalars().all()
    
    # 默认配置
    module_permissions = {
        "function_management": True  # 功能管理模块是否显示
    }
    
    # 从数据库加载配置
    for setting in settings:
        if setting.key == "module_function_management_enabled":
            module_permissions["function_management"] = setting.value.lower() == "true"
    
    return BaseResponse(code=200, message="success", data=module_permissions)


@router.put("/module-permissions/{module_name}", response_model=BaseResponse)
async def update_module_permission(
    module_name: str,
    enabled: bool = Query(..., description="是否启用该模块"),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_active_user)
):
    """
    更新功能模块权限配置（控制小程序管理端模块的显示/隐藏）
    - module_name: 模块名称（如 function_management）
    - enabled: 是否启用显示
    """
    if current_user.role not in ["manager", "admin"]:
        raise HTTPException(status_code=403, detail="无权操作")
    
    # 验证模块名称
    valid_modules = ["function_management"]
    if module_name not in valid_modules:
        raise HTTPException(status_code=400, detail=f"无效的模块名称，可选值: {valid_modules}")
    
    # 更新或创建配置
    setting_key = f"module_{module_name}_enabled"
    result = await db.execute(select(SystemSettings).where(SystemSettings.key == setting_key))
    setting = result.scalars().first()
    
    if setting:
        setting.value = "true" if enabled else "false"
    else:
        new_setting = SystemSettings(
            key=setting_key,
            value="true" if enabled else "false",
            description=f"{module_name}模块显示权限"
        )
        db.add(new_setting)
    
    await db.commit()
    
    return BaseResponse(
        code=200, 
        message="更新成功",
        data={
            "module_name": module_name,
            "enabled": enabled
        }
    )
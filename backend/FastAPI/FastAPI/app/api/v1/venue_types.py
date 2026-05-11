from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, status, Query
from pydantic import BaseModel
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, update, delete

from app.db.database import get_db
from app.models.venue_type import VenueType

router = APIRouter()

class VenueTypeCreate(BaseModel):
    type_code: str
    name: str
    icon: Optional[str] = "🏠"
    description: Optional[str] = None
    time_interval: Optional[int] = 60
    start_hour: Optional[float] = 9.0
    end_hour: Optional[float] = 21.0
    capacity: Optional[int] = 1

class VenueTypeUpdate(BaseModel):
    type_code: Optional[str] = None
    name: Optional[str] = None
    icon: Optional[str] = None
    description: Optional[str] = None
    time_interval: Optional[int] = None
    start_hour: Optional[float] = None
    end_hour: Optional[float] = None
    capacity: Optional[int] = None
    is_active: Optional[bool] = None

@router.get("/venue-types", response_model=List[dict])
async def get_all_venue_types(
    db: AsyncSession = Depends(get_db),
    include_inactive: bool = Query(False, description="是否包含已禁用的场景")
):
    """获取所有场景类型"""
    query = select(VenueType)
    if not include_inactive:
        query = query.where(VenueType.is_active == True)
    
    result = await db.execute(query)
    venue_types = result.scalars().all()
    
    return [
        {
            "id": vt.id,
            "type_code": vt.type_code,
            "name": vt.name,
            "icon": vt.icon,
            "description": vt.description,
            "time_interval": vt.time_interval,
            "start_hour": float(vt.start_hour),
            "end_hour": float(vt.end_hour),
            "capacity": vt.capacity,
            "is_active": vt.is_active,
            "created_at": vt.created_at.isoformat() if vt.created_at else None,
            "updated_at": vt.updated_at.isoformat() if vt.updated_at else None
        }
        for vt in venue_types
    ]

@router.get("/venue-types/{venue_type_id}", response_model=dict)
async def get_venue_type(
    venue_type_id: int,
    db: AsyncSession = Depends(get_db)
):
    """获取单个场景类型"""
    result = await db.execute(select(VenueType).where(VenueType.id == venue_type_id))
    vt = result.scalar_one_or_none()
    
    if not vt:
        raise HTTPException(status_code=404, detail="场景类型不存在")
    
    return {
        "id": vt.id,
        "type_code": vt.type_code,
        "name": vt.name,
        "icon": vt.icon,
        "description": vt.description,
        "time_interval": vt.time_interval,
        "start_hour": float(vt.start_hour),
        "end_hour": float(vt.end_hour),
        "capacity": vt.capacity,
        "is_active": vt.is_active,
        "created_at": vt.created_at.isoformat() if vt.created_at else None,
        "updated_at": vt.updated_at.isoformat() if vt.updated_at else None
    }

@router.post("/venue-types", response_model=dict)
async def create_venue_type(
    data: VenueTypeCreate,
    db: AsyncSession = Depends(get_db)
):
    """创建场景类型"""
    # 检查type_code是否已存在
    result = await db.execute(select(VenueType).where(VenueType.type_code == data.type_code))
    existing = result.scalar_one_or_none()
    if existing:
        raise HTTPException(status_code=409, detail="场景类型代码已存在")
    
    new_venue_type = VenueType(
        type_code=data.type_code,
        name=data.name,
        icon=data.icon,
        description=data.description,
        time_interval=data.time_interval,
        start_hour=data.start_hour,
        end_hour=data.end_hour,
        capacity=data.capacity,
        is_active=True
    )
    
    db.add(new_venue_type)
    await db.commit()
    await db.refresh(new_venue_type)
    
    return {
        "id": new_venue_type.id,
        "type_code": new_venue_type.type_code,
        "name": new_venue_type.name,
        "icon": new_venue_type.icon,
        "description": new_venue_type.description,
        "time_interval": new_venue_type.time_interval,
        "start_hour": float(new_venue_type.start_hour),
        "end_hour": float(new_venue_type.end_hour),
        "capacity": new_venue_type.capacity,
        "is_active": new_venue_type.is_active
    }

@router.put("/venue-types/{venue_type_id}", response_model=dict)
async def update_venue_type(
    venue_type_id: int,
    data: VenueTypeUpdate,
    db: AsyncSession = Depends(get_db)
):
    """更新场景类型"""
    result = await db.execute(select(VenueType).where(VenueType.id == venue_type_id))
    vt = result.scalar_one_or_none()
    
    if not vt:
        raise HTTPException(status_code=404, detail="场景类型不存在")
    
    update_data = {}
    if data.type_code is not None:
        check_result = await db.execute(select(VenueType).where(VenueType.type_code == data.type_code, VenueType.id != venue_type_id))
        if check_result.scalar_one_or_none():
            raise HTTPException(status_code=409, detail="场景类型代码已存在")
        update_data["type_code"] = data.type_code
    if data.name is not None:
        update_data["name"] = data.name
    if data.icon is not None:
        update_data["icon"] = data.icon
    if data.description is not None:
        update_data["description"] = data.description
    if data.time_interval is not None:
        update_data["time_interval"] = data.time_interval
    if data.start_hour is not None:
        update_data["start_hour"] = data.start_hour
    if data.end_hour is not None:
        update_data["end_hour"] = data.end_hour
    if data.capacity is not None:
        update_data["capacity"] = data.capacity
    if data.is_active is not None:
        update_data["is_active"] = data.is_active
    
    if update_data:
        await db.execute(update(VenueType).where(VenueType.id == venue_type_id).values(**update_data))
        await db.commit()
        await db.refresh(vt)
    
    return {
        "id": vt.id,
        "type_code": vt.type_code,
        "name": vt.name,
        "icon": vt.icon,
        "description": vt.description,
        "time_interval": vt.time_interval,
        "start_hour": float(vt.start_hour),
        "end_hour": float(vt.end_hour),
        "capacity": vt.capacity,
        "is_active": vt.is_active
    }

@router.delete("/venue-types/{venue_type_id}", response_model=dict)
async def delete_venue_type(
    venue_type_id: int,
    db: AsyncSession = Depends(get_db)
):
    """删除场景类型"""
    result = await db.execute(select(VenueType).where(VenueType.id == venue_type_id))
    vt = result.scalar_one_or_none()
    
    if not vt:
        raise HTTPException(status_code=404, detail="场景类型不存在")
    
    await db.execute(delete(VenueType).where(VenueType.id == venue_type_id))
    await db.commit()
    
    return {"message": "场景类型删除成功"}
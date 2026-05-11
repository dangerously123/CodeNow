from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, update, delete

from app.db.database import get_db
from app.models.user import User

router = APIRouter()

class VenueStaffCreate(BaseModel):
    username: str
    password: str
    nickname: str
    phone: Optional[str] = None

class VenueStaffUpdate(BaseModel):
    nickname: Optional[str] = None
    phone: Optional[str] = None
    is_active: Optional[bool] = None

@router.get("/venue-staff", response_model=List[dict])
async def get_all_venue_staff(
    db: AsyncSession = Depends(get_db)
):
    """获取所有场馆工作人员（role=staff_venue的用户）"""
    result = await db.execute(select(User).where(User.role == "staff_venue"))
    staff_list = result.scalars().all()
    
    return [
        {
            "id": staff.id,
            "name": staff.nickname or staff.username,
            "phone": staff.phone or "",
            "username": staff.username,
            "status": "active" if staff.is_active else "inactive",
            "created_at": staff.created_at.isoformat() if staff.created_at else None,
            "updated_at": staff.updated_at.isoformat() if staff.updated_at else None
        }
        for staff in staff_list
    ]

@router.get("/venue-staff/{staff_id}", response_model=dict)
async def get_venue_staff(
    staff_id: int,
    db: AsyncSession = Depends(get_db)
):
    """获取单个场馆工作人员"""
    result = await db.execute(select(User).where(User.id == staff_id, User.role == "staff_venue"))
    staff = result.scalar_one_or_none()
    
    if not staff:
        raise HTTPException(status_code=404, detail="工作人员不存在")
    
    return {
        "id": staff.id,
        "name": staff.nickname or staff.username,
        "phone": staff.phone or "",
        "username": staff.username,
        "status": "active" if staff.is_active else "inactive",
        "created_at": staff.created_at.isoformat() if staff.created_at else None,
        "updated_at": staff.updated_at.isoformat() if staff.updated_at else None
    }

@router.post("/venue-staff", response_model=dict)
async def create_venue_staff(
    data: VenueStaffCreate,
    db: AsyncSession = Depends(get_db)
):
    """创建场馆工作人员（创建用户，role设为staff_venue）"""
    # 检查用户名是否已存在
    result = await db.execute(select(User).where(User.username == data.username))
    existing = result.scalar_one_or_none()
    if existing:
        raise HTTPException(status_code=409, detail="用户名已存在")
    
    new_staff = User(
        username=data.username,
        password=data.password,
        nickname=data.nickname,
        phone=data.phone,
        role="staff_venue",
        is_active=True
    )
    
    db.add(new_staff)
    await db.commit()
    await db.refresh(new_staff)
    
    return {
        "id": new_staff.id,
        "name": new_staff.nickname or new_staff.username,
        "phone": new_staff.phone or "",
        "username": new_staff.username,
        "status": "active" if new_staff.is_active else "inactive"
    }

@router.put("/venue-staff/{staff_id}", response_model=dict)
async def update_venue_staff(
    staff_id: int,
    data: VenueStaffUpdate,
    db: AsyncSession = Depends(get_db)
):
    """更新场馆工作人员信息"""
    result = await db.execute(select(User).where(User.id == staff_id, User.role == "staff_venue"))
    staff = result.scalar_one_or_none()
    
    if not staff:
        raise HTTPException(status_code=404, detail="工作人员不存在")
    
    update_data = {}
    if data.nickname is not None:
        update_data["nickname"] = data.nickname
    if data.phone is not None:
        update_data["phone"] = data.phone
    if data.is_active is not None:
        update_data["is_active"] = data.is_active
    
    if update_data:
        await db.execute(update(User).where(User.id == staff_id).values(**update_data))
        await db.commit()
        await db.refresh(staff)
    
    return {
        "id": staff.id,
        "name": staff.nickname or staff.username,
        "phone": staff.phone or "",
        "username": staff.username,
        "status": "active" if staff.is_active else "inactive"
    }

@router.delete("/venue-staff/{staff_id}", response_model=dict)
async def delete_venue_staff(
    staff_id: int,
    db: AsyncSession = Depends(get_db)
):
    """删除场馆工作人员"""
    result = await db.execute(select(User).where(User.id == staff_id, User.role == "staff_venue"))
    staff = result.scalar_one_or_none()
    
    if not staff:
        raise HTTPException(status_code=404, detail="工作人员不存在")
    
    await db.execute(delete(User).where(User.id == staff_id))
    await db.commit()
    
    return {"message": "工作人员删除成功"}
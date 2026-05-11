from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from typing import List, Optional

from app.core.config import settings
from app.db.database import get_db
from app.models.entrance import Entrance
from app.schemas.entrance import EntranceCreate, EntranceUpdate, EntranceResponse
from app.api.deps import get_current_user, get_current_user_optional
from app.models.user import User

router = APIRouter()


@router.get("/", response_model=dict)
async def get_entrances(
    db: AsyncSession = Depends(get_db),
    page: int = Query(1, ge=1),
    page_size: int = Query(10, ge=1, le=100),
    keyword: Optional[str] = None,
    type: Optional[str] = None,
    current_user: Optional[User] = Depends(get_current_user_optional)
):
    """获取入口列表（支持分页、搜索和类型筛选）- 不需要认证"""
    query = select(Entrance).filter(Entrance.is_deleted == False)
    
    if keyword:
        query = query.filter(Entrance.name.ilike(f"%{keyword}%"))
    
    if type:
        query = query.filter(Entrance.type == type)
    
    total_query = select(func.count()).select_from(query.subquery())
    total_result = await db.execute(total_query)
    total = total_result.scalar()
    
    entrances_query = query.order_by(Entrance.sort_order.asc(), Entrance.created_at.desc()) \
        .offset((page - 1) * page_size) \
        .limit(page_size)
    
    result = await db.execute(entrances_query)
    entrances = result.scalars().all()
    
    return {
        "items": [EntranceResponse.from_orm(e) for e in entrances],
        "total": total,
        "current_page": page,
        "page_size": page_size
    }


@router.get("/list", response_model=List[EntranceResponse])
async def get_entrance_list(
    db: AsyncSession = Depends(get_db)
):
    """获取所有入口列表（无需认证，用于前端下拉选项）"""
    query = select(Entrance).filter(Entrance.is_deleted == False) \
        .order_by(Entrance.sort_order.asc(), Entrance.created_at.desc())
    
    result = await db.execute(query)
    entrances = result.scalars().all()
    
    return [EntranceResponse.from_orm(e) for e in entrances]


@router.get("/{entrance_id}", response_model=EntranceResponse)
async def get_entrance(
    entrance_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """获取单个入口详情"""
    query = select(Entrance).filter(
        Entrance.id == entrance_id,
        Entrance.is_deleted == False
    )
    
    result = await db.execute(query)
    entrance = result.scalar()
    
    if not entrance:
        raise HTTPException(status_code=404, detail="入口不存在")
    
    return EntranceResponse.from_orm(entrance)


@router.post("/", response_model=EntranceResponse)
async def create_entrance(
    entrance_in: EntranceCreate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """创建入口"""
    query = select(Entrance).filter(
        Entrance.code == entrance_in.code,
        Entrance.is_deleted == False
    )
    result = await db.execute(query)
    existing = result.scalar()
    
    if existing:
        raise HTTPException(status_code=400, detail="入口编码已存在")
    
    entrance = Entrance(
        name=entrance_in.name,
        code=entrance_in.code,
        type=entrance_in.type,
        sort_order=entrance_in.sort_order or 0,
        description=entrance_in.description
    )
    
    db.add(entrance)
    await db.commit()
    await db.refresh(entrance)
    
    return EntranceResponse.from_orm(entrance)


@router.put("/{entrance_id}", response_model=EntranceResponse)
async def update_entrance(
    entrance_id: int,
    entrance_in: EntranceUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """更新入口"""
    query = select(Entrance).filter(
        Entrance.id == entrance_id,
        Entrance.is_deleted == False
    )
    result = await db.execute(query)
    entrance = result.scalar()
    
    if not entrance:
        raise HTTPException(status_code=404, detail="入口不存在")
    
    if entrance_in.code and entrance_in.code != entrance.code:
        check_query = select(Entrance).filter(
            Entrance.code == entrance_in.code,
            Entrance.id != entrance_id,
            Entrance.is_deleted == False
        )
        check_result = await db.execute(check_query)
        existing = check_result.scalar()
        
        if existing:
            raise HTTPException(status_code=400, detail="入口编码已存在")
    
    if entrance_in.name is not None:
        entrance.name = entrance_in.name
    if entrance_in.code is not None:
        entrance.code = entrance_in.code
    if entrance_in.type is not None:
        entrance.type = entrance_in.type
    if entrance_in.sort_order is not None:
        entrance.sort_order = entrance_in.sort_order
    if entrance_in.description is not None:
        entrance.description = entrance_in.description
    
    await db.commit()
    await db.refresh(entrance)
    
    return EntranceResponse.from_orm(entrance)


@router.delete("/{entrance_id}", response_model=dict)
async def delete_entrance(
    entrance_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    """删除入口（软删除）"""
    query = select(Entrance).filter(
        Entrance.id == entrance_id,
        Entrance.is_deleted == False
    )
    result = await db.execute(query)
    entrance = result.scalar()
    
    if not entrance:
        raise HTTPException(status_code=404, detail="入口不存在")
    
    entrance.is_deleted = True
    await db.commit()
    
    return {"message": "删除成功"}

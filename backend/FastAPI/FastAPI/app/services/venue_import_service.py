from typing import List, Dict, Any
from sqlalchemy.ext.asyncio import AsyncSession
from app.models.venue import Venue, VenueFacility
from app.services.venue_type_service import VenueTypeService


class VenueImportService:
    @staticmethod
    async def import_venue_data(db: AsyncSession, venue_data: Dict[str, Any]) -> Venue:
        """汇入场馆数据
        
        Args:
            db: 数据库会话
            venue_data: 场馆数据
            
        Returns:
            导入的场馆对象
        """
        # 验证场馆类型
        venue_type = venue_data.get('type')
        if not venue_type:
            raise ValueError('场馆类型不能为空')
        
        # 验证场馆类型是否支持
        valid_types = [t['value'] for t in VenueTypeService.get_supported_venue_types()]
        if venue_type not in valid_types:
            raise ValueError(f'不支持的场馆类型: {venue_type}')
        
        # 检查场馆是否已存在
        from sqlalchemy import select
        query = select(Venue).where(
            Venue.venue_type == venue_type,
            Venue.is_active == True
        )
        result = await db.execute(query)
        existing_venue = result.scalar_one_or_none()
        
        if existing_venue:
            # 更新现有场馆
            venue = existing_venue
            VenueImportService._update_venue(venue, venue_data)
        else:
            # 创建新场馆
            venue = VenueImportService._create_venue(venue_data)
            db.add(venue)
        
        await db.commit()
        await db.refresh(venue)
        
        # 导入设施数据
        if 'facilities' in venue_data:
            await VenueImportService._import_facilities(db, venue, venue_data['facilities'])
        
        return venue
    
    @staticmethod
    def _create_venue(venue_data: Dict[str, Any]) -> Venue:
        """创建场馆
        
        Args:
            venue_data: 场馆数据
            
        Returns:
            场馆对象
        """
        from datetime import time
        
        # 获取场馆类型配置
        venue_type = venue_data.get('type')
        config = VenueTypeService.get_venue_type_config(venue_type)
        
        # 创建场馆对象
        venue = Venue(
            name=venue_data.get('name', config['name']),
            venue_type=venue_type,
            address=venue_data.get('address', ''),
            phone=venue_data.get('phone', ''),
            description=venue_data.get('description', f"{config['name']}，提供{', '.join(config['features'])}等服务"),
            capacity=venue_data.get('capacity', config['default_capacity']),
            # 开放时间
            open_time_mon=VenueImportService._parse_time(venue_data.get('open_time_mon', '09:00')),
            close_time_mon=VenueImportService._parse_time(venue_data.get('close_time_mon', '21:00')),
            open_time_tue=VenueImportService._parse_time(venue_data.get('open_time_tue', '09:00')),
            close_time_tue=VenueImportService._parse_time(venue_data.get('close_time_tue', '21:00')),
            open_time_wed=VenueImportService._parse_time(venue_data.get('open_time_wed', '09:00')),
            close_time_wed=VenueImportService._parse_time(venue_data.get('close_time_wed', '21:00')),
            open_time_thu=VenueImportService._parse_time(venue_data.get('open_time_thu', '09:00')),
            close_time_thu=VenueImportService._parse_time(venue_data.get('close_time_thu', '21:00')),
            open_time_fri=VenueImportService._parse_time(venue_data.get('open_time_fri', '09:00')),
            close_time_fri=VenueImportService._parse_time(venue_data.get('close_time_fri', '21:00')),
            open_time_sat=VenueImportService._parse_time(venue_data.get('open_time_sat', '09:00')),
            close_time_sat=VenueImportService._parse_time(venue_data.get('close_time_sat', '21:00')),
            open_time_sun=VenueImportService._parse_time(venue_data.get('open_time_sun', '09:00')),
            close_time_sun=VenueImportService._parse_time(venue_data.get('close_time_sun', '21:00')),
            is_active=True
        )
        
        return venue
    
    @staticmethod
    def _update_venue(venue: Venue, venue_data: Dict[str, Any]):
        """更新场馆
        
        Args:
            venue: 场馆对象
            venue_data: 场馆数据
        """
        # 更新基本信息
        if 'name' in venue_data:
            venue.name = venue_data['name']
        if 'address' in venue_data:
            venue.address = venue_data['address']
        if 'phone' in venue_data:
            venue.phone = venue_data['phone']
        if 'description' in venue_data:
            venue.description = venue_data['description']
        if 'capacity' in venue_data:
            venue.capacity = venue_data['capacity']
        
        # 更新开放时间
        time_fields = [
            'open_time_mon', 'close_time_mon',
            'open_time_tue', 'close_time_tue',
            'open_time_wed', 'close_time_wed',
            'open_time_thu', 'close_time_thu',
            'open_time_fri', 'close_time_fri',
            'open_time_sat', 'close_time_sat',
            'open_time_sun', 'close_time_sun'
        ]
        
        for field in time_fields:
            if field in venue_data:
                setattr(venue, field, VenueImportService._parse_time(venue_data[field]))
    
    @staticmethod
    async def _import_facilities(db: AsyncSession, venue: Venue, facilities: List[Dict[str, Any]]):
        """汇入场馆设施
        
        Args:
            db: 数据库会话
            venue: 场馆对象
            facilities: 设施数据列表
        """
        from sqlalchemy import select
        
        # 获取现有设施
        query = select(VenueFacility).where(VenueFacility.venue_id == venue.id)
        result = await db.execute(query)
        existing_facilities = {f.name: f for f in result.scalars().all()}
        
        # 处理设施数据
        for facility_data in facilities:
            name = facility_data.get('name')
            if not name:
                continue
            
            if name in existing_facilities:
                # 更新现有设施
                facility = existing_facilities[name]
                facility.description = facility_data.get('description', facility.description)
                facility.is_active = facility_data.get('is_active', True)
            else:
                # 创建新设施
                facility = VenueFacility(
                    venue_id=venue.id,
                    name=name,
                    description=facility_data.get('description', ''),
                    is_active=facility_data.get('is_active', True)
                )
                db.add(facility)
    
    @staticmethod
    def _parse_time(time_str: str) -> str:
        """解析时间字符串
        
        Args:
            time_str: 时间字符串，格式为 'HH:MM'
            
        Returns:
            时间对象
        """
        from datetime import time
        try:
            hours, minutes = map(int, time_str.split(':'))
            return time(hours, minutes)
        except:
            return time(9, 0)  # 默认时间
    
    @staticmethod
    async def import_batch_venues(db: AsyncSession, venues_data: List[Dict[str, Any]]) -> List[Venue]:
        """批量汇入场馆数据
        
        Args:
            db: 数据库会话
            venues_data: 场馆数据列表
            
        Returns:
            导入的场馆对象列表
        """
        imported_venues = []
        
        for venue_data in venues_data:
            try:
                venue = await VenueImportService.import_venue_data(db, venue_data)
                imported_venues.append(venue)
            except Exception as e:
                print(f'导入场馆数据失败: {e}')
                continue
        
        return imported_venues

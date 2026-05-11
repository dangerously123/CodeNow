from typing import List, Dict, Any
from sqlalchemy.ext.asyncio import AsyncSession
from app.models.venue import Venue
from app.services.venue_type_service import VenueTypeService


class VenueSyncService:
    @staticmethod
    async def get_venue_config(db: AsyncSession, venue_type: str) -> Dict[str, Any]:
        """获取场馆配置信息
        
        Args:
            db: 数据库会话
            venue_type: 场馆类型
            
        Returns:
            场馆配置信息
        """
        # 验证场馆类型
        valid_types = [t['value'] for t in VenueTypeService.get_supported_venue_types()]
        if venue_type not in valid_types:
            raise ValueError(f'不支持的场馆类型: {venue_type}')
        
        # 查询场馆信息
        from sqlalchemy import select
        query = select(Venue).where(
            Venue.venue_type == venue_type,
            Venue.is_active == True
        )
        result = await db.execute(query)
        venue = result.scalar_one_or_none()
        
        # 获取场馆类型配置
        type_config = VenueTypeService.get_venue_type_config(venue_type)
        
        # 构建配置信息
        config = {
            'venue_type': venue_type,
            'venue_name': venue.name if venue else type_config['name'],
            'time_intervals': type_config['time_slot_interval'],  # 时间段间隔（分钟）
            'service_hours': {
                'start': 9.0,  # 默认开始时间 09:00
                'end': 21.0    # 默认结束时间 21:00
            },
            'default_duration': type_config['default_duration'],  # 默认预约时长（分钟）
            'min_duration': type_config['min_duration'],          # 最短预约时长（分钟）
            'max_duration': type_config['max_duration'],          # 最长预约时长（分钟）
            'capacity': venue.capacity if venue else type_config['default_capacity'],
            'features': type_config['features'],
            'special_rules': type_config['special_rules']
        }
        
        # 如果场馆存在，使用场馆的开放时间
        if venue:
            # 计算平均开放时间
            open_times = []
            close_times = []
            
            for day in ['mon', 'tue', 'wed', 'thu', 'fri', 'sat', 'sun']:
                open_time = getattr(venue, f'open_time_{day}')
                close_time = getattr(venue, f'close_time_{day}')
                
                if open_time:
                    open_hours = open_time.hour + open_time.minute / 60
                    open_times.append(open_hours)
                
                if close_time:
                    close_hours = close_time.hour + close_time.minute / 60
                    close_times.append(close_hours)
            
            # 使用平均开放时间
            if open_times:
                config['service_hours']['start'] = sum(open_times) / len(open_times)
            if close_times:
                config['service_hours']['end'] = sum(close_times) / len(close_times)
        
        return config
    
    @staticmethod
    async def get_all_venue_configs(db: AsyncSession) -> List[Dict[str, Any]]:
        """获取所有场馆的配置信息
        
        Args:
            db: 数据库会话
            
        Returns:
            所有场馆的配置信息列表
        """
        configs = []
        
        # 获取所有支持的场馆类型
        venue_types = VenueTypeService.get_supported_venue_types()
        
        for venue_type_info in venue_types:
            venue_type = venue_type_info['value']
            try:
                config = await VenueSyncService.get_venue_config(db, venue_type)
                configs.append(config)
            except Exception as e:
                print(f'获取场馆配置失败 {venue_type}: {e}')
                continue
        
        return configs
    
    @staticmethod
    async def validate_venue_data(venue_data: Dict[str, Any]) -> bool:
        """验证场馆数据的一致性
        
        Args:
            venue_data: 场馆数据
            
        Returns:
            是否有效
        """
        # 验证必填字段
        required_fields = ['type', 'name']
        for field in required_fields:
            if field not in venue_data:
                return False
        
        # 验证场馆类型
        valid_types = [t['value'] for t in VenueTypeService.get_supported_venue_types()]
        if venue_data['type'] not in valid_types:
            return False
        
        # 验证开放时间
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
                time_str = venue_data[field]
                if not VenueSyncService._validate_time_format(time_str):
                    return False
        
        return True
    
    @staticmethod
    def _validate_time_format(time_str: str) -> bool:
        """验证时间格式
        
        Args:
            time_str: 时间字符串，格式为 'HH:MM'
            
        Returns:
            是否有效
        """
        from datetime import time
        try:
            hours, minutes = map(int, time_str.split(':'))
            if 0 <= hours < 24 and 0 <= minutes < 60:
                return True
            return False
        except:
            return False
    
    @staticmethod
    async def sync_venue_data(db: AsyncSession, venue_data: Dict[str, Any]) -> Dict[str, Any]:
        """同步场馆数据
        
        Args:
            db: 数据库会话
            venue_data: 场馆数据
            
        Returns:
            同步结果
        """
        # 验证数据
        if not VenueSyncService.validate_venue_data(venue_data):
            return {'success': False, 'message': 'Invalid venue data'}
        
        try:
            # 导入场馆数据
            from app.services.venue_import_service import VenueImportService
            venue = await VenueImportService.import_venue_data(db, venue_data)
            
            return {
                'success': True,
                'message': 'Venue data synced successfully',
                'venue_id': venue.id
            }
        except Exception as e:
            return {
                'success': False,
                'message': f'Failed to sync venue data: {str(e)}'
            }

from typing import Dict, Any, List
from sqlalchemy.ext.asyncio import AsyncSession
from app.models.venue import Venue
from app.models.reservation import Reservation


class VenueTypeService:
    @staticmethod
    def get_venue_type_config(venue_type: str) -> Dict[str, Any]:
        """获取场馆类型的配置
        
        Args:
            venue_type: 场馆类型
            
        Returns:
            场馆类型配置
        """
        configs = {
            'pingpong': {
                'name': '乒乓球场',
                'default_duration': 60,  # 默认1小时
                'min_duration': 30,      # 最短30分钟
                'max_duration': 180,     # 最长3小时
                'time_slot_interval': 30, # 时间段间隔30分钟
                'capacity_unit': '球桌',
                'default_capacity': 4,    # 默认4张球桌
                'features': ['球桌', '球拍', '球'],
                'special_rules': [
                    '每桌最多4人',
                    '需自带球拍或租赁'
                ]
            },
            'badminton': {
                'name': '羽毛球场',
                'default_duration': 60,  # 默认1小时
                'min_duration': 30,      # 最短30分钟
                'max_duration': 180,     # 最长3小时
                'time_slot_interval': 30, # 时间段间隔30分钟
                'capacity_unit': '场地',
                'default_capacity': 2,    # 默认2个场地
                'features': ['场地', '球拍', '球'],
                'special_rules': [
                    '每场地最多4人',
                    '需自带球拍或租赁'
                ]
            },
            'barber': {
                'name': '理发店',
                'default_duration': 30,  # 默认30分钟
                'min_duration': 15,      # 最短15分钟
                'max_duration': 120,     # 最长2小时
                'time_slot_interval': 15, # 时间段间隔15分钟
                'capacity_unit': '理发师',
                'default_capacity': 3,    # 默认3个理发师
                'features': ['剪发', '染发', '烫发'],
                'special_rules': [
                    '需提前15分钟到店',
                    '染发烫发需预约更长时间'
                ]
            },
            'basketball': {
                'name': '篮球场',
                'default_duration': 60,
                'min_duration': 30,
                'max_duration': 180,
                'time_slot_interval': 30,
                'capacity_unit': '场地',
                'default_capacity': 2,
                'features': ['篮球场地', '篮球'],
                'special_rules': [
                    '每场地最多10人',
                    '请穿运动鞋'
                ]
            },
            'football': {
                'name': '足球场',
                'default_duration': 90,
                'min_duration': 30,
                'max_duration': 180,
                'time_slot_interval': 30,
                'capacity_unit': '场地',
                'default_capacity': 2,
                'features': ['足球场地', '足球'],
                'special_rules': [
                    '每场地最多22人',
                    '请穿足球鞋'
                ]
            },
            'swimming': {
                'name': '游泳馆',
                'default_duration': 60,
                'min_duration': 30,
                'max_duration': 180,
                'time_slot_interval': 30,
                'capacity_unit': '泳道',
                'default_capacity': 8,
                'features': ['泳池', '更衣室', '淋浴'],
                'special_rules': [
                    '请佩戴泳帽',
                    '禁止跳水'
                ]
            },
            'tennis': {
                'name': '网球场',
                'default_duration': 60,
                'min_duration': 30,
                'max_duration': 180,
                'time_slot_interval': 30,
                'capacity_unit': '场地',
                'default_capacity': 2,
                'features': ['网球场地', '网球'],
                'special_rules': [
                    '每场地最多4人',
                    '需自带球拍或租赁'
                ]
            },
            'gym': {
                'name': '健身房',
                'default_duration': 60,
                'min_duration': 30,
                'max_duration': 180,
                'time_slot_interval': 30,
                'capacity_unit': '器械',
                'default_capacity': 20,
                'features': ['跑步机', '力量器械', '自由重量'],
                'special_rules': [
                    '请穿运动鞋',
                    '使用器械后归位'
                ]
            },
            'table_tennis': {
                'name': '台球室',
                'default_duration': 60,
                'min_duration': 30,
                'max_duration': 180,
                'time_slot_interval': 30,
                'capacity_unit': '球台',
                'default_capacity': 4,
                'features': ['台球桌', '台球'],
                'special_rules': [
                    '每台最多4人',
                    '禁止抽烟'
                ]
            },
            'beauty': {
                'name': '美容室',
                'default_duration': 60,
                'min_duration': 30,
                'max_duration': 120,
                'time_slot_interval': 30,
                'capacity_unit': '美容师',
                'default_capacity': 3,
                'features': ['美容床', '护肤产品', '仪器'],
                'special_rules': [
                    '需提前预约',
                    '请保持安静'
                ]
            },
            'massage': {
                'name': '按摩室',
                'default_duration': 60,
                'min_duration': 30,
                'max_duration': 120,
                'time_slot_interval': 30,
                'capacity_unit': '按摩师',
                'default_capacity': 3,
                'features': ['按摩床', '按摩油', '热敷'],
                'special_rules': [
                    '需提前预约',
                    '请保持安静'
                ]
            },
            'laundry': {
                'name': '洗衣房',
                'default_duration': 30,
                'min_duration': 15,
                'max_duration': 120,
                'time_slot_interval': 15,
                'capacity_unit': '洗衣机',
                'default_capacity': 6,
                'features': ['洗衣机', '烘干机', '洗衣液'],
                'special_rules': [
                    '请自带洗衣液',
                    '洗完及时取走'
                ]
            },
            'reading': {
                'name': '阅览室',
                'default_duration': 60,
                'min_duration': 30,
                'max_duration': 180,
                'time_slot_interval': 30,
                'capacity_unit': '座位',
                'default_capacity': 20,
                'features': ['图书', '桌椅', 'WiFi'],
                'special_rules': [
                    '保持安静',
                    '禁止吃东西'
                ]
            },
            'meeting': {
                'name': '会议室',
                'default_duration': 60,
                'min_duration': 30,
                'max_duration': 180,
                'time_slot_interval': 30,
                'capacity_unit': '座位',
                'default_capacity': 10,
                'features': ['会议桌', '投影', '白板'],
                'special_rules': [
                    '需提前预约',
                    '会后请整理'
                ]
            },
            'activity': {
                'name': '活动室',
                'default_duration': 90,
                'min_duration': 30,
                'max_duration': 180,
                'time_slot_interval': 30,
                'capacity_unit': '人',
                'default_capacity': 50,
                'features': ['音响', '投影', '桌椅'],
                'special_rules': [
                    '需提前预约',
                    '保持场地整洁'
                ]
            },
            'classroom': {
                'name': '教室',
                'default_duration': 90,
                'min_duration': 30,
                'max_duration': 180,
                'time_slot_interval': 30,
                'capacity_unit': '座位',
                'default_capacity': 25,
                'features': ['课桌', '黑板', '投影'],
                'special_rules': [
                    '需提前预约',
                    '保持安静'
                ]
            },
            'music': {
                'name': '音乐室',
                'default_duration': 60,
                'min_duration': 30,
                'max_duration': 180,
                'time_slot_interval': 30,
                'capacity_unit': '房间',
                'default_capacity': 4,
                'features': ['钢琴', '音响', '麦克风'],
                'special_rules': [
                    '保持安静，请勿大声喧哗',
                    '爱护乐器设备'
                ]
            },
            'dance': {
                'name': '舞蹈室',
                'default_duration': 60,
                'min_duration': 30,
                'max_duration': 180,
                'time_slot_interval': 30,
                'capacity_unit': '房间',
                'default_capacity': 15,
                'features': ['镜子', '把杆', '音响'],
                'special_rules': [
                    '请穿舞蹈鞋',
                    '保持场地整洁'
                ]
            },
            'zixishi': {
                'name': '自习室',
                'default_duration': 60,
                'min_duration': 30,
                'max_duration': 240,
                'time_slot_interval': 30,
                'capacity_unit': '座位',
                'default_capacity': 10,
                'features': ['桌椅', 'WiFi', '台灯'],
                'special_rules': [
                    '保持安静',
                    '禁止吃东西'
                ]
            }
        }
        return configs.get(venue_type, {
            'name': '未知场馆',
            'default_duration': 60,
            'min_duration': 30,
            'max_duration': 180,
            'time_slot_interval': 30,
            'capacity_unit': '人',
            'default_capacity': 1,
            'features': [],
            'special_rules': []
        })
    
    @staticmethod
    async def get_venue_by_type(db: AsyncSession, venue_type: str) -> Venue:
        """根据场馆类型获取场馆信息
        
        Args:
            db: 数据库会话
            venue_type: 场馆类型
            
        Returns:
            场馆对象
        """
        from sqlalchemy import select
        query = select(Venue).where(
            Venue.type == venue_type,
            Venue.is_active == True
        )
        result = await db.execute(query)
        return result.scalar_one_or_none()
    
    @staticmethod
    async def create_default_venue(db: AsyncSession, venue_type: str) -> Venue:
        """创建默认场馆
        
        Args:
            db: 数据库会话
            venue_type: 场馆类型
            
        Returns:
            场馆对象
        """
        from app.api.v1.venue import get_default_venue_name
        from datetime import time
        
        config = VenueTypeService.get_venue_type_config(venue_type)
        
        venue = Venue(
            name=get_default_venue_name(venue_type),
            type=venue_type,
            address="",
            phone="",
            description=f"{config['name']}，提供{', '.join(config['features'])}等服务",
            capacity=config['default_capacity'],
            open_time_mon=time(9, 0),
            close_time_mon=time(21, 0),
            open_time_tue=time(9, 0),
            close_time_tue=time(21, 0),
            open_time_wed=time(9, 0),
            close_time_wed=time(21, 0),
            open_time_thu=time(9, 0),
            close_time_thu=time(21, 0),
            open_time_fri=time(9, 0),
            close_time_fri=time(21, 0),
            open_time_sat=time(9, 0),
            close_time_sat=time(21, 0),
            open_time_sun=time(9, 0),
            close_time_sun=time(21, 0),
            is_active=True
        )
        
        db.add(venue)
        await db.commit()
        await db.refresh(venue)
        
        return venue
    
    @staticmethod
    def validate_reservation(venue_type: str, duration: int) -> bool:
        """验证预约是否符合场馆类型的规则
        
        Args:
            venue_type: 场馆类型
            duration: 预约时长（分钟）
            
        Returns:
            是否有效
        """
        config = VenueTypeService.get_venue_type_config(venue_type)
        return config['min_duration'] <= duration <= config['max_duration']
    
    @staticmethod
    def get_supported_venue_types() -> List[Dict[str, Any]]:
        """获取支持的场馆类型列表
        
        Returns:
            场馆类型列表
        """
        types = [
            {
                'value': 'pingpong',
                'label': '乒乓球场',
                'icon': '🏓'
            },
            {
                'value': 'badminton',
                'label': '羽毛球场',
                'icon': '🏸'
            },
            {
                'value': 'barber',
                'label': '理发店',
                'icon': '💈'
            },
            {
                'value': 'basketball',
                'label': '篮球场',
                'icon': '🏀'
            },
            {
                'value': 'football',
                'label': '足球场',
                'icon': '⚽'
            },
            {
                'value': 'swimming',
                'label': '游泳馆',
                'icon': '🏊'
            },
            {
                'value': 'tennis',
                'label': '网球场',
                'icon': '🎾'
            },
            {
                'value': 'gym',
                'label': '健身房',
                'icon': '💪'
            },
            {
                'value': 'table_tennis',
                'label': '台球室',
                'icon': '🎱'
            },
            {
                'value': 'beauty',
                'label': '美容室',
                'icon': '💅'
            },
            {
                'value': 'massage',
                'label': '按摩室',
                'icon': '✋'
            },
            {
                'value': 'laundry',
                'label': '洗衣房',
                'icon': '🧺'
            },
            {
                'value': 'reading',
                'label': '阅览室',
                'icon': '📚'
            },
            {
                'value': 'meeting',
                'label': '会议室',
                'icon': '👥'
            },
            {
                'value': 'activity',
                'label': '活动室',
                'icon': '🎉'
            },
            {
                'value': 'classroom',
                'label': '教室',
                'icon': '📖'
            },
            {
                'value': 'music',
                'label': '音乐室',
                'icon': '🎹'
            },
            {
                'value': 'dance',
                'label': '舞蹈室',
                'icon': '💃'
            },
            {
                'value': 'zixishi',
                'label': '自习室',
                'icon': '📝'
            }
        ]
        return types

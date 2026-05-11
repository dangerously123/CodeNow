from datetime import datetime, time, timedelta
from typing import List, Dict, Any
from sqlalchemy.ext.asyncio import AsyncSession
from app.models.venue import Venue
from app.models.reservation import Reservation
from sqlalchemy import and_


class TimeSlotService:
    @staticmethod
    async def get_venue_open_time(db: AsyncSession, venue_type: str, day_of_week: int) -> tuple[time, time]:
        """获取场馆指定日期的开放时间
        
        Args:
            db: 数据库会话
            venue_type: 场馆类型
            day_of_week: 星期几 (0=周一, 6=周日)
            
        Returns:
            (open_time, close_time) 元组，如果场馆不存在返回默认时间 (09:00, 21:00)
        """
        from sqlalchemy import select
        query = select(Venue).where(
            Venue.venue_type == venue_type,
            Venue.is_active == True
        )
        result = await db.execute(query)
        venue = result.scalar_one_or_none()
        
        if not venue:
            print(f"警告：未找到场馆类型 '{venue_type}'，使用默认时间")
            return time(9, 0), time(21, 0)
        
        day_mapping = {
            0: ('open_time_mon', 'close_time_mon'),
            1: ('open_time_tue', 'close_time_tue'),
            2: ('open_time_wed', 'close_time_wed'),
            3: ('open_time_thu', 'close_time_thu'),
            4: ('open_time_fri', 'close_time_fri'),
            5: ('open_time_sat', 'close_time_sat'),
            6: ('open_time_sun', 'close_time_sun')
        }
        
        open_field, close_field = day_mapping.get(day_of_week, ('open_time_mon', 'close_time_mon'))
        open_time = getattr(venue, open_field)
        close_time = getattr(venue, close_field)
        
        if not open_time or not close_time:
            print(f"警告：场馆 '{venue_type}' 的开放时间未设置，使用默认时间")
            return time(9, 0), time(21, 0)
        
        return open_time, close_time
    
    @staticmethod
    def generate_time_slots(open_time: time, close_time: time, duration_minutes: int = 60) -> List[str]:
        """生成时间段列表
        
        Args:
            open_time: 开始时间
            close_time: 结束时间
            duration_minutes: 每个时间段的时长（分钟）
            
        Returns:
            时间段列表，格式为 ['09:00-10:00', '10:00-11:00', ...]
        """
        slots = []
        
        # 转换为datetime对象进行计算
        base_date = datetime.now().date()
        current_time = datetime.combine(base_date, open_time)
        end_time = datetime.combine(base_date, close_time)
        
        while current_time + timedelta(minutes=duration_minutes) <= end_time:
            slot_start = current_time.time()
            slot_end = (current_time + timedelta(minutes=duration_minutes)).time()
            slot_str = f"{slot_start.strftime('%H:%M')}-{slot_end.strftime('%H:%M')}"
            slots.append(slot_str)
            current_time += timedelta(minutes=duration_minutes)
        
        return slots
    
    @staticmethod
    async def get_all_time_slots(
        db: AsyncSession, 
        venue_type: str, 
        reservation_date: datetime.date, 
        duration_minutes: int = 60
    ) -> List[dict]:
        """获取指定日期的所有时间段及占用状态
        
        Args:
            db: 数据库会话
            venue_type: 场馆类型
            reservation_date: 预约日期
            duration_minutes: 预约时长（分钟）
            
        Returns:
            时间段列表，每个元素包含时间段和占用状态
        """
        day_of_week = reservation_date.weekday()
        
        open_time, close_time = await TimeSlotService.get_venue_open_time(
            db, venue_type, day_of_week
        )
        
        all_slots = TimeSlotService.generate_time_slots(
            open_time, close_time, duration_minutes
        )
        
        occupied_intervals = await TimeSlotService.get_occupied_time_intervals(
            db, venue_type, reservation_date
        )
        
        result = []
        for slot in all_slots:
            slot_start_str, slot_end_str = slot.split('-')
            slot_start = datetime.strptime(slot_start_str, '%H:%M').time()
            slot_end = datetime.strptime(slot_end_str, '%H:%M').time()
            
            slot_start_dt = datetime.combine(reservation_date, slot_start)
            slot_end_dt = datetime.combine(reservation_date, slot_end)
            
            is_occupied = False
            for occ_start, occ_end in occupied_intervals:
                occ_start_dt = datetime.combine(reservation_date, occ_start)
                occ_end_dt = datetime.combine(reservation_date, occ_end)
                
                if slot_start_dt < occ_end_dt and slot_end_dt > occ_start_dt:
                    is_occupied = True
                    break
            
            result.append({
                'slot': slot,
                'is_occupied': is_occupied
            })
        
        return result
    
    @staticmethod
    async def get_available_time_slots(
        db: AsyncSession, 
        venue_type: str, 
        reservation_date: datetime.date, 
        duration_minutes: int = 60
    ) -> List[str]:
        """获取指定日期的可预约时间段
        
        Args:
            db: 数据库会话
            venue_type: 场馆类型
            reservation_date: 预约日期
            duration_minutes: 预约时长（分钟）
            
        Returns:
            可预约时间段列表
        """
        all_slots_info = await TimeSlotService.get_all_time_slots(
            db, venue_type, reservation_date, duration_minutes
        )
        
        return [slot_info['slot'] for slot_info in all_slots_info if not slot_info['is_occupied']]
    
    @staticmethod
    async def get_occupied_time_intervals(
        db: AsyncSession, 
        venue_type: str, 
        reservation_date: datetime.date
    ) -> List[tuple[time, time]]:
        """获取指定日期和场馆类型的已占用时间区间
        
        Args:
            db: 数据库会话
            venue_type: 场馆类型
            reservation_date: 预约日期
            
        Returns:
            已占用时间区间列表，每个元素是 (start_time, end_time) 元组
        """
        from sqlalchemy import select
        query = select(Reservation).where(
            and_(
                Reservation.service_type == venue_type,
                Reservation.reservation_date == reservation_date,
                Reservation.status.in_(["pending", "confirmed", "completed"])
            )
        )
        
        result = await db.execute(query)
        reservations = result.scalars().all()
        
        occupied_intervals = []
        for reservation in reservations:
            start_time = reservation.reservation_time
            duration_hours = reservation.service_duration
            
            start_datetime = datetime.combine(reservation_date, start_time)
            end_datetime = start_datetime + timedelta(hours=duration_hours)
            end_time = end_datetime.time()
            
            occupied_intervals.append((start_time, end_time))
        
        return occupied_intervals
    
    @staticmethod
    async def get_occupied_time_slots(
        db: AsyncSession, 
        venue_type: str, 
        reservation_date: datetime.date
    ) -> List[str]:
        """获取指定日期和场馆类型的已占用时间段（字符串格式）
        
        Args:
            db: 数据库会话
            venue_type: 场馆类型
            reservation_date: 预约日期
            
        Returns:
            已占用时间段列表
        """
        intervals = await TimeSlotService.get_occupied_time_intervals(db, venue_type, reservation_date)
        
        occupied_slots = []
        for start_time, end_time in intervals:
            slot_str = f"{start_time.strftime('%H:%M')}-{end_time.strftime('%H:%M')}"
            occupied_slots.append(slot_str)
        
        return occupied_slots
    
    @staticmethod
    def get_default_duration(venue_type: str) -> int:
        """获取不同场馆类型的默认预约时长（分钟）
        
        Args:
            venue_type: 场馆类型
            
        Returns:
            默认时长（分钟）
        """
        duration_mapping = {
            'pingpong': 60,      # 乒乓球场默认1小时
            'badminton': 60,     # 羽毛球场默认1小时
            'barber': 30         # 理发店默认30分钟
        }
        return duration_mapping.get(venue_type, 60)

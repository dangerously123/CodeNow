from datetime import datetime
from typing import List, Optional, Dict, Any
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import and_, or_
from sqlalchemy import select, join
from app.models.reservation import Reservation
from app.models.user import User
from app.schemas.reservation import ReservationCreate, ReservationUpdate, ReservationQueryParams
import csv
import io


class ReservationService:
    @staticmethod
    async def check_time_conflict(db: AsyncSession, service_type: str, reservation_date: datetime.date, start_time: datetime.time, duration_hours: float) -> bool:
        """检查时间冲突"""
        from datetime import datetime, timedelta
        
        # 计算结束时间
        start_datetime = datetime.combine(reservation_date, start_time)
        end_datetime = start_datetime + timedelta(hours=duration_hours)
        end_time = end_datetime.time()
        
        # 查询该服务类型在指定日期的所有有效预约
        query = select(Reservation).where(
            and_(
                Reservation.service_type == service_type,
                Reservation.reservation_date == reservation_date,
                Reservation.status.in_(["pending", "confirmed", "completed"])  # 只考虑有效状态的预约
            )
        )
        
        result = await db.execute(query)
        reservations = result.scalars().all()
        
        for reservation in reservations:
            # 计算现有预约的结束时间
            existing_start = reservation.reservation_time
            existing_duration = reservation.service_duration
            existing_start_datetime = datetime.combine(reservation_date, existing_start)
            existing_end_datetime = existing_start_datetime + timedelta(hours=existing_duration)
            existing_end = existing_end_datetime.time()
            
            # 检查时间冲突
            # 新预约的开始时间在现有预约的时间范围内
            if existing_start <= start_time < existing_end:
                return True
            # 新预约的结束时间在现有预约的时间范围内
            if existing_start < end_time <= existing_end:
                return True
            # 现有预约完全包含在新预约中
            if start_time <= existing_start and existing_end <= end_time:
                return True
        
        return False
    
    @staticmethod
    async def create_reservation(db: AsyncSession, reservation_data: ReservationCreate, user_id: int) -> Reservation:
        """创建预约"""
        from sqlalchemy.exc import IntegrityError
        
        # 解析时间字符串为time对象
        reservation_time = datetime.strptime(reservation_data.reservation_time, '%H:%M').time()
        
        try:
            # 检查时间冲突
            has_conflict = await ReservationService.check_time_conflict(
                db=db,
                service_type=reservation_data.service_type,
                reservation_date=reservation_data.reservation_date,
                start_time=reservation_time,
                duration_hours=reservation_data.service_duration
            )
            
            if has_conflict:
                from fastapi import HTTPException
                raise HTTPException(
                    status_code=409,
                    detail="Time slot already occupied"
                )
            
            db_reservation = Reservation(
                user_id=user_id,
                user_name=reservation_data.user_name,
                contact_phone=reservation_data.contact_phone,
                service_type=reservation_data.service_type,
                service_name=reservation_data.service_name,
                reservation_date=reservation_data.reservation_date,
                reservation_time=reservation_time,
                service_duration=reservation_data.service_duration,
                special_request=reservation_data.special_request,
                status="pending"
            )
            db.add(db_reservation)
            # 立即提交并刷新以获取ID和created_at
            await db.flush()
            await db.refresh(db_reservation)
            return db_reservation
        except IntegrityError:
            from fastapi import HTTPException
            raise HTTPException(
                status_code=409,
                detail="Reservation creation failed due to concurrent operation"
            )
        except Exception as e:
            raise
    
    @staticmethod
    async def create_reservations_batch(db: AsyncSession, reservations_data: List[ReservationCreate], user_id: int) -> List[Reservation]:
        """批量创建预约"""
        from sqlalchemy.exc import IntegrityError
        
        db_reservations = []
        
        # 先检查所有预约是否有时间冲突
        for reservation_data in reservations_data:
            # 解析时间字符串为time对象
            reservation_time = datetime.strptime(reservation_data.reservation_time, '%H:%M').time()
            
            # 检查时间冲突
            has_conflict = await ReservationService.check_time_conflict(
                db=db,
                service_type=reservation_data.service_type,
                reservation_date=reservation_data.reservation_date,
                start_time=reservation_time,
                duration_hours=reservation_data.service_duration
            )
            
            if has_conflict:
                from fastapi import HTTPException
                raise HTTPException(
                    status_code=409,
                    detail=f"Time slot {reservation_data.reservation_time} already occupied"
                )
        
        # 所有预约都没有冲突，开始创建
        for reservation_data in reservations_data:
            try:
                # 再次检查时间冲突（防止并发操作）
                reservation_time = datetime.strptime(reservation_data.reservation_time, '%H:%M').time()
                has_conflict = await ReservationService.check_time_conflict(
                    db=db,
                    service_type=reservation_data.service_type,
                    reservation_date=reservation_data.reservation_date,
                    start_time=reservation_time,
                    duration_hours=reservation_data.service_duration
                )
                
                if has_conflict:
                    from fastapi import HTTPException
                    raise HTTPException(
                        status_code=409,
                        detail=f"Time slot {reservation_data.reservation_time} already occupied"
                    )
                
                db_reservation = Reservation(
                    user_id=user_id,
                    user_name=reservation_data.user_name,
                    contact_phone=reservation_data.contact_phone,
                    service_type=reservation_data.service_type,
                    service_name=reservation_data.service_name,
                    reservation_date=reservation_data.reservation_date,
                    reservation_time=reservation_time,
                    service_duration=reservation_data.service_duration,
                    special_request=reservation_data.special_request,
                    status="pending"
                )
                db.add(db_reservation)
                # 立即提交并刷新以获取ID和created_at
                await db.flush()
                await db.refresh(db_reservation)
                db_reservations.append(db_reservation)
            except IntegrityError:
                from fastapi import HTTPException
                raise HTTPException(
                    status_code=409,
                    detail="Reservation creation failed due to concurrent operation"
                )
            except Exception as e:
                raise
        
        return db_reservations
    
    @staticmethod
    async def get_reservation_by_id(db: AsyncSession, reservation_id: int) -> Optional[Dict[str, Any]]:
        """根据ID获取预约"""
        query = select(
            Reservation,
            User.phone.label('user_phone')
        ).join(
            User, Reservation.user_id == User.id, isouter=True
        ).where(
            Reservation.id == reservation_id
        )
        
        result = await db.execute(query)
        row = result.first()
        if not row:
            return None
        
        reservation, user_phone = row
        # 转换为字典并添加用户手机号
        reservation_dict = {
            'id': reservation.id,
            'user_id': reservation.user_id,
            'user_name': reservation.user_name,
            'contact_phone': user_phone or reservation.contact_phone,  # 优先使用用户绑定的手机号
            'service_type': reservation.service_type,
            'service_name': reservation.service_name,
            'reservation_date': reservation.reservation_date,
            'reservation_time': reservation.reservation_time,
            'service_duration': reservation.service_duration,
            'special_request': reservation.special_request,
            'status': reservation.status,
            'created_at': reservation.created_at,
            'updated_at': reservation.updated_at
        }
        return reservation_dict
    
    @staticmethod
    async def get_reservations_by_user(db: AsyncSession, user_id: int) -> List[Dict[str, Any]]:
        """获取用户的所有预约"""
        query = select(
            Reservation,
            User.phone.label('user_phone')
        ).join(
            User, Reservation.user_id == User.id, isouter=True
        ).where(
            Reservation.user_id == user_id
        ).order_by(
            Reservation.reservation_date.desc()
        )
        
        result = await db.execute(query)
        reservations = []
        for reservation, user_phone in result:
            # 转换为字典并添加用户手机号
            reservation_dict = {
                'id': reservation.id,
                'user_id': reservation.user_id,
                'user_name': reservation.user_name,
                'contact_phone': user_phone or reservation.contact_phone,  # 优先使用用户绑定的手机号
                'service_type': reservation.service_type,
                'service_name': reservation.service_name,
                'reservation_date': reservation.reservation_date,
                'reservation_time': reservation.reservation_time,
                'service_duration': reservation.service_duration,
                'special_request': reservation.special_request,
                'status': reservation.status,
                'created_at': reservation.created_at,
                'updated_at': reservation.updated_at
            }
            reservations.append(reservation_dict)
        return reservations
    
    @staticmethod
    async def get_reservations_by_service(db: AsyncSession, service_type: str) -> List[Dict[str, Any]]:
        """根据服务类型获取预约"""
        query = select(
            Reservation,
            User.phone.label('user_phone')
        ).join(
            User, Reservation.user_id == User.id, isouter=True
        ).where(
            Reservation.service_type == service_type
        ).order_by(
            Reservation.reservation_date.desc()
        )
        
        result = await db.execute(query)
        reservations = []
        for reservation, user_phone in result:
            # 转换为字典并添加用户手机号
            reservation_dict = {
                'id': reservation.id,
                'user_id': reservation.user_id,
                'user_name': reservation.user_name,
                'contact_phone': user_phone or reservation.contact_phone,  # 优先使用用户绑定的手机号
                'service_type': reservation.service_type,
                'service_name': reservation.service_name,
                'reservation_date': reservation.reservation_date,
                'reservation_time': reservation.reservation_time,
                'service_duration': reservation.service_duration,
                'special_request': reservation.special_request,
                'status': reservation.status,
                'created_at': reservation.created_at,
                'updated_at': reservation.updated_at
            }
            reservations.append(reservation_dict)
        return reservations
    
    @staticmethod
    async def get_reservations(db: AsyncSession, params: ReservationQueryParams) -> List[Dict[str, Any]]:
        """多条件查询预约"""
        from sqlalchemy import func
        
        # 关联查询用户信息
        query = select(
            Reservation,
            User.phone.label('user_phone')
        ).join(
            User, Reservation.user_id == User.id, isouter=True
        )
        
        # 应用过滤条件
        if params.user_id:
            query = query.where(Reservation.user_id == params.user_id)
        if params.start_date:
            query = query.where(Reservation.reservation_date >= params.start_date)
        if params.end_date:
            query = query.where(Reservation.reservation_date <= params.end_date)
        if params.service_type:
            query = query.where(Reservation.service_type == params.service_type)
        if params.status:
            # 处理逗号分隔的多个状态
            if ',' in params.status:
                statuses = [s.strip() for s in params.status.split(',')]
                query = query.where(Reservation.status.in_(statuses))
            else:
                query = query.where(Reservation.status == params.status)
        
        # 应用排序和分页
        query = query.order_by(Reservation.reservation_date.desc(), Reservation.reservation_time.desc())
        query = query.offset(params.skip).limit(params.limit)
        
        result = await db.execute(query)
        reservations = []
        for reservation, user_phone in result:
            # 转换为字典并添加用户手机号
            reservation_dict = {
                'id': reservation.id,
                'user_id': reservation.user_id,
                'user_name': reservation.user_name,
                'contact_phone': user_phone or reservation.contact_phone,  # 优先使用用户绑定的手机号
                'service_type': reservation.service_type,
                'service_name': reservation.service_name,
                'reservation_date': reservation.reservation_date,
                'reservation_time': reservation.reservation_time,
                'service_duration': reservation.service_duration,
                'special_request': reservation.special_request,
                'status': reservation.status,
                'created_at': reservation.created_at,
                'updated_at': reservation.updated_at
            }
            reservations.append(reservation_dict)
        return reservations
    
    @staticmethod
    async def get_reservations_count(db: AsyncSession, params: ReservationQueryParams) -> int:
        """获取预约总数"""
        from sqlalchemy import func
        
        query = select(func.count(Reservation.id))
        
        # 应用过滤条件
        if params.user_id:
            query = query.where(Reservation.user_id == params.user_id)
        if params.start_date:
            query = query.where(Reservation.reservation_date >= params.start_date)
        if params.end_date:
            query = query.where(Reservation.reservation_date <= params.end_date)
        if params.service_type:
            query = query.where(Reservation.service_type == params.service_type)
        if params.status:
            # 处理逗号分隔的多个状态
            if ',' in params.status:
                statuses = [s.strip() for s in params.status.split(',')]
                query = query.where(Reservation.status.in_(statuses))
            else:
                query = query.where(Reservation.status == params.status)
        
        result = await db.execute(query)
        return result.scalar() or 0
    
    @staticmethod
    async def update_reservation(db: AsyncSession, reservation_id: int, reservation_update: ReservationUpdate) -> Optional[Dict[str, Any]]:
        """更新预约"""
        # 先获取预约信息
        reservation_info = await ReservationService.get_reservation_by_id(db, reservation_id)
        if not reservation_info:
            return None
        
        # 获取原始的预约对象
        result = await db.execute(select(Reservation).where(Reservation.id == reservation_id))
        db_reservation = result.scalars().first()
        if not db_reservation:
            return None
        
        # 更新字段
        if reservation_update.status:
            db_reservation.status = reservation_update.status
        if reservation_update.user_name:
            db_reservation.user_name = reservation_update.user_name
        if reservation_update.contact_phone:
            db_reservation.contact_phone = reservation_update.contact_phone
        if reservation_update.special_request is not None:
            db_reservation.special_request = reservation_update.special_request
        
        await db.commit()
        await db.refresh(db_reservation)
        
        # 更新后重新获取包含用户手机号的信息
        updated_reservation = await ReservationService.get_reservation_by_id(db, reservation_id)
        return updated_reservation
    
    @staticmethod
    async def cancel_reservation(db: AsyncSession, reservation_id: int) -> Optional[Dict[str, Any]]:
        """取消预约"""
        return await ReservationService.update_reservation(
            db, reservation_id, ReservationUpdate(status="cancelled")
        )
    
    @staticmethod
    async def export_reservations(db: AsyncSession, params: ReservationQueryParams) -> bytes:
        """导出预约数据为CSV格式"""
        reservations = await ReservationService.get_reservations(db, params)
        
        # 创建CSV文件
        output = io.StringIO()
        writer = csv.writer(output)
        
        # 写入表头
        writer.writerow([
            '预约ID', '用户ID', '用户姓名', '联系方式', '服务类型', '服务名称',
            '预约日期', '预约时间', '服务时长', '特殊需求', '状态', '创建时间', '更新时间'
        ])
        
        # 写入数据
        for reservation in reservations:
            writer.writerow([
                reservation['id'],
                reservation['user_id'],
                reservation['user_name'],
                reservation['contact_phone'],
                reservation['service_type'],
                reservation['service_name'],
                reservation['reservation_date'].strftime('%Y-%m-%d'),
                reservation['reservation_time'].strftime('%H:%M'),
                reservation['service_duration'],
                reservation['special_request'] or '',
                reservation['status'],
                reservation['created_at'].strftime('%Y-%m-%d %H:%M:%S'),
                reservation['updated_at'].strftime('%Y-%m-%d %H:%M:%S') if reservation['updated_at'] else ''
            ])
        
        return output.getvalue().encode('utf-8-sig')
    
    @staticmethod
    async def get_occupied_time_slots(db: AsyncSession, service_type: str, reservation_date: datetime.date) -> List[str]:
        """获取指定日期和服务类型的已占用时间段"""
        from datetime import datetime, timedelta
        
        # 打印调试信息
        print(f"获取已占用时间段: service_type={service_type}, date={reservation_date}")
        
        # 查询该服务类型在指定日期的所有有效预约
        query = select(Reservation).where(
            and_(
                Reservation.service_type == service_type,
                Reservation.reservation_date == reservation_date,
                Reservation.status.in_(["pending", "confirmed", "completed"])  # 只考虑有效状态的预约
            )
        )
        
        result = await db.execute(query)
        reservations = result.scalars().all()
        
        print(f"查询到的预约数量: {len(reservations)}")
        
        occupied_slots = []
        for reservation in reservations:
            # 打印预约详情
            print(f"预约: ID={reservation.id}, 时间={reservation.reservation_time}, 时长={reservation.service_duration}, 状态={reservation.status}")
            
            # 计算结束时间
            start_time = reservation.reservation_time
            duration_hours = reservation.service_duration
            
            # 转换为datetime对象进行计算
            start_datetime = datetime.combine(reservation_date, start_time)
            end_datetime = start_datetime + timedelta(hours=duration_hours)
            end_time = end_datetime.time()
            
            # 格式化时间段字符串
            slot_str = f"{start_time.strftime('%H:%M')}-{end_time.strftime('%H:%M')}"
            occupied_slots.append(slot_str)
        
        print(f"生成的已占用时间段: {occupied_slots}")
        return occupied_slots
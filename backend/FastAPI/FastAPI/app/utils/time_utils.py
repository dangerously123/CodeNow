from datetime import datetime, timezone, timedelta
from typing import Optional


def utc_to_beijing(utc_time: Optional[datetime]) -> Optional[datetime]:
    """
    将UTC时间转换为北京时间（UTC+8）
    
    Args:
        utc_time: UTC时间，如果为None则返回None
    
    Returns:
        北京时间（datetime对象，不含时区信息）
    """
    if utc_time is None:
        return None
    
    # 如果时间已经包含时区信息
    if utc_time.tzinfo is not None:
        # 获取UTC偏移量
        utc_offset = utc_time.utcoffset()
        if utc_offset is not None:
            # 如果已经是UTC时间（偏移量为0）
            if utc_offset == timedelta(0):
                beijing_time = utc_time + timedelta(hours=8)
                return beijing_time.replace(tzinfo=None)
            # 如果已经是北京时间（偏移量为+8小时）
            elif utc_offset == timedelta(hours=8):
                return utc_time.replace(tzinfo=None)
            # 其他时区，先转换为UTC
            else:
                utc_time = utc_time.astimezone(timezone.utc)
                beijing_time = utc_time + timedelta(hours=8)
                return beijing_time.replace(tzinfo=None)
        else:
            # tzinfo存在但utcoffset返回None，尝试转换
            try:
                utc_time = utc_time.astimezone(timezone.utc)
                beijing_time = utc_time + timedelta(hours=8)
                return beijing_time.replace(tzinfo=None)
            except:
                # 无法转换，假设已经是北京时间
                return utc_time.replace(tzinfo=None)
    
    # 不带时区信息的时间：
    # 数据库中存储的是UTC时间（服务器时区为UTC），需要转换为北京时间
    # 加上8小时转换为北京时间
    beijing_time = utc_time + timedelta(hours=8)
    return beijing_time


def utc_to_beijing_str(utc_time: Optional[datetime], format: str = "%Y-%m-%d %H:%M:%S") -> Optional[str]:
    """
    将UTC时间转换为北京时间字符串
    
    Args:
        utc_time: UTC时间，如果为None则返回None
        format: 输出格式，默认为 "%Y-%m-%d %H:%M:%S"（24小时制，包含秒）
    
    Returns:
        格式化的北京时间字符串（24小时制）
    """
    beijing_time = utc_to_beijing(utc_time)
    if beijing_time is None:
        return None
    return beijing_time.strftime(format)


def format_datetime(dt: Optional[datetime], format: str = "%Y-%m-%d %H:%M:%S") -> Optional[str]:
    """
    格式化datetime对象为字符串
    
    Args:
        dt: datetime对象，如果为None则返回None
        format: 输出格式，默认为 "%Y-%m-%d %H:%M:%S"（24小时制，包含秒）
    
    Returns:
        格式化的时间字符串（24小时制）
    """
    if dt is None:
        return None
    return dt.strftime(format)


def ensure_beijing_time(dt: Optional[datetime]) -> Optional[datetime]:
    """
    确保时间为北京时间，处理各种输入情况
    
    Args:
        dt: 输入时间，可以是带时区的UTC时间、不带时区的UTC时间或其他
    
    Returns:
        北京时间（datetime对象，不含时区信息）
    """
    if dt is None:
        return None
    
    # 如果时间已经包含时区信息
    if dt.tzinfo is not None:
        # 获取UTC偏移量（秒）
        utc_offset = dt.utcoffset()
        if utc_offset is not None:
            # 如果已经是UTC+8（北京时间），直接返回不带时区的时间
            if utc_offset == timedelta(hours=8):
                return dt.replace(tzinfo=None)
            # 如果是UTC时间，转换为北京时间
            elif utc_offset == timedelta(0):
                return (dt + timedelta(hours=8)).replace(tzinfo=None)
            # 其他时区，先转换为UTC再转换为北京时间
            else:
                utc_time = dt.astimezone(timezone.utc)
                return (utc_time + timedelta(hours=8)).replace(tzinfo=None)
    
    # 不带时区信息的时间，假设是UTC时间，转换为北京时间
    return dt + timedelta(hours=8)
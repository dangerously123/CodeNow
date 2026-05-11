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
    
    # 如果时间已经包含时区信息，转换为UTC
    if utc_time.tzinfo is not None:
        utc_time = utc_time.astimezone(timezone.utc)
    
    # 转换为北京时间（UTC+8）
    beijing_time = utc_time + timedelta(hours=8)
    
    # 返回不带时区信息的datetime对象
    return beijing_time.replace(tzinfo=None)


def utc_to_beijing_str(utc_time: Optional[datetime], format: str = "%Y-%m-%d %H:%M") -> Optional[str]:
    """
    将UTC时间转换为北京时间字符串
    
    Args:
        utc_time: UTC时间，如果为None则返回None
        format: 输出格式，默认为 "%Y-%m-%d %H:%M"
    
    Returns:
        格式化的北京时间字符串
    """
    beijing_time = utc_to_beijing(utc_time)
    if beijing_time is None:
        return None
    return beijing_time.strftime(format)


def format_datetime(dt: Optional[datetime], format: str = "%Y-%m-%d %H:%M") -> Optional[str]:
    """
    格式化datetime对象为字符串
    
    Args:
        dt: datetime对象，如果为None则返回None
        format: 输出格式，默认为 "%Y-%m-%d %H:%M"
    
    Returns:
        格式化的时间字符串
    """
    if dt is None:
        return None
    return dt.strftime(format)
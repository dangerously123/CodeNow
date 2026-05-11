"""端口配置管理"""

# 端口配置字典，用于统一管理不同角色的端口
PORT_CONFIG = {
    # 小程序端口
    "resident": {
        "name": "小程序-居民服务端口",
        "url": "http://localhost:3000/resident",
        "description": "微信小程序端的居民服务端口，提供报修、预约等基础功能"
    },
    "staff": {
        "name": "小程序-物业工作端口",
        "url": "http://localhost:3001/staff",
        "description": "微信小程序端的物业工作端口，提供工单处理、统计等功能"
    },
    "manager": {
        "name": "小程序-管理层端口",
        "url": "http://localhost:3002/manager",
        "description": "微信小程序端的管理层端口，提供审批、管理等功能"
    },
    "director": {
        "name": "小程序-管理层端口",
        "url": "http://localhost:3002/manager",
        "description": "微信小程序端的管理层端口，提供审批、管理等功能"
    },
    # PC后台管理系统
    "admin": {
        "name": "PC-后台管理系统",
        "url": "http://localhost:3003/admin",
        "description": "PC端的后台管理系统，提供系统配置、用户管理等功能"
    },
    "reception": {
        "name": "PC-后台管理系统",
        "url": "http://localhost:3003/admin",
        "description": "PC端的后台管理系统，总台接待人员使用"
    },
    "kitchen": {
        "name": "PC-后台管理系统",
        "url": "http://localhost:3003/admin",
        "description": "PC端的后台管理系统，后厨工作人员使用"
    }
}


def get_port_config(role: str) -> dict:
    """
    根据角色获取端口配置
    
    Args:
        role: 用户角色
    
    Returns:
        端口配置字典
    """
    return PORT_CONFIG.get(role, PORT_CONFIG["resident"])


def get_port_url(role: str) -> str:
    """
    根据角色获取端口URL
    
    Args:
        role: 用户角色
    
    Returns:
        端口URL
    """
    return get_port_config(role)["url"]


def get_port_name(role: str) -> str:
    """
    根据角色获取端口名称
    
    Args:
        role: 用户角色
    
    Returns:
        端口名称
    """
    return get_port_config(role)["name"]


def get_port_description(role: str) -> str:
    """
    根据角色获取端口描述
    
    Args:
        role: 用户角色
    
    Returns:
        端口描述
    """
    return get_port_config(role)["description"]

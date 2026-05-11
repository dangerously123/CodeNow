from typing import Dict, Set, List
from fastapi import WebSocket
import json
import asyncio
import logging
from datetime import datetime

logger = logging.getLogger(__name__)


class ConnectionManager:
    """WebSocket连接管理器"""
    
    def __init__(self):
        # 维护用户ID到WebSocket连接集合的映射
        # 格式: {user_id: {connection1, connection2, ...}}
        self.active_connections: Dict[int, Set[WebSocket]] = {}
        # 维护WebSocket连接到用户ID的反向映射，用于快速查找
        self.connection_to_user: Dict[WebSocket, int] = {}
        # 心跳检测任务
        self.heartbeat_task = None
    
    async def connect(self, websocket: WebSocket, user_id: int):
        """连接WebSocket"""
        await websocket.accept()
        if user_id not in self.active_connections:
            self.active_connections[user_id] = set()
        self.active_connections[user_id].add(websocket)
        self.connection_to_user[websocket] = user_id
        logger.info(f"用户 {user_id} 已连接，当前连接数: {len(self.active_connections[user_id])}")
        
        # 启动心跳检测任务（如果尚未启动）
        if not self.heartbeat_task or self.heartbeat_task.done():
            self.heartbeat_task = asyncio.create_task(self.heartbeat())
    
    def disconnect(self, websocket: WebSocket):
        """断开WebSocket连接"""
        if websocket in self.connection_to_user:
            user_id = self.connection_to_user[websocket]
            if user_id in self.active_connections:
                self.active_connections[user_id].discard(websocket)
                # 如果该用户没有连接了，删除该键
                if not self.active_connections[user_id]:
                    del self.active_connections[user_id]
            del self.connection_to_user[websocket]
            logger.info(f"用户 {user_id} 已断开连接")
    
    async def send_to_user(self, message: dict, user_id: int):
        """向特定用户的所有连接发送消息"""
        if user_id in self.active_connections:
            # 向所有连接发送消息
            disconnected = set()
            for connection in self.active_connections[user_id]:
                retries = 0
                max_retries = 3
                while retries < max_retries:
                    try:
                        await connection.send_json(message)
                        break
                    except Exception as e:
                        retries += 1
                        if retries >= max_retries:
                            # 记录断开的连接
                            disconnected.add(connection)
                            logger.error(f"向用户 {user_id} 发送消息失败: {str(e)}")
                        else:
                            # 等待一小段时间后重试
                            await asyncio.sleep(0.1)
            
            # 清理断开的连接
            for connection in disconnected:
                self.disconnect(connection)
    
    async def send_to_users(self, message: dict, user_ids: List[int]):
        """向多个用户发送消息"""
        for user_id in user_ids:
            await self.send_to_user(message, user_id)
    
    def get_connections_by_user(self, user_id: int) -> Set[WebSocket]:
        """按用户ID查询活跃连接"""
        return self.active_connections.get(user_id, set())
    
    async def get_connections_by_role(self, role_id: str, db) -> List[WebSocket]:
        """按角色ID批量查询相关用户连接"""
        from app.models.user import User, UserRole
        
        # 查询具有该角色的所有用户
        from sqlalchemy import select
        result = await db.execute(select(User.id).where(User.role == UserRole(role_id)))
        user_ids = [row[0] for row in result.all()]
        
        # 收集所有连接
        connections = []
        for user_id in user_ids:
            connections.extend(self.get_connections_by_user(user_id))
        
        return connections
    
    async def broadcast(self, message: dict):
        """向所有连接广播消息"""
        disconnected = set()
        for user_id, connections in self.active_connections.items():
            for connection in connections:
                retries = 0
                max_retries = 3
                while retries < max_retries:
                    try:
                        await connection.send_json(message)
                        break
                    except Exception as e:
                        retries += 1
                        if retries >= max_retries:
                            disconnected.add(connection)
                            logger.error(f"广播消息失败: {str(e)}")
                        else:
                            await asyncio.sleep(0.1)
        
        # 清理断开的连接
        for connection in disconnected:
            self.disconnect(connection)
    
    def get_connection_count(self, user_id: int) -> int:
        """获取特定用户的连接数"""
        if user_id in self.active_connections:
            return len(self.active_connections[user_id])
        return 0
    
    def get_total_connections(self) -> int:
        """获取总连接数"""
        total = 0
        for connections in self.active_connections.values():
            total += len(connections)
        return total
    
    async def heartbeat(self):
        """心跳检测机制，定期检查并清理僵尸连接"""
        while True:
            try:
                await asyncio.sleep(30)  # 每30秒检查一次
                disconnected = set()
                
                for user_id, connections in self.active_connections.items():
                    for connection in connections:
                        try:
                            await connection.send_json({"type": "heartbeat", "timestamp": datetime.now().isoformat()})
                        except Exception:
                            disconnected.add(connection)
                
                # 清理断开的连接
                for connection in disconnected:
                    self.disconnect(connection)
                
                logger.debug(f"心跳检测完成，当前总连接数: {self.get_total_connections()}")
            except Exception as e:
                logger.error(f"心跳检测失败: {str(e)}")
                await asyncio.sleep(30)
    
    def shutdown(self):
        """关闭连接管理器"""
        self.heartbeat_task.cancel()
        # 清理所有连接
        for user_id, connections in list(self.active_connections.items()):
            for connection in connections:
                try:
                    asyncio.create_task(connection.close())
                except Exception:
                    pass
        self.active_connections.clear()
        self.connection_to_user.clear()
        logger.info("连接管理器已关闭")


# 创建全局连接管理器实例
connection_manager = ConnectionManager()

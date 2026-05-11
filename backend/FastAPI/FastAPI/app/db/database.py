from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession, async_sessionmaker
from sqlalchemy.orm import declarative_base
from app.core.config import settings
import logging

# 配置日志
logger = logging.getLogger(__name__)

# MySQL连接配置
engine = create_async_engine(
    settings.DATABASE_URL,
    echo=settings.DEBUG,
    future=True,
    pool_size=10,  # 连接池大小
    max_overflow=20,  # 最大溢出连接数
    pool_pre_ping=True,  # 自动检测并处理失效连接
    connect_args={
        "charset": "utf8mb4",
        "use_unicode": True,
    }
)

AsyncSessionLocal = async_sessionmaker(
    engine,
    class_=AsyncSession,
    expire_on_commit=False,  # 避免提交后对象过期
    autocommit=False,
    autoflush=False
)

Base = declarative_base()


async def get_db():
    """
    数据库会话依赖注入函数
    
    Yields:
        AsyncSession: 数据库会话实例
    """
    session = AsyncSessionLocal()
    try:
        yield session
        # 成功执行时自动提交事务
        await session.commit()
    except Exception as e:
        # 发生异常时自动回滚事务
        await session.rollback()
        logger.error(f"Database error: {e}")
        # 重新抛出异常，让上层处理
        raise
    finally:
        # 确保在finally块中关闭会话
        await session.close()


async def init_db():
    """
    初始化数据库表结构
    """
    try:
        async with engine.begin() as conn:
            await conn.run_sync(Base.metadata.create_all)
        logger.info("Database initialized successfully")
    except Exception as e:
        logger.error(f"Failed to initialize database: {e}")
        raise

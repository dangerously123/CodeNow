from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import text
from app.db.database import get_db, engine
from app.core.config import settings
import asyncio
import time
import logging

router = APIRouter(tags=["数据库健康检查"])

logger = logging.getLogger(__name__)


@router.get("/db/health")
async def check_database_health(
    db: AsyncSession = Depends(get_db)
):
    """
    检查数据库健康状态
    """
    try:
        start_time = time.time()
        # 执行简单的SELECT查询以验证数据库连接
        result = await db.execute(text("SELECT 1 + 1 as result"))
        value = result.scalar()
        execution_time = time.time() - start_time
        
        return {
            "status": "healthy",
            "result": value,
            "execution_time_ms": round(execution_time * 1000, 2),
            "message": "Database connection test passed"
        }
    except Exception as e:
        logger.error(f"Database health check failed: {e}")
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail={
                "status": "unhealthy",
                "message": f"Database connection test failed: {str(e)}"
            }
        )


@router.get("/db/connection-stats")
async def get_connection_stats():
    """
    获取数据库连接池状态统计
    """
    try:
        # 连接池统计信息
        pool = engine.pool
        
        # 执行多次连接测试以获取更准确的统计
        test_results = []
        for i in range(5):
            start_time = time.time()
            try:
                async with engine.connect() as conn:
                    await conn.execute(text("SELECT 1"))
                test_results.append({
                    "success": True,
                    "time_ms": round((time.time() - start_time) * 1000, 2)
                })
            except Exception as e:
                test_results.append({
                    "success": False,
                    "error": str(e),
                    "time_ms": round((time.time() - start_time) * 1000, 2)
                })
            await asyncio.sleep(0.1)
        
        # 计算统计指标
        success_count = sum(1 for r in test_results if r["success"])
        failure_count = len(test_results) - success_count
        success_rate = (success_count / len(test_results)) * 100
        avg_response_time = sum(r["time_ms"] for r in test_results) / len(test_results)
        
        # 构建报告
        report = {
            "status": "healthy" if success_rate > 80 else "unhealthy",
            "connection_pool": {
                "pool_size": settings.DATABASE_POOL_SIZE if hasattr(settings, 'DATABASE_POOL_SIZE') else 10,
                "max_overflow": settings.DATABASE_MAX_OVERFLOW if hasattr(settings, 'DATABASE_MAX_OVERFLOW') else 20,
                "pool_pre_ping": True
            },
            "connection_tests": {
                "total_tests": len(test_results),
                "successful_connections": success_count,
                "failed_connections": failure_count,
                "success_rate_percent": round(success_rate, 2),
                "average_response_time_ms": round(avg_response_time, 2),
                "detailed_results": test_results
            },
            "connection_parameters": {
                "echo": settings.DEBUG,
                "future": True,
                "connect_args": {
                    "charset": "utf8mb4"
                }
            },
            "timestamp": time.strftime("%Y-%m-%d %H:%M:%S")
        }
        
        logger.info(f"Database connection stats: {report}")
        return report
        
    except Exception as e:
        logger.error(f"Failed to get connection stats: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail={
                "status": "error",
                "message": f"Failed to get connection stats: {str(e)}"
            }
        )


@router.get("/db/connection-leak-test")
async def test_connection_leak():
    """
    测试数据库连接泄漏
    """
    try:
        # 模拟多次数据库操作
        connections = []
        test_count = 50
        success_count = 0
        
        start_time = time.time()
        
        for i in range(test_count):
            try:
                async with engine.connect() as conn:
                    connections.append(conn)
                    await conn.execute(text("SELECT 1"))
                    success_count += 1
            except Exception as e:
                logger.warning(f"Connection {i+1} failed: {e}")
            
            # 每10个连接测试后等待一下
            if (i + 1) % 10 == 0:
                await asyncio.sleep(0.1)
        
        # 关闭所有连接
        for conn in connections:
            try:
                await conn.close()
            except Exception:
                pass
        
        execution_time = time.time() - start_time
        
        report = {
            "status": "healthy" if success_count == test_count else "warning",
            "test_count": test_count,
            "successful_connections": success_count,
            "failed_connections": test_count - success_count,
            "execution_time_ms": round(execution_time * 1000, 2),
            "average_time_per_connection_ms": round((execution_time * 1000) / test_count, 2),
            "message": "Connection leak test completed",
            "timestamp": time.strftime("%Y-%m-%d %H:%M:%S")
        }
        
        logger.info(f"Connection leak test: {report}")
        return report
        
    except Exception as e:
        logger.error(f"Connection leak test failed: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail={
                "status": "error",
                "message": f"Connection leak test failed: {str(e)}"
            }
        )


@router.get("/db/comprehensive-report")
async def get_comprehensive_db_report(
    db: AsyncSession = Depends(get_db)
):
    """
    生成全面的数据库连接状态报告
    """
    try:
        # 健康检查
        health_check = await check_database_health(db)
        
        # 连接统计
        connection_stats = await get_connection_stats()
        
        # 连接泄漏测试
        leak_test = await test_connection_leak()
        
        # 综合报告
        comprehensive_report = {
            "overall_status": "healthy" if all([
                health_check["status"] == "healthy",
                connection_stats["status"] == "healthy",
                leak_test["status"] == "healthy"
            ]) else "unhealthy",
            "health_check": health_check,
            "connection_stats": connection_stats,
            "connection_leak_test": leak_test,
            "database_config": {
                "url": "******"  # 隐藏敏感信息
            },
            "timestamp": time.strftime("%Y-%m-%d %H:%M:%S")
        }
        
        # 识别潜在问题
        issues = []
        if health_check["status"] != "healthy":
            issues.append("数据库连接健康检查失败")
        if connection_stats["status"] != "healthy":
            issues.append(f"连接池状态异常，成功率: {connection_stats['connection_tests']['success_rate_percent']}%")
        if leak_test["status"] != "healthy":
            issues.append("连接泄漏测试失败")
        
        if issues:
            comprehensive_report["issues"] = issues
            comprehensive_report["recommendations"] = [
                "检查数据库服务器状态",
                "验证数据库连接字符串",
                "调整连接池参数",
                "检查网络连接"
            ]
        
        logger.info("Comprehensive database report generated")
        return comprehensive_report
        
    except Exception as e:
        logger.error(f"Failed to generate comprehensive report: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail={
                "status": "error",
                "message": f"Failed to generate comprehensive report: {str(e)}"
            }
        )
from fastapi import APIRouter
from app.api.v1 import auth, home, staff, manager, announcements, feedbacks, notifications, orders, db_health, users, problem_feedbacks, reservations, restaurant, upload, venue, venue_types, venue_staff, food_safety, permission, statistics, entrances, data_backup, audit_logs

api_router = APIRouter()

# 注册各模块路由
api_router.include_router(auth.router, prefix="/auth", tags=["认证"])
api_router.include_router(home.router, prefix="/home", tags=["首页"])
api_router.include_router(staff.router, prefix="/staff", tags=["工作人员"])
api_router.include_router(manager.router, prefix="/manager", tags=["主任/科长"])
api_router.include_router(announcements.router, prefix="/announcements", tags=["公告"])
api_router.include_router(feedbacks.router, prefix="/feedbacks", tags=["反馈"])
api_router.include_router(problem_feedbacks.router, prefix="/problem-feedbacks", tags=["问题反馈"])
api_router.include_router(notifications.router, prefix="/notifications", tags=["通知"])
api_router.include_router(orders.router, prefix="/orders", tags=["工单"])
api_router.include_router(reservations.router, prefix="/reservations", tags=["预约"])
api_router.include_router(restaurant.router, prefix="/restaurant", tags=["餐厅管理"])
api_router.include_router(upload.router, prefix="/upload", tags=["上传"])
api_router.include_router(db_health.router, prefix="/db-health", tags=["数据库健康"])
api_router.include_router(users.router, prefix="/users", tags=["用户管理"])
api_router.include_router(venue.router, prefix="/venue", tags=["场馆管理"])
api_router.include_router(venue_types.router, prefix="", tags=["场馆类型管理"])
api_router.include_router(venue_staff.router, prefix="", tags=["场馆工作人员管理"])
api_router.include_router(food_safety.router, prefix="/food-safety", tags=["食品安全"])
api_router.include_router(permission.router, prefix="/permission", tags=["权限管理"])
api_router.include_router(statistics.router, prefix="/statistics", tags=["数据统计"])
api_router.include_router(entrances.router, prefix="/entrances", tags=["入口管理"])
api_router.include_router(data_backup.router, prefix="/backup", tags=["数据备份"])
api_router.include_router(audit_logs.router, prefix="/audit-logs", tags=["审计日志"])

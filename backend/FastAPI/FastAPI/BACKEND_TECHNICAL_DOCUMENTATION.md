# 马上办理综合服务平台后端技术文档

## 1. 系统架构概述

### 1.1 技术栈

| 分类 | 技术 | 版本 | 用途 |
| :--- | :--- | :--- | :--- |
| 框架 | FastAPI | 0.104.1 | 异步Web框架，提供高性能API服务 |
| 数据库 | MySQL | 8.0+ | 关系型数据库，存储系统数据 |
| ORM | SQLAlchemy | 2.0+ | 异步ORM，数据库操作抽象 |
| 认证 | JWT | - | 基于令牌的身份验证 |
| 密码加密 | bcrypt | - | 密码安全存储 |
| 实时通信 | WebSocket | - | 实时消息推送 |
| 数据验证 | Pydantic | 2.0+ | 数据模型验证 |
| 配置管理 | pydantic-settings | - | 应用配置管理 |

### 1.2 系统架构

马上办理综合服务平台采用分层架构设计，确保系统的可维护性、可扩展性和安全性。

```mermaid
flowchart TD
    A[客户端] --> B[API层]
    B --> C[服务层]
    C --> D[数据访问层]
    D --> E[数据库]
    B --> F[WebSocket服务]
    F --> A
    
    subgraph API层
        B1[认证接口]
        B2[反馈接口]
        B3[通知接口]
        B4[公告接口]
        B5[首页接口]
        B6[工单管理接口]
        B7[工作人员接口]
        B8[管理员接口]
    end
    
    subgraph 服务层
        C1[用户服务]
        C2[反馈服务]
        C3[通知服务]
        C4[公告服务]
        C5[状态机服务]
        C6[微信服务]
    end
    
    subgraph 数据访问层
        D1[数据库连接]
        D2[模型定义]
        D3[数据操作]
    end
```

### 1.3 核心特性

- **异步处理**：使用FastAPI和SQLAlchemy的异步特性，提高系统响应速度和并发处理能力
- **多角色权限控制**：基于JWT的RBAC权限模型，支持不同角色的权限管理
- **实时通信**：WebSocket实现实时消息推送，提升用户体验
- **地理位置支持**：集成腾讯地图，支持精确定位和地址解析
- **媒体文件处理**：支持图片和视频的上传、压缩和管理
- **完整的工单生命周期**：从提交到完成的全流程管理

## 2. 核心功能模块

### 2.1 用户认证模块

**功能描述**：负责用户登录、注册、身份验证和权限管理

**核心功能**：
- 账号密码登录
- 微信登录（支持一键登录）
- JWT令牌生成与验证
- 个人信息管理
- 角色切换功能

**实现细节**：
- 使用OAuth2PasswordBearer进行令牌验证
- 密码使用bcrypt加密存储
- 支持多因素认证（手机号/邮箱登录）
- 基于角色的访问控制（RBAC）

### 2.2 反馈工单模块

**功能描述**：处理用户提交的各类问题反馈和维修请求

**核心功能**：
- 工单提交（支持图片、视频附件）
- 工单列表查询（分页、状态筛选）
- 工单详情查看
- 工单状态更新
- 工单评论与回复
- 工单评价

**实现细节**：
- 支持腾讯地图精确定位
- 自动生成工单编号
- 基于状态机的工单流程管理
- 实时通知工单状态变化

### 2.3 通知模块

**功能描述**：管理系统通知和消息推送

**核心功能**：
- 通知列表查询
- 未读通知数量获取
- 通知标记已读
- 通知删除
- 工单状态变更通知

**实现细节**：
- 支持按类型筛选通知
- 实时通知推送
- 通知状态管理

### 2.4 公告模块

**功能描述**：管理社区公告和新闻

**核心功能**：
- 公告列表查询（分页）
- 最新公告获取
- 公告详情查看
- 公告管理（创建、编辑、删除）

**实现细节**：
- 支持置顶公告
- 按发布时间排序
- 权限控制（只有管理员可管理公告）

### 2.5 工作人员模块

**功能描述**：为物业工作人员提供工单处理功能

**核心功能**：
- 工作人员首页（今日统计、待处理工单）
- 工单列表（按状态筛选）
- 工单处理（接单、开始处理、完成）
- 工作统计（按日、周、月）

**实现细节**：
- 权限控制（只有工作人员可访问）
- 工单状态流转管理
- 工作量统计和绩效分析

### 2.6 管理员模块

**功能描述**：为管理层提供工单审批和管理功能

**核心功能**：
- 审批列表（按状态筛选）
- 工单审批（通过、驳回、转交）
- 派单管理
- 看板统计
- 工作人员管理

**实现细节**：
- 权限控制（只有管理员可访问）
- 工单批量操作
- 数据统计和分析

### 2.7 WebSocket服务

**功能描述**：提供实时通信能力，用于工单状态更新和消息推送

**核心功能**：
- 工单实时状态更新
- 实时消息推送
- 连接管理

**实现细节**：
- 基于FastAPI的WebSocket实现
- 连接池管理
- 消息广播机制

## 3. API接口规范

### 3.1 基础规范

**请求格式**：
- 所有API接口均使用RESTful风格
- 请求数据采用JSON格式
- 认证采用Bearer Token方式，在请求头中添加 `Authorization: Bearer {token}`

**响应格式**：
- 成功响应：
  ```json
  {
    "code": 200,
    "message": "success",
    "data": { /* 响应数据 */ }
  }
  ```
- 错误响应：
  ```json
  {
    "code": 400,
    "message": "错误信息",
    "data": null
  }
  ```

**错误码定义**：

| 错误码 | 描述 | 含义 |
| :--- | :--- | :--- |
| 200 | success | 操作成功 |
| 400 | Bad Request | 请求参数错误 |
| 401 | Unauthorized | 未授权，需要登录 |
| 403 | Forbidden | 禁止访问，权限不足 |
| 404 | Not Found | 资源不存在 |
| 500 | Internal Server Error | 服务器内部错误 |

### 3.2 认证接口

| 接口路径 | 方法 | 功能描述 | 请求参数 | 成功响应 |
| :--- | :--- | :--- | :--- | :--- |
| `/api/v1/auth/login` | POST | 账号密码登录 | `username`, `password` | `{"access_token": "...", "user": {...}}` |
| `/api/v1/auth/register` | POST | 用户注册 | `username`, `password`, `confirm_password`, `email`, `phone` | `{"message": "User registered successfully", "user_id": 1}` |
| `/api/v1/auth/profile` | GET | 获取个人信息 | 无 | `{"user": {...}}` |
| `/api/v1/auth/wechat/login` | POST | 微信登录 | `code` | `{"access_token": "...", "user": {...}}` |
| `/api/v1/auth/wechat/one-click-login` | POST | 微信一键登录 | `code`, `nickname`, `avatar_url` | `{"access_token": "...", "user": {...}}` |
| `/api/v1/auth/bind` | POST | 绑定用户信息 | `data` | `{"success": true, "message": "绑定成功"}` |
| `/api/v1/auth/forgot-password` | POST | 忘记密码 | `email` | `{"message": "Password reset email sent"}` |

### 3.3 反馈接口

| 接口路径 | 方法 | 功能描述 | 请求参数 | 成功响应 |
| :--- | :--- | :--- | :--- | :--- |
| `/api/v1/feedbacks` | POST | 创建反馈 | `type`, `title`, `description`, `location`, `contact`, `media_files` | `{"id": 1, "success": true}` |
| `/api/v1/feedbacks` | GET | 获取反馈列表 | `page`, `limit`, `status` | `{"items": [...], "total": 10}` |
| `/api/v1/feedbacks/{id}` | GET | 获取反馈详情 | 无 | `{"feedback": {...}}` |
| `/api/v1/feedbacks/{id}/timeline` | GET | 获取进度时间轴 | 无 | `[{"time": "...", "status": "...", "description": "..."}]` |
| `/api/v1/feedbacks/{id}/comments` | POST | 添加评论 | `content`, `media_urls` | `{"id": 1, "success": true}` |
| `/api/v1/feedbacks/{id}/status` | PUT | 更新反馈状态 | `status`, `reason` | `{"success": true, "message": "状态更新成功"}` |
| `/api/v1/feedbacks/upload` | POST | 上传文件 | `file` | `{"file_url": "...", "thumbnail_url": "..."}` |

### 3.4 通知接口

| 接口路径 | 方法 | 功能描述 | 请求参数 | 成功响应 |
| :--- | :--- | :--- | :--- | :--- |
| `/api/v1/notifications` | GET | 获取通知列表 | `page`, `limit`, `read` | `{"items": [...], "total": 5}` |
| `/api/v1/notifications/unread-count` | GET | 获取未读数量 | 无 | `{"total": 3}` |
| `/api/v1/notifications/mark-read` | POST | 标记已读 | `notification_ids` | `{"success": true, "message": "已标记3条通知为已读"}` |
| `/api/v1/notifications/{id}` | GET | 获取通知详情 | 无 | `{"notification": {...}}` |
| `/api/v1/notifications/{id}` | DELETE | 删除通知 | 无 | `{"message": "通知已删除"}` |

### 3.5 公告接口

| 接口路径 | 方法 | 功能描述 | 请求参数 | 成功响应 |
| :--- | :--- | :--- | :--- | :--- |
| `/api/v1/announcements/latest` | GET | 获取最新公告 | `limit` | `[{"id": 1, "title": "...", "summary": "...", "time": "..."}]` |
| `/api/v1/announcements` | GET | 获取公告列表 | `page`, `limit` | `{"items": [...], "total": 8}` |
| `/api/v1/announcements/{id}` | GET | 获取公告详情 | 无 | `{"announcement": {...}}` |
| `/api/v1/announcements/admin` | POST | 创建公告 | `title`, `content`, `summary`, `is_top` | `{"id": 1, "title": "..."}` |
| `/api/v1/announcements/admin/all` | GET | 获取所有公告 | `skip`, `limit`, `status` | `[{"id": 1, "title": "..."}]` |
| `/api/v1/announcements/admin/{id}` | PUT | 更新公告 | `title`, `content`, `summary`, `is_top`, `status` | `{"id": 1, "title": "..."}` |
| `/api/v1/announcements/admin/{id}` | DELETE | 删除公告 | 无 | `{"message": "公告已删除"}` |

### 3.6 工作人员接口

| 接口路径 | 方法 | 功能描述 | 请求参数 | 成功响应 |
| :--- | :--- | :--- | :--- | :--- |
| `/api/v1/staff/home` | GET | 获取工作人员首页数据 | 无 | `{"stats": {...}, "orders": [...]}` |
| `/api/v1/staff/orders` | GET | 获取工单列表 | `tab` | `{"items": [...], "total": 10}` |
| `/api/v1/staff/orders/{id}/accept` | POST | 接单 | 无 | `{"success": true, "message": "接单成功"}` |
| `/api/v1/staff/orders/{id}/start` | POST | 开始处理 | 无 | `{"success": true, "message": "开始处理"}` |
| `/api/v1/staff/orders/{id}/complete` | POST | 完成工单 | `solution`, `media_urls` | `{"success": true, "message": "工单已完成"}` |
| `/api/v1/staff/stats` | GET | 获取统计数据 | `period` | `{"stats": {...}}` |

### 3.7 管理员接口

| 接口路径 | 方法 | 功能描述 | 请求参数 | 成功响应 |
| :--- | :--- | :--- | :--- | :--- |
| `/api/v1/manager/approval` | GET | 获取审批列表 | `tab` | `{"items": [...], "total": 5}` |
| `/api/v1/manager/approval/{id}` | GET | 获取审批详情 | 无 | `{"feedback": {...}}` |
| `/api/v1/manager/approval/{id}/action` | POST | 审批操作 | `action`, `reason`, `transfer_to`, `assign_to` | `{"success": true, "message": "审批成功"}` |
| `/api/v1/manager/dashboard` | GET | 获取看板统计 | `period` | `{"stats": {...}}` |
| `/api/v1/manager/manage` | GET | 获取管理页面数据 | 无 | `{"staff": [...]}` |
| `/api/v1/manager/assign/{id}` | POST | 手动派单 | `staff_id` | `{"success": true, "message": "派单成功"}` |

### 3.8 首页接口

| 接口路径 | 方法 | 功能描述 | 请求参数 | 成功响应 |
| :--- | :--- | :--- | :--- | :--- |
| `/api/v1/home` | GET | 获取首页数据 | 无 | `{"app_info": {...}, "user": {...}, "core_services": [...], "announcements": [...], "unread_count": 3}` |
| `/api/v1/feedback-types` | GET | 获取事件分类 | 无 | `[{"value": "repair", "label": "水电维修"}]` |
| `/api/v1/switch-role` | POST | 角色切换 | `target_role`, `confirm` | `{"success": true, "message": "已切换到居民视角", "role": "resident", "path": "/pages/home/index"}` |
| `/api/v1/services` | GET | 获取服务页面数据 | 无 | `{"services": [...]}` |

## 4. 数据库设计

### 4.1 数据库表结构

#### 4.1.1 用户表 (`users`)

| 字段名 | 数据类型 | 约束 | 描述 |
| :--- | :--- | :--- | :--- |
| `id` | `INT` | `PRIMARY KEY, AUTO_INCREMENT` | 用户ID |
| `openid` | `VARCHAR(100)` | `UNIQUE, INDEX, NULL` | 微信OpenID |
| `unionid` | `VARCHAR(100)` | `UNIQUE, INDEX, NULL` | 微信UnionID |
| `username` | `VARCHAR(50)` | `UNIQUE, INDEX, NULL` | 用户名 |
| `password_hash` | `VARCHAR(255)` | `NULL` | 密码哈希 |
| `nickname` | `VARCHAR(100)` | `NULL` | 昵称 |
| `avatar_url` | `VARCHAR(500)` | `NULL` | 头像URL |
| `phone` | `VARCHAR(20)` | `UNIQUE, INDEX, NULL` | 手机号 |
| `email` | `VARCHAR(100)` | `UNIQUE, INDEX, NULL` | 邮箱 |
| `house_number` | `VARCHAR(50)` | `NULL` | 户号 |
| `employee_number` | `VARCHAR(50)` | `NULL` | 工号 |
| `building` | `VARCHAR(50)` | `NULL` | 楼栋 |
| `unit` | `VARCHAR(20)` | `NULL` | 单元 |
| `room` | `VARCHAR(20)` | `NULL` | 房间号 |
| `role` | `ENUM('resident', 'staff', 'manager', 'admin')` | `DEFAULT 'resident'` | 用户角色 |
| `status` | `ENUM('active', 'inactive', 'suspended')` | `DEFAULT 'inactive'` | 用户状态 |
| `is_first_login` | `BOOLEAN` | `DEFAULT TRUE` | 是否首次登录 |
| `binding_completed` | `BOOLEAN` | `DEFAULT FALSE` | 是否完成绑定 |
| `subscribe_notifications` | `BOOLEAN` | `DEFAULT TRUE` | 是否订阅通知 |
| `created_at` | `DATETIME` | `DEFAULT CURRENT_TIMESTAMP` | 创建时间 |
| `updated_at` | `DATETIME` | `ON UPDATE CURRENT_TIMESTAMP` | 更新时间 |
| `last_login_at` | `DATETIME` | `NULL` | 最后登录时间 |
| `is_active` | `BOOLEAN` | `DEFAULT TRUE` | 是否活跃 |

#### 4.1.2 反馈表 (`feedbacks`)

| 字段名 | 数据类型 | 约束 | 描述 |
| :--- | :--- | :--- | :--- |
| `id` | `INT` | `PRIMARY KEY, AUTO_INCREMENT` | 反馈ID |
| `feedback_no` | `VARCHAR(50)` | `UNIQUE, INDEX, NOT NULL` | 工单编号 |
| `user_id` | `INT` | `FOREIGN KEY (users.id), NOT NULL` | 提交用户ID |
| `type` | `ENUM('repair', 'sanitation', 'safety', 'road_safety', 'greening', 'equipment', 'noise', 'other')` | `NOT NULL` | 问题类型 |
| `title` | `VARCHAR(200)` | `NOT NULL` | 问题标题 |
| `description` | `TEXT` | `NOT NULL` | 问题描述 |
| `latitude` | `FLOAT` | `NULL` | 纬度（WGS84） |
| `longitude` | `FLOAT` | `NULL` | 经度（WGS84） |
| `lat` | `FLOAT` | `NULL` | 腾讯地图纬度（GCJ-02） |
| `lng` | `FLOAT` | `NULL` | 腾讯地图经度（GCJ-02） |
| `address` | `VARCHAR(500)` | `NULL` | 完整地址 |
| `formatted_address` | `VARCHAR(500)` | `NULL` | 格式化地址 |
| `province` | `VARCHAR(50)` | `NULL` | 省 |
| `city` | `VARCHAR(50)` | `NULL` | 市 |
| `district` | `VARCHAR(50)` | `NULL` | 区/县 |
| `street` | `VARCHAR(100)` | `NULL` | 街道 |
| `street_number` | `VARCHAR(50)` | `NULL` | 门牌号 |
| `poi_name` | `VARCHAR(200)` | `NULL` | POI名称 |
| `poi_address` | `VARCHAR(500)` | `NULL` | POI地址 |
| `poi_type` | `VARCHAR(50)` | `NULL` | POI类型 |
| `building` | `VARCHAR(50)` | `NULL` | 楼栋 |
| `unit` | `VARCHAR(20)` | `NULL` | 单元 |
| `room` | `VARCHAR(20)` | `NULL` | 房间号 |
| `floor` | `VARCHAR(10)` | `NULL` | 楼层 |
| `is_public_area` | `BOOLEAN` | `DEFAULT FALSE` | 是否为公共区域 |
| `public_area_name` | `VARCHAR(100)` | `NULL` | 公共区域名称 |
| `accuracy` | `FLOAT` | `NULL` | 定位精度（米） |
| `location_type` | `VARCHAR(20)` | `NULL` | 定位类型 |
| `adcode` | `VARCHAR(20)` | `NULL` | 行政区划代码 |
| `poi_id` | `VARCHAR(100)` | `NULL` | 腾讯地图POI ID |
| `contact_phone` | `VARCHAR(20)` | `NULL` | 联系电话 |
| `contact_name` | `VARCHAR(50)` | `NULL` | 联系人姓名 |
| `location_remark` | `VARCHAR(200)` | `NULL` | 位置补充描述 |
| `household_number` | `VARCHAR(50)` | `NULL` | 户号/房间号 |
| `status` | `ENUM('submitted', 'assigned', 'processing', 'pending_review', 'completed', 'rejected', 'rework')` | `DEFAULT 'submitted'` | 工单状态 |
| `priority` | `ENUM('low', 'normal', 'high', 'urgent')` | `DEFAULT 'normal'` | 优先级 |
| `assignee_id` | `INT` | `FOREIGN KEY (users.id), NULL` | 处理人员ID |
| `assigned_at` | `DATETIME` | `NULL` | 派单时间 |
| `solution` | `TEXT` | `NULL` | 解决方案 |
| `completed_at` | `DATETIME` | `NULL` | 完成时间 |
| `rating` | `INT` | `NULL` | 评分 1-5 |
| `review` | `TEXT` | `NULL` | 评价内容 |
| `reviewed_at` | `DATETIME` | `NULL` | 评价时间 |
| `created_at` | `DATETIME` | `DEFAULT CURRENT_TIMESTAMP` | 创建时间 |
| `updated_at` | `DATETIME` | `ON UPDATE CURRENT_TIMESTAMP` | 更新时间 |

#### 4.1.3 反馈媒体表 (`feedback_media`)

| 字段名 | 数据类型 | 约束 | 描述 |
| :--- | :--- | :--- | :--- |
| `id` | `INT` | `PRIMARY KEY, AUTO_INCREMENT` | 媒体ID |
| `feedback_id` | `INT` | `FOREIGN KEY (feedbacks.id), NOT NULL` | 关联工单ID |
| `media_type` | `VARCHAR(20)` | `NOT NULL` | 媒体类型: image/video |
| `file_url` | `VARCHAR(500)` | `NOT NULL` | 文件URL |
| `thumbnail_url` | `VARCHAR(500)` | `NULL` | 缩略图URL |
| `file_size` | `INT` | `NULL` | 文件大小(字节) |
| `duration` | `INT` | `NULL` | 视频时长(秒) |
| `created_at` | `DATETIME` | `DEFAULT CURRENT_TIMESTAMP` | 创建时间 |

#### 4.1.4 反馈评论表 (`feedback_comments`)

| 字段名 | 数据类型 | 约束 | 描述 |
| :--- | :--- | :--- | :--- |
| `id` | `INT` | `PRIMARY KEY, AUTO_INCREMENT` | 评论ID |
| `feedback_id` | `INT` | `FOREIGN KEY (feedbacks.id), NOT NULL` | 关联工单ID |
| `user_id` | `INT` | `FOREIGN KEY (users.id), NOT NULL` | 评论用户ID |
| `content` | `TEXT` | `NOT NULL` | 评论内容 |
| `media_urls` | `JSON` | `NULL` | 附件图片URL列表 |
| `comment_type` | `VARCHAR(20)` | `DEFAULT 'user'` | 评论类型: user/staff/system |
| `created_at` | `DATETIME` | `DEFAULT CURRENT_TIMESTAMP` | 创建时间 |

#### 4.1.5 通知表 (`notifications`)

| 字段名 | 数据类型 | 约束 | 描述 |
| :--- | :--- | :--- | :--- |
| `id` | `INT` | `PRIMARY KEY, AUTO_INCREMENT` | 通知ID |
| `user_id` | `INT` | `FOREIGN KEY (users.id), NOT NULL` | 接收用户ID |
| `type` | `ENUM('system', 'feedback_update', 'announcement', 'task_assigned')` | `NOT NULL` | 通知类型 |
| `title` | `VARCHAR(100)` | `NOT NULL` | 通知标题 |
| `content` | `TEXT` | `NOT NULL` | 通知内容 |
| `business_type` | `VARCHAR(50)` | `NULL` | 业务类型 |
| `business_id` | `INT` | `NULL` | 业务ID |
| `extra_data` | `JSON` | `NULL` | 额外数据 |
| `status` | `ENUM('unread', 'read', 'deleted')` | `DEFAULT 'unread'` | 通知状态 |
| `read_at` | `DATETIME` | `NULL` | 阅读时间 |
| `created_at` | `DATETIME` | `DEFAULT CURRENT_TIMESTAMP` | 创建时间 |

#### 4.1.6 公告表 (`announcements`)

| 字段名 | 数据类型 | 约束 | 描述 |
| :--- | :--- | :--- | :--- |
| `id` | `INT` | `PRIMARY KEY, AUTO_INCREMENT` | 公告ID |
| `title` | `VARCHAR(200)` | `NOT NULL` | 公告标题 |
| `content` | `TEXT` | `NOT NULL` | 公告内容 |
| `summary` | `VARCHAR(500)` | `NULL` | 公告摘要 |
| `author_id` | `INT` | `FOREIGN KEY (users.id), NOT NULL` | 作者ID |
| `is_top` | `BOOLEAN` | `DEFAULT FALSE` | 是否置顶 |
| `status` | `ENUM('draft', 'published', 'archived')` | `DEFAULT 'published'` | 公告状态 |
| `published_at` | `DATETIME` | `DEFAULT CURRENT_TIMESTAMP` | 发布时间 |
| `created_at` | `DATETIME` | `DEFAULT CURRENT_TIMESTAMP` | 创建时间 |
| `updated_at` | `DATETIME` | `ON UPDATE CURRENT_TIMESTAMP` | 更新时间 |

### 4.2 数据关系图

```mermaid
erDiagram
    User ||--o{ Feedback : submits
    User ||--o{ Feedback : processes
    User ||--o{ FeedbackComment : writes
    User ||--o{ Notification : receives
    User ||--o{ Announcement : creates
    
    Feedback ||--o{ FeedbackMedia : has
    Feedback ||--o{ FeedbackComment : has
    Feedback ||--o{ Notification : generates
    
    Announcement ||--o{ Notification : generates
```

## 5. 业务逻辑流程

### 5.1 工单处理流程

```mermaid
flowchart TD
    A[用户提交工单] --> B[工单创建成功]
    B --> C[系统发送通知给管理员]
    C --> D[管理员审核工单]
    D --> E{是否通过审核?}
    E -->|是| F[管理员派单给工作人员]
    E -->|否| G[工单驳回]
    F --> H[工作人员接单]
    H --> I[工作人员开始处理]
    I --> J[工作人员完成处理]
    J --> K[系统通知用户]
    K --> L[用户验收]
    L --> M{验收是否通过?}
    M -->|是| N[用户评价]
    M -->|否| O[工单返修]
    O --> I
    N --> P[工单完成]
```

### 5.2 登录流程

```mermaid
flowchart TD
    A[用户打开登录页面] --> B{选择登录方式}
    B -->|账号密码| C[输入账号密码]
    B -->|微信登录| D[微信授权]
    C --> E[验证账号密码]
    D --> F[获取微信OpenID]
    E --> G{验证成功?}
    F --> H{用户是否存在?}
    G -->|是| I[生成JWT令牌]
    G -->|否| J[返回错误信息]
    H -->|是| I
    H -->|否| K[创建新用户]
    K --> I
    I --> L[根据角色确定跳转页面]
    L --> M[返回登录结果]
```

### 5.3 角色切换流程

```mermaid
flowchart TD
    A[用户点击角色切换] --> B[选择目标角色]
    B --> C[前端调用角色切换接口]
    C --> D[后端验证角色权限]
    D --> E{权限验证通过?}
    E -->|是| F[返回角色信息和跳转路径]
    E -->|否| G[返回权限错误]
    F --> H[前端跳转至对应页面]
```

## 6. 关键算法与实现细节

### 6.1 工单状态机

**实现细节**：
- 使用状态机模式管理工单状态流转
- 基于角色的状态转换权限控制
- 状态变更时自动记录操作日志和发送通知

**核心代码**：
```python
# 工单状态流转规则
status_transitions = {
    "submitted": {
        "assigned": ["manager"],  # 只有管理员可以派单
    },
    "assigned": {
        "processing": ["staff"],  # 只有工作人员可以开始处理
    },
    "processing": {
        "pending_review": ["staff"],  # 只有工作人员可以完成处理
    },
    "pending_review": {
        "completed": ["manager", "resident"],  # 管理员或用户可以确认完成
        "rework": ["manager", "resident"],  # 管理员或用户可以要求返修
    },
    "rework": {
        "processing": ["staff"],  # 只有工作人员可以开始返修
    },
}
```

### 6.2 图片上传与处理

**实现细节**：
- 支持多类型文件上传（图片、视频）
- 自动生成唯一文件名
- 图片压缩和缩略图生成
- 按日期组织文件存储

**核心代码**：
```python
# 图片处理逻辑
if file.content_type in allowed_image_types and original_size > 1024 * 1024:
    try:
        img = Image.open(io.BytesIO(content))
        width, height = img.size
        
        # 压缩图片（最大边不超过1920，质量85%）
        max_size = 1920
        if max(width, height) > max_size:
            ratio = max_size / max(width, height)
            new_width = int(width * ratio)
            new_height = int(height * ratio)
            img = img.resize((new_width, new_height), Image.Resampling.LANCZOS)
        
        # 生成缩略图
        img.thumbnail((300, 300))
        thumb_output = io.BytesIO()
        img.save(thumb_output, format="JPEG", quality=70)
    except Exception as e:
        # 压缩失败，使用原图
        pass
```

### 6.3 WebSocket连接管理

**实现细节**：
- 基于FastAPI的WebSocket实现
- 连接池管理，支持多客户端连接
- 按工单ID分组管理连接
- 消息广播机制

**核心代码**：
```python
class ConnectionManager:
    def __init__(self):
        # 存储连接: {order_id: [connections]}
        self.active_connections = {}
    
    async def connect(self, websocket: WebSocket, order_id: int):
        await websocket.accept()
        if order_id not in self.active_connections:
            self.active_connections[order_id] = []
        self.active_connections[order_id].append(websocket)
    
    def disconnect(self, websocket: WebSocket, order_id: int):
        if order_id in self.active_connections:
            self.active_connections[order_id].remove(websocket)
            if not self.active_connections[order_id]:
                del self.active_connections[order_id]
    
    async def broadcast(self, message: dict, order_id: int):
        if order_id in self.active_connections:
            for connection in self.active_connections[order_id]:
                await connection.send_json(message)
```

## 7. 安全机制与权限控制

### 7.1 认证机制

- **JWT令牌**：使用HS256算法生成和验证令牌
- **密码加密**：使用bcrypt对密码进行加密存储
- **令牌过期**：设置合理的令牌过期时间（默认7天）
- **刷新令牌**：支持令牌刷新机制

### 7.2 权限控制

- **基于角色的访问控制（RBAC）**：
  - `resident`：普通住户，可提交工单、查看个人工单
  - `staff`：物业工作人员，可处理分配的工单
  - `manager`：管理员，可审批工单、派单、查看统计
  - `admin`：系统管理员，拥有所有权限

- **权限验证中间件**：
  ```python
  def check_role(required_roles: List[str]):
      async def role_checker(current_user: User = Depends(get_current_user)):
          if current_user.role.value not in required_roles:
              raise HTTPException(
                  status_code=status.HTTP_403_FORBIDDEN,
                  detail="权限不足"
              )
          return current_user
      return role_checker
  ```

### 7.3 安全防护

- **CORS配置**：允许跨域请求
- **输入验证**：使用Pydantic进行数据验证
- **SQL注入防护**：使用SQLAlchemy ORM，避免直接拼接SQL
- **文件上传安全**：限制文件类型和大小
- **敏感信息保护**：密码等敏感信息不返回给前端

## 8. 性能优化措施

### 8.1 数据库优化

- **索引优化**：为频繁查询的字段创建索引
- **异步数据库操作**：使用SQLAlchemy的异步特性
- **连接池管理**：使用合适的连接池配置
- **批量操作**：减少数据库请求次数

### 8.2 API性能

- **缓存机制**：对频繁访问的数据使用缓存
- **分页查询**：避免一次性返回大量数据
- **异步处理**：使用FastAPI的异步特性
- **响应压缩**：启用Gzip压缩

### 8.3 代码优化

- **模块化设计**：将代码拆分为可重用的模块
- **异步编程**：充分利用Python的异步特性
- **内存管理**：合理使用内存，避免内存泄漏
- **异常处理**：统一的异常处理机制

## 9. 部署与运维指南

### 9.1 环境要求

- **Python**：3.9+
- **MySQL**：8.0+
- **依赖包**：见`requirements.txt`

### 9.2 部署步骤

1. **环境准备**：
   ```bash
   # 创建虚拟环境
   python -m venv venv
   
   # 激活虚拟环境
   # Windows
   venv\Scripts\activate
   # Linux/Mac
   source venv/bin/activate
   
   # 安装依赖
   pip install -r requirements.txt
   ```

2. **配置文件**：
   - 复制`.env.example`为`.env`
   - 修改数据库连接信息和其他配置

3. **数据库初始化**：
   ```bash
   python init_db.py
   ```

4. **启动服务**：
   ```bash
   # 开发环境
   python main.py
   
   # 生产环境
   uvicorn main:app --host 0.0.0.0 --port 8000 --workers 4
   ```

### 9.3 运维建议

- **日志管理**：配置适当的日志级别和存储
- **监控**：使用Prometheus等工具监控系统状态
- **备份**：定期备份数据库
- **更新**：定期更新依赖包和系统补丁
- **安全**：配置防火墙，限制访问端口

## 10. 代码版本控制与更新记录

### 10.1 版本控制

- **代码仓库**：使用Git进行版本控制
- **分支策略**：
  - `main`：主分支，生产环境使用
  - `develop`：开发分支，集成新功能
  - `feature/*`：特性分支，开发新功能
  - `bugfix/*`：修复分支，修复bug

### 10.2 更新记录

| 版本 | 日期 | 变更内容 |
| :--- | :--- | :--- |
| 1.0.0 | 2026-03-25 | 初始版本，实现核心功能 |
| 1.0.1 | 2026-04-10 | 修复工单状态流转问题 |
| 1.0.2 | 2026-04-20 | 优化图片上传处理 |
| 1.0.3 | 2026-05-05 | 增加WebSocket实时通知功能 |
| 1.0.4 | 2026-05-20 | 优化数据库查询性能 |

## 11. 总结与展望

### 11.1 系统特点

- **技术先进**：使用FastAPI、SQLAlchemy 2.0等现代技术栈
- **功能完整**：覆盖了社区服务的核心功能
- **用户友好**：实时通知、精确定位等提升用户体验的功能
- **易于扩展**：模块化设计，便于添加新功能
- **安全可靠**：完善的认证和权限控制

### 11.2 未来规划

- **移动端App**：开发配套的移动端应用
- **智能设备集成**：支持智能设备的接入和管理
- **数据分析**：提供更丰富的数据分析和报表功能
- **AI辅助**：引入AI技术，提升服务质量和效率
- **多语言支持**：国际化支持，服务更多用户

---

**文档版本**：1.0.0
**最后更新**：2026-03-25
**作者**：马上办理综合服务平台开发团队
-- ==============================================
-- 码上办理综合服务平台 - 完整数据库初始化脚本
-- ==============================================

-- 创建数据库
CREATE DATABASE IF NOT EXISTS community_service;
USE community_service;

-- ==============================================
-- 1. 用户表
-- ==============================================
CREATE TABLE IF NOT EXISTS users (
    id INT AUTO_INCREMENT PRIMARY KEY,
    openid VARCHAR(100) UNIQUE COMMENT '微信OpenID',
    unionid VARCHAR(100) UNIQUE COMMENT '微信UnionID',
    username VARCHAR(50) UNIQUE COMMENT '用户名',
    password_hash VARCHAR(255) COMMENT '密码哈希',
    nickname VARCHAR(100) COMMENT '昵称',
    avatar_url VARCHAR(500) COMMENT '头像URL',
    phone VARCHAR(20) UNIQUE COMMENT '手机号',
    email VARCHAR(100) UNIQUE COMMENT '邮箱',
    house_number VARCHAR(50) COMMENT '户号',
    employee_number VARCHAR(50) COMMENT '工号',
    building VARCHAR(50) COMMENT '楼栋',
    unit VARCHAR(20) COMMENT '单元',
    room VARCHAR(20) COMMENT '房间号',
    role ENUM('resident', 'staff', 'staff_maintenance', 'staff_venue', 'staff_restaurant', 'manager', 'admin', 'director') DEFAULT 'resident' COMMENT '用户角色',
    status ENUM('active', 'inactive', 'suspended') DEFAULT 'inactive' COMMENT '用户状态',
    is_first_login BOOLEAN DEFAULT TRUE COMMENT '是否首次登录',
    binding_completed BOOLEAN DEFAULT FALSE COMMENT '是否完成绑定',
    subscribe_notifications BOOLEAN DEFAULT TRUE COMMENT '是否订阅通知',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
    last_login_at TIMESTAMP NULL COMMENT '最后登录时间',
    is_active BOOLEAN DEFAULT TRUE COMMENT '是否活跃',
    INDEX idx_openid (openid),
    INDEX idx_phone (phone),
    INDEX idx_username (username),
    INDEX idx_email (email)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='用户表';

-- ==============================================
-- 2. 角色表
-- ==============================================
CREATE TABLE IF NOT EXISTS roles (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(50) NOT NULL UNIQUE COMMENT '角色名称',
    code VARCHAR(50) NOT NULL UNIQUE COMMENT '角色编码',
    description VARCHAR(200) COMMENT '角色描述',
    permissions JSON COMMENT '权限列表',
    is_active BOOLEAN DEFAULT TRUE COMMENT '是否启用',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
    INDEX idx_code (code),
    INDEX idx_is_active (is_active)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='角色表';

-- ==============================================
-- 3. 问题反馈表
-- ==============================================
CREATE TABLE IF NOT EXISTS feedbacks (
    id INT AUTO_INCREMENT PRIMARY KEY,
    feedback_no VARCHAR(50) NOT NULL UNIQUE COMMENT '工单编号',
    user_id INT NOT NULL COMMENT '提交用户ID',
    type ENUM('repair', 'sanitation', 'safety', 'road_safety', 'greening', 'equipment', 'noise', 'other') NOT NULL COMMENT '问题类型',
    title VARCHAR(200) NOT NULL COMMENT '问题标题',
    description TEXT NOT NULL COMMENT '问题描述',
    latitude FLOAT COMMENT '纬度（WGS84）',
    longitude FLOAT COMMENT '经度（WGS84）',
    lat FLOAT COMMENT '腾讯地图纬度（GCJ-02）',
    lng FLOAT COMMENT '腾讯地图经度（GCJ-02）',
    address VARCHAR(500) COMMENT '完整地址',
    formatted_address VARCHAR(500) COMMENT '格式化地址',
    province VARCHAR(50) COMMENT '省',
    city VARCHAR(50) COMMENT '市',
    district VARCHAR(50) COMMENT '区/县',
    street VARCHAR(100) COMMENT '街道',
    street_number VARCHAR(50) COMMENT '门牌号',
    poi_name VARCHAR(200) COMMENT 'POI名称',
    poi_address VARCHAR(500) COMMENT 'POI地址',
    poi_type VARCHAR(50) COMMENT 'POI类型',
    building VARCHAR(50) COMMENT '楼栋',
    unit VARCHAR(20) COMMENT '单元',
    room VARCHAR(20) COMMENT '房间号',
    floor VARCHAR(10) COMMENT '楼层',
    is_public_area BOOLEAN DEFAULT FALSE COMMENT '是否为公共区域',
    public_area_name VARCHAR(100) COMMENT '公共区域名称',
    accuracy FLOAT COMMENT '定位精度（米）',
    location_type VARCHAR(20) COMMENT '定位类型',
    adcode VARCHAR(20) COMMENT '行政区划代码',
    poi_id VARCHAR(100) COMMENT '腾讯地图POI ID',
    contact_phone VARCHAR(20) COMMENT '联系电话',
    contact_name VARCHAR(50) COMMENT '联系人姓名',
    location_remark VARCHAR(200) COMMENT '位置补充描述',
    household_number VARCHAR(50) COMMENT '户号/房间号',
    status ENUM('submitted', 'assigned', 'processing', 'pending_review', 'completed', 'rejected', 'rework', 'closed') DEFAULT 'submitted' COMMENT '工单状态',
    priority ENUM('low', 'normal', 'high', 'urgent') DEFAULT 'normal' COMMENT '优先级',
    assignee_id INT COMMENT '处理人员ID',
    assigned_at TIMESTAMP NULL COMMENT '派单时间',
    solution TEXT COMMENT '解决方案',
    completed_at TIMESTAMP NULL COMMENT '完成时间',
    rating INT COMMENT '评分 1-5',
    review TEXT COMMENT '评价内容',
    reviewed_at TIMESTAMP NULL COMMENT '评价时间',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
    INDEX idx_feedback_no (feedback_no),
    INDEX idx_user_id (user_id),
    INDEX idx_status (status),
    INDEX idx_assignee_id (assignee_id),
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
    FOREIGN KEY (assignee_id) REFERENCES users(id) ON DELETE SET NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='问题反馈表';

-- ==============================================
-- 4. 反馈媒体文件表
-- ==============================================
CREATE TABLE IF NOT EXISTS feedback_media (
    id INT AUTO_INCREMENT PRIMARY KEY,
    feedback_id INT NOT NULL COMMENT '关联工单ID',
    media_type VARCHAR(20) NOT NULL COMMENT '媒体类型: image/video',
    file_url VARCHAR(500) NOT NULL COMMENT '文件URL',
    thumbnail_url VARCHAR(500) COMMENT '缩略图URL',
    file_size INT COMMENT '文件大小(字节)',
    duration INT COMMENT '视频时长(秒)',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    INDEX idx_feedback_id (feedback_id),
    FOREIGN KEY (feedback_id) REFERENCES feedbacks(id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='反馈媒体文件表';

-- ==============================================
-- 5. 反馈评论表
-- ==============================================
CREATE TABLE IF NOT EXISTS feedback_comments (
    id INT AUTO_INCREMENT PRIMARY KEY,
    feedback_id INT NOT NULL COMMENT '关联工单ID',
    user_id INT NOT NULL COMMENT '评论用户ID',
    content TEXT NOT NULL COMMENT '评论内容',
    media_urls JSON COMMENT '附件图片URL列表',
    comment_type VARCHAR(20) DEFAULT 'user' COMMENT '评论类型: user/staff/system',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    INDEX idx_feedback_id (feedback_id),
    INDEX idx_user_id (user_id),
    FOREIGN KEY (feedback_id) REFERENCES feedbacks(id) ON DELETE CASCADE,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='反馈评论表';

-- ==============================================
-- 6. 通知表
-- ==============================================
CREATE TABLE IF NOT EXISTS notifications (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL COMMENT '接收用户ID',
    type ENUM('feedback_update', 'appointment', 'order_status', 'system_notice') NOT NULL COMMENT '通知类型',
    title VARCHAR(200) NOT NULL COMMENT '通知标题',
    content TEXT NOT NULL COMMENT '通知内容',
    business_type VARCHAR(50) COMMENT '业务类型',
    business_id INT COMMENT '业务ID',
    extra_data JSON COMMENT '扩展数据',
    template_id VARCHAR(100) COMMENT '微信模板ID',
    wechat_message_id VARCHAR(100) COMMENT '微信消息ID',
    wechat_sent BOOLEAN DEFAULT FALSE COMMENT '是否已发送微信通知',
    wechat_sent_at TIMESTAMP NULL COMMENT '微信通知发送时间',
    status ENUM('unread', 'read', 'deleted') DEFAULT 'unread' COMMENT '通知状态',
    read_at TIMESTAMP NULL COMMENT '阅读时间',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    INDEX idx_user_id (user_id),
    INDEX idx_type (type),
    INDEX idx_status (status),
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='通知表';

-- ==============================================
-- 7. 公告表
-- ==============================================
CREATE TABLE IF NOT EXISTS announcements (
    id INT AUTO_INCREMENT PRIMARY KEY,
    title VARCHAR(200) NOT NULL COMMENT '公告标题',
    content TEXT NOT NULL COMMENT '公告内容',
    summary VARCHAR(500) COMMENT '摘要',
    author_id INT NOT NULL COMMENT '发布人ID',
    status ENUM('draft', 'published', 'archived') DEFAULT 'published' COMMENT '状态',
    is_top BOOLEAN DEFAULT FALSE COMMENT '是否置顶',
    whitelist_only TINYINT(1) NOT NULL DEFAULT 0 COMMENT '是否仅白名单用户可见',
    published_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP COMMENT '发布时间',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
    INDEX idx_status (status),
    INDEX idx_is_top (is_top),
    INDEX idx_published_at (published_at),
    FOREIGN KEY (author_id) REFERENCES users(id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='公告表';

-- ==============================================
-- 8. 预约表
-- ==============================================
CREATE TABLE IF NOT EXISTS reservations (
    id INT AUTO_INCREMENT PRIMARY KEY,
    service_type VARCHAR(50) NOT NULL COMMENT '服务类型: pingpong, badminton, barber',
    reservation_date DATE NOT NULL COMMENT '预约日期',
    reservation_time TIME NOT NULL COMMENT '预约时间',
    status VARCHAR(20) DEFAULT 'pending' COMMENT '预约状态: pending, confirmed, cancelled',
    user_id INT NOT NULL COMMENT '用户ID',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
    INDEX idx_service_type (service_type),
    INDEX idx_reservation_date (reservation_date),
    INDEX idx_status (status),
    INDEX idx_user_id (user_id),
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='预约表';

-- ==============================================
-- 9. 场馆表
-- ==============================================
CREATE TABLE IF NOT EXISTS venues (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    venue_type VARCHAR(50) NOT NULL,
    address VARCHAR(200),
    phone VARCHAR(20),
    description TEXT,
    capacity INT DEFAULT 0,
    open_time_mon TIME,
    close_time_mon TIME,
    open_time_tue TIME,
    close_time_tue TIME,
    open_time_wed TIME,
    close_time_wed TIME,
    open_time_thu TIME,
    close_time_thu TIME,
    open_time_fri TIME,
    close_time_fri TIME,
    open_time_sat TIME,
    close_time_sat TIME,
    open_time_sun TIME,
    close_time_sun TIME,
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    INDEX idx_venue_type (venue_type),
    INDEX idx_is_active (is_active)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='场馆表';

-- ==============================================
-- 10. 场馆设施表
-- ==============================================
CREATE TABLE IF NOT EXISTS venue_facilities (
    id INT AUTO_INCREMENT PRIMARY KEY,
    venue_id INT NOT NULL,
    name VARCHAR(100) NOT NULL,
    description TEXT,
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    INDEX idx_venue_id (venue_id),
    INDEX idx_is_active (is_active),
    FOREIGN KEY (venue_id) REFERENCES venues(id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='场馆设施表';

-- ==============================================
-- 11. 场馆类型表
-- ==============================================
CREATE TABLE IF NOT EXISTS venue_types (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(50) NOT NULL UNIQUE COMMENT '类型名称',
    code VARCHAR(50) NOT NULL UNIQUE COMMENT '类型编码',
    description VARCHAR(200) COMMENT '类型描述',
    icon VARCHAR(100) COMMENT '图标路径',
    is_active BOOLEAN DEFAULT TRUE COMMENT '是否启用',
    sort_order INT DEFAULT 0 COMMENT '排序序号',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
    INDEX idx_code (code),
    INDEX idx_is_active (is_active)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='场馆类型表';

-- ==============================================
-- 12. 场馆工作人员表
-- ==============================================
CREATE TABLE IF NOT EXISTS venue_staff (
    id INT AUTO_INCREMENT PRIMARY KEY,
    venue_id INT NOT NULL COMMENT '场馆ID',
    staff_id INT NOT NULL COMMENT '工作人员ID',
    role VARCHAR(50) COMMENT '在该场馆的角色',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
    INDEX idx_venue_id (venue_id),
    INDEX idx_staff_id (staff_id),
    FOREIGN KEY (venue_id) REFERENCES venues(id) ON DELETE CASCADE,
    FOREIGN KEY (staff_id) REFERENCES users(id) ON DELETE CASCADE,
    UNIQUE KEY uk_venue_staff (venue_id, staff_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='场馆工作人员表';

-- ==============================================
-- 13. 餐厅菜品分类表
-- ==============================================
CREATE TABLE IF NOT EXISTS dish_categories (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(50) NOT NULL UNIQUE COMMENT '分类名称',
    description VARCHAR(200) COMMENT '分类描述',
    sort_order INT DEFAULT 0 COMMENT '排序序号',
    is_active BOOLEAN DEFAULT TRUE COMMENT '是否启用',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
    INDEX idx_sort_order (sort_order),
    INDEX idx_is_active (is_active)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='菜品分类表';

-- ==============================================
-- 14. 菜品表
-- ==============================================
CREATE TABLE IF NOT EXISTS dishes (
    id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) NOT NULL COMMENT '菜品名称',
    category_id INT COMMENT '分类ID',
    description TEXT COMMENT '菜品描述',
    price DECIMAL(10,2) NOT NULL COMMENT '价格',
    original_price DECIMAL(10,2) COMMENT '原价',
    image_url VARCHAR(500) COMMENT '图片URL',
    is_available BOOLEAN DEFAULT TRUE COMMENT '是否可售',
    is_featured BOOLEAN DEFAULT FALSE COMMENT '是否推荐',
    sort_order INT DEFAULT 0 COMMENT '排序序号',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
    INDEX idx_category_id (category_id),
    INDEX idx_is_available (is_available),
    FOREIGN KEY (category_id) REFERENCES dish_categories(id) ON DELETE SET NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='菜品表';

-- ==============================================
-- 15. 餐厅订单表
-- ==============================================
CREATE TABLE IF NOT EXISTS restaurant_orders (
    id INT AUTO_INCREMENT PRIMARY KEY,
    order_no VARCHAR(50) NOT NULL UNIQUE COMMENT '订单编号',
    user_id INT NOT NULL COMMENT '用户ID',
    status ENUM('pending', 'confirmed', 'cancelled', 'completed') DEFAULT 'pending' COMMENT '订单状态',
    total_amount DECIMAL(10,2) NOT NULL COMMENT '订单总金额',
    remark VARCHAR(500) COMMENT '备注',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
    INDEX idx_order_no (order_no),
    INDEX idx_user_id (user_id),
    INDEX idx_status (status),
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='餐厅订单表';

-- ==============================================
-- 16. 订单明细表
-- ==============================================
CREATE TABLE IF NOT EXISTS order_items (
    id INT AUTO_INCREMENT PRIMARY KEY,
    order_id INT NOT NULL COMMENT '订单ID',
    dish_id INT NOT NULL COMMENT '菜品ID',
    quantity INT NOT NULL DEFAULT 1 COMMENT '数量',
    unit_price DECIMAL(10,2) NOT NULL COMMENT '单价',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    INDEX idx_order_id (order_id),
    INDEX idx_dish_id (dish_id),
    FOREIGN KEY (order_id) REFERENCES restaurant_orders(id) ON DELETE CASCADE,
    FOREIGN KEY (dish_id) REFERENCES dishes(id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='订单明细表';

-- ==============================================
-- 17. 库存表
-- ==============================================
CREATE TABLE IF NOT EXISTS inventory (
    id INT AUTO_INCREMENT PRIMARY KEY,
    dish_id INT NOT NULL COMMENT '菜品ID',
    quantity INT DEFAULT 0 COMMENT '库存数量',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
    INDEX idx_dish_id (dish_id),
    FOREIGN KEY (dish_id) REFERENCES dishes(id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='库存表';

-- ==============================================
-- 18. 价格历史表
-- ==============================================
CREATE TABLE IF NOT EXISTS price_history (
    id INT AUTO_INCREMENT PRIMARY KEY,
    dish_id INT NOT NULL COMMENT '菜品ID',
    old_price DECIMAL(10,2) COMMENT '旧价格',
    new_price DECIMAL(10,2) NOT NULL COMMENT '新价格',
    change_reason VARCHAR(200) COMMENT '调价原因',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    INDEX idx_dish_id (dish_id),
    FOREIGN KEY (dish_id) REFERENCES dishes(id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='价格历史表';

-- ==============================================
-- 19. 用户收货地址表
-- ==============================================
CREATE TABLE IF NOT EXISTS user_addresses (
    id INT AUTO_INCREMENT PRIMARY KEY COMMENT '地址ID，主键',
    user_id INT NOT NULL COMMENT '用户ID，关联users表',
    name VARCHAR(100) NOT NULL COMMENT '收货人姓名',
    phone VARCHAR(20) NOT NULL COMMENT '联系电话',
    gateway VARCHAR(200) NULL COMMENT '门户号/楼栋信息',
    detail VARCHAR(500) NOT NULL COMMENT '详细地址',
    is_default TINYINT(1) NOT NULL DEFAULT 0 COMMENT '是否默认地址：0-否，1-是',
    is_last_used TINYINT(1) NOT NULL DEFAULT 0 COMMENT '是否上次使用地址：0-否，1-是',
    created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    updated_at DATETIME NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
    INDEX idx_user_addresses_user_id (user_id),
    INDEX idx_user_addresses_is_default (is_default),
    INDEX idx_user_addresses_is_last_used (is_last_used),
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='用户收货地址表';

-- ==============================================
-- 20. 白名单表
-- ==============================================
CREATE TABLE IF NOT EXISTS whitelist (
    id INT NOT NULL AUTO_INCREMENT COMMENT '主键',
    user_id INT NOT NULL COMMENT '用户ID',
    phone VARCHAR(20) NULL COMMENT '手机号（备用匹配）',
    created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    created_by INT NULL COMMENT '创建人ID',
    PRIMARY KEY (id),
    UNIQUE KEY user_id (user_id),
    CONSTRAINT whitelist_user_id_fk FOREIGN KEY (user_id) REFERENCES users(id),
    CONSTRAINT whitelist_created_by_fk FOREIGN KEY (created_by) REFERENCES users(id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='白名单表';

-- ==============================================
-- 21. 系统配置表
-- ==============================================
CREATE TABLE IF NOT EXISTS system_settings (
    id INT NOT NULL AUTO_INCREMENT COMMENT '主键',
    `key` VARCHAR(50) NOT NULL COMMENT '配置键名',
    `value` VARCHAR(500) NOT NULL COMMENT '配置值',
    description VARCHAR(200) NULL COMMENT '配置说明',
    created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    updated_at DATETIME NULL ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
    PRIMARY KEY (id),
    UNIQUE KEY `key` (`key`)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='系统配置表';

-- ==============================================
-- 22. 入口信息表
-- ==============================================
CREATE TABLE IF NOT EXISTS entrances (
    id INT AUTO_INCREMENT PRIMARY KEY COMMENT '主键ID',
    name VARCHAR(100) NOT NULL COMMENT '入口名称',
    code VARCHAR(50) NOT NULL UNIQUE COMMENT '入口编码',
    type VARCHAR(20) NOT NULL DEFAULT 'gate' COMMENT '入口类型(gate/unit/other)',
    sort_order INT DEFAULT 0 COMMENT '排序序号',
    description TEXT COMMENT '入口描述',
    is_deleted BOOLEAN DEFAULT FALSE COMMENT '是否删除',
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    updated_at DATETIME ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
    INDEX idx_entrances_name (name),
    INDEX idx_entrances_type (type),
    INDEX idx_entrances_is_deleted (is_deleted)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='入口信息表';

-- ==============================================
-- 23. 工单表
-- ==============================================
CREATE TABLE IF NOT EXISTS work_orders (
    id INT AUTO_INCREMENT PRIMARY KEY,
    order_no VARCHAR(50) NOT NULL UNIQUE COMMENT '工单编号',
    type VARCHAR(50) NOT NULL COMMENT '工单类型',
    title VARCHAR(200) NOT NULL COMMENT '工单标题',
    description TEXT COMMENT '工单描述',
    status VARCHAR(20) DEFAULT 'pending' COMMENT '工单状态',
    priority VARCHAR(20) DEFAULT 'normal' COMMENT '优先级',
    assignee_id INT COMMENT '处理人ID',
    user_id INT COMMENT '创建用户ID',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
    completed_at TIMESTAMP NULL COMMENT '完成时间',
    INDEX idx_order_no (order_no),
    INDEX idx_status (status),
    INDEX idx_assignee_id (assignee_id),
    FOREIGN KEY (assignee_id) REFERENCES users(id) ON DELETE SET NULL,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE SET NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='工单表';

-- ==============================================
-- 24. 工单评论表
-- ==============================================
CREATE TABLE IF NOT EXISTS work_order_comments (
    id INT AUTO_INCREMENT PRIMARY KEY,
    order_id INT NOT NULL COMMENT '工单ID',
    user_id INT NOT NULL COMMENT '评论用户ID',
    content TEXT NOT NULL COMMENT '评论内容',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    INDEX idx_order_id (order_id),
    INDEX idx_user_id (user_id),
    FOREIGN KEY (order_id) REFERENCES work_orders(id) ON DELETE CASCADE,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='工单评论表';

-- ==============================================
-- 25. 工单评价表
-- ==============================================
CREATE TABLE IF NOT EXISTS work_order_reviews (
    id INT AUTO_INCREMENT PRIMARY KEY,
    order_id INT NOT NULL COMMENT '工单ID',
    user_id INT NOT NULL COMMENT '评价用户ID',
    rating INT NOT NULL COMMENT '评分',
    comment TEXT COMMENT '评价内容',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    INDEX idx_order_id (order_id),
    INDEX idx_user_id (user_id),
    FOREIGN KEY (order_id) REFERENCES work_orders(id) ON DELETE CASCADE,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='工单评价表';

-- ==============================================
-- 26. 操作日志表
-- ==============================================
CREATE TABLE IF NOT EXISTS audit_logs (
    id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT COMMENT '操作人ID',
    username VARCHAR(100) COMMENT '操作人姓名',
    action VARCHAR(100) NOT NULL COMMENT '操作类型',
    module VARCHAR(50) COMMENT '操作模块',
    target_id INT COMMENT '操作目标ID',
    target_name VARCHAR(200) COMMENT '操作目标名称',
    detail JSON COMMENT '操作详情',
    ip_address VARCHAR(50) COMMENT 'IP地址',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    INDEX idx_user_id (user_id),
    INDEX idx_action (action),
    INDEX idx_created_at (created_at),
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE SET NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='操作日志表';

-- ==============================================
-- 27. 食品安全检查表
-- ==============================================
CREATE TABLE IF NOT EXISTS food_safety (
    id INT AUTO_INCREMENT PRIMARY KEY,
    check_date DATE NOT NULL COMMENT '检查日期',
    check_type VARCHAR(50) NOT NULL COMMENT '检查类型',
    result VARCHAR(20) DEFAULT 'pending' COMMENT '检查结果',
    description TEXT COMMENT '检查描述',
    images JSON COMMENT '检查图片',
    created_by INT COMMENT '创建人ID',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
    INDEX idx_check_date (check_date),
    INDEX idx_check_type (check_type),
    FOREIGN KEY (created_by) REFERENCES users(id) ON DELETE SET NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='食品安全检查表';

-- ==============================================
-- 28. 端口切换日志表
-- ==============================================
CREATE TABLE IF NOT EXISTS port_switch_logs (
    id INT AUTO_INCREMENT PRIMARY KEY,
    port_name VARCHAR(100) NOT NULL COMMENT '端口名称',
    port_code VARCHAR(50) NOT NULL COMMENT '端口编码',
    switch_type VARCHAR(20) NOT NULL COMMENT '切换类型: open/close',
    operator_id INT COMMENT '操作人ID',
    operator_name VARCHAR(100) COMMENT '操作人姓名',
    remark VARCHAR(500) COMMENT '备注',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    INDEX idx_port_code (port_code),
    INDEX idx_switch_type (switch_type),
    INDEX idx_created_at (created_at),
    FOREIGN KEY (operator_id) REFERENCES users(id) ON DELETE SET NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='端口切换日志表';

-- ==============================================
-- 29. 问题反馈表（新版）
-- ==============================================
CREATE TABLE IF NOT EXISTS problem_feedbacks (
    id INT AUTO_INCREMENT PRIMARY KEY,
    title VARCHAR(200) NOT NULL COMMENT '问题标题',
    description TEXT NOT NULL COMMENT '问题描述',
    type VARCHAR(50) NOT NULL COMMENT '问题类型',
    status VARCHAR(20) DEFAULT 'pending' COMMENT '处理状态',
    user_id INT NOT NULL COMMENT '提交用户ID',
    images JSON COMMENT '图片列表',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
    INDEX idx_type (type),
    INDEX idx_status (status),
    INDEX idx_user_id (user_id),
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci COMMENT='问题反馈表（新版）';

-- ==============================================
-- 初始化数据
-- ==============================================

-- 管理员账号
INSERT IGNORE INTO users (id, openid, nickname, phone, role, status, binding_completed, is_first_login) VALUES
(1, 'admin_openid_test', '系统管理员', '13800138000', 'admin', 'active', TRUE, FALSE);

-- 角色数据
INSERT IGNORE INTO roles (name, code, description, permissions) VALUES
('居民', 'resident', '普通居民用户', '["view_announcements", "submit_feedback", "make_reservation"]'),
('工作人员', 'staff', '普通工作人员', '["view_announcements", "handle_feedback", "view_reservations"]'),
('维修人员', 'staff_maintenance', '维修工作人员', '["view_announcements", "handle_maintenance", "view_reservations"]'),
('场馆人员', 'staff_venue', '场馆工作人员', '["view_announcements", "manage_venue", "view_reservations"]'),
('餐厅人员', 'staff_restaurant', '餐厅工作人员', '["view_announcements", "manage_restaurant", "view_orders"]'),
('主任', 'manager', '主任级别管理人员', '["view_announcements", "manage_users", "handle_feedback", "view_statistics"]'),
('管理员', 'admin', '系统管理员', '["all"]'),
('科长', 'director', '科长级别管理人员', '["view_announcements", "manage_users", "manage_roles", "view_statistics"]');

-- 公告数据
INSERT IGNORE INTO announcements (title, content, summary, author_id, status, is_top) VALUES
('院区停水通知', '因管道维修，院区将于3月11日上午9:00-12:00停水，请各位住户提前做好储水准备。', '因管道维修，院区将于3月11日上午9:00-12:00停水', 1, 'published', TRUE),
('垃圾分类宣传活动', '本周末将在院区广场举办垃圾分类宣传活动，欢迎各位住户参加。', '本周末将在院区广场举办垃圾分类宣传活动', 1, 'published', FALSE);

-- 场馆数据
INSERT IGNORE INTO venues (name, venue_type, address, phone, description, capacity, is_active) VALUES
('乒乓球馆', 'pingpong', '体育馆一层', '13800138008', '标准乒乓球场地', 10, TRUE),
('羽毛球馆', 'badminton', '体育馆二层', '13800138008', '标准羽毛球场地', 8, TRUE),
('理发店', 'barber', '服务中心一楼', '13800138009', '院区理发服务', 4, TRUE);

-- 场馆类型数据
INSERT IGNORE INTO venue_types (name, code, description) VALUES
('乒乓球', 'pingpong', '乒乓球运动场馆'),
('羽毛球', 'badminton', '羽毛球运动场馆'),
('理发', 'barber', '理发服务'),
('健身房', 'gym', '健身设施');

-- 入口数据
INSERT IGNORE INTO entrances (name, code, type, sort_order, description) VALUES
('东门', 'east_gate', 'gate', 1, '小区东侧大门'),
('西门', 'west_gate', 'gate', 2, '小区西侧大门'),
('南门', 'south_gate', 'gate', 3, '小区南侧大门'),
('北门', 'north_gate', 'gate', 4, '小区北侧大门'),
('1单元门', 'unit_1', 'unit', 1, '1号楼单元门'),
('2单元门', 'unit_2', 'unit', 2, '2号楼单元门'),
('3单元门', 'unit_3', 'unit', 3, '3号楼单元门'),
('其他入口', 'other_entrance', 'other', 99, '其他入口通道');

-- 菜品分类数据
INSERT IGNORE INTO dish_categories (name, description, sort_order) VALUES
('热菜', '各类热炒菜品', 1),
('凉菜', '各类凉拌菜品', 2),
('汤品', '各类汤羹', 3),
('主食', '米饭、面食等', 4),
('甜点', '各类甜品', 5);

-- 系统配置数据
INSERT INTO system_settings (`key`, `value`, `description`) VALUES
('location_center_lat', '34.7546', '院区中心纬度'),
('location_center_lng', '113.6289', '院区中心经度'),
('location_radius_km', '5', '允许使用半径(km)')
ON DUPLICATE KEY UPDATE `value`=VALUES(`value`);

-- ==============================================
-- 脚本执行完成
-- ==============================================
SELECT 'Database initialization completed successfully!' AS message;

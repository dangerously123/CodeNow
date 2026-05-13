// API 接口封装
const { get, post, put, del, uploadFile } = require('./request');

/**
 * 权限验证相关接口
 */
const permissionApi = {
  // 验证权限（地理位置+白名单）
  validatePermission: (data) => post('/permission/validate', data, true),
  
  // 获取白名单列表（管理员用）
  getWhitelist: (params = {}) => get('/permission/whitelist', params, true),
  
  // 添加白名单用户（管理员用）
  addWhitelist: (data) => post('/permission/whitelist', data, true),
  
  // 更新白名单用户（管理员用）
  updateWhitelist: (id, data) => put(`/permission/whitelist/${id}`, data, true),
  
  // 删除白名单用户（管理员用）
  deleteWhitelist: (id) => del(`/permission/whitelist/${id}`, {}, true),
  
  // 获取系统配置（管理员用）
  getSettings: () => get('/permission/settings', {}, true),
  
  // 创建系统配置（管理员用）
  createSetting: (data) => post('/permission/settings', data, true),
  
  // 更新系统配置（管理员用）
  updateSetting: (key, value) => put(`/permission/settings/${key}?value=${encodeURIComponent(value)}`, {}, true),
  
  // 删除系统配置（管理员用）
  deleteSetting: (key) => del(`/permission/settings/${key}`, {}, true),
  
  // 激活白名单（用户绑定手机号后自动激活）
  activateWhitelist: (phone) => post(`/permission/whitelist/activate?phone=${encodeURIComponent(phone)}`, {}, true),
  
  // 获取模块权限配置（控制小程序管理端模块显示/隐藏）
  getModulePermissions: () => get('/permission/module-permissions', {}, false),
  
  // 更新模块权限配置（控制小程序管理端模块显示/隐藏）
  updateModulePermission: (moduleName, enabled) => 
    put(`/permission/module-permissions/${moduleName}?enabled=${enabled}`, {}, false)
};

/**
 * 首页相关接口
 */
const homeApi = {
  // 获取首页数据
  getHomeData: () => get('/home', {}, false),
  
  // 获取事件分类
  getFeedbackTypes: () => get('/feedback-types', {}, false)
};

/**
 * 认证相关接口
 */
const authApi = {
  // 微信登录（旧版）
  wechatLogin: (code) => post('/auth/wechat/login', { code }, false),
  
  // 微信一键登录（新版）
  wechatOneClickLogin: (data) => post('/auth/wechat/one-click-login', data, false),
  
  // 绑定用户信息
  bindUserInfo: (data) => post('/auth/bind', data),
  
  // 获取个人信息
  getProfile: () => get('/auth/profile', {}, true),
  
  // 用户注册
  register: (data) => post('/auth/register', data, false),
  
  // 账号登录
  accountLogin: (username, password) => post('/auth/login', { username, password }, false),
  
  // 短信登录
  smsLogin: (phone, code) => post('/auth/sms/login', { phone, code }, false),
  
  // 获取用户信息
  getProfile: () => get('/auth/profile', {}, true)
};

/**
 * 反馈相关接口
 */
const feedbackApi = {
  // 创建反馈
  createFeedback: (data) => post('/feedbacks', data, true),

  // 获取反馈列表
  getFeedbacks: (params = {}) => {
    // 转换参数：skip -> page
    const { skip = 0, limit = 10, ...restParams } = params;
    const page = Math.floor(skip / limit) + 1;
    return get('/feedbacks', { page, limit, ...restParams }, true);
  },

  // 获取反馈详情
  getFeedbackDetail: (id) => get(`/feedbacks/${id}`, {}, true),

  // 获取进度时间轴
  getFeedbackTimeline: (id) => get(`/feedbacks/${id}/timeline`, {}, true),

  // 添加评论
  addComment: (id, content, mediaUrls = []) =>
    post(`/feedbacks/${id}/comments`, { content, media_urls: mediaUrls }, true),

  // 获取评论列表
  getFeedbackComments: (id) => get(`/feedbacks/${id}/comments`, {}, true),

  // 更新反馈状态
  updateStatus: (id, status, reason = '') =>
    post(`/feedbacks/admin/${id}/status`, { status, reason }),

  // 编辑工单
  updateFeedback: (id, data) =>
    put(`/feedbacks/${id}`, data),

  // 上传文件
  uploadFile: (filePath, fileType, sourceType) => uploadFile(filePath, fileType, sourceType),
  
  // 问题反馈相关接口
  createProblemFeedback: (data) => post('/problem-feedbacks', data, true),
  getProblemFeedbacks: (params = {}) => {
    const { skip = 0, limit = 10, ...restParams } = params;
    const page = Math.floor(skip / limit) + 1;
    return get('/problem-feedbacks', { page, limit, ...restParams }, true);
  },
  getProblemFeedbackDetail: (id) => get(`/problem-feedbacks/${id}`, {}, true),
  getProblemFeedbackTimeline: (id) => get(`/problem-feedbacks/${id}/timeline`, {}, true),
  addProblemFeedbackComment: (id, content, mediaUrls = []) =>
    post(`/problem-feedbacks/${id}/comments`, { content, media_urls: mediaUrls }, true),
  getProblemFeedbackComments: (id) => get(`/problem-feedbacks/${id}/comments`, {}, true),
  
  // 管理员相关接口
  getAdminProblemFeedbacks: (params = {}) => {
    const { skip = 0, limit = 20, ...restParams } = params;
    return get('/problem-feedbacks/admin/all', { skip, limit, ...restParams }, false);
  },
  assignProblemFeedback: (id, assigneeId) =>
    post(`/problem-feedbacks/admin/${id}/assign`, { assignee_id: assigneeId }, false),
  updateProblemFeedbackStatus: (id, status, solution = '') =>
    post(`/problem-feedbacks/admin/${id}/status`, { status, solution }, false),
  
  // 分类管理接口
  getFeedbackCategories: (params = {}) => {
    const { page = 1, page_size = 10, ...restParams } = params;
    return get('/feedbacks/categories', { page, page_size, ...restParams });
  },
  getFeedbackCategory: (id) => get(`/feedbacks/categories/${id}`),
  createFeedbackCategory: (data) => post('/feedbacks/categories', data),
  updateFeedbackCategory: (id, data) => put(`/feedbacks/categories/${id}`, data),
  deleteFeedbackCategory: (id) => del(`/feedbacks/categories/${id}`),
  
  // 分类映射接口（随手拍专用）
  getCategoryMapping: () => get('/feedbacks/category-mapping', {}, false),
  getSubCategoriesByMain: (mainCategory) => get(`/feedbacks/category-mapping/${mainCategory}`, {}, false),
  
  // 物业维修相关接口
  createMaintenance: (data) => post('/maintenance', data, true),
  getMaintenanceList: (params = {}) => {
    const { skip = 0, limit = 10, ...restParams } = params;
    const page = Math.floor(skip / limit) + 1;
    return get('/maintenance', { page, limit, ...restParams }, true);
  },
  getMaintenanceDetail: (id) => get(`/maintenance/${id}`, {}, true),
  getMaintenanceTypes: () => get('/maintenance/types', {}, false)
};

/**
 * 公告相关接口
 */
const announcementApi = {
  // 获取最新公告（首页用）
  getLatestAnnouncements: (limit = 5) => 
    get('/announcements/latest', { limit }, false),
  
  // 获取公告列表
  getAnnouncements: (params = {}) => 
    get('/announcements', params, false),
  
  // 获取公告详情
  getAnnouncementDetail: (id) => 
    get(`/announcements/${id}`, {}, false),
  
  // 获取公告详情（管理员用）
  getAnnouncementForAdmin: (id) => 
    get(`/announcements/admin/${id}`, {}, false),
  
  // 管理员相关接口
  // 创建公告
  createAnnouncement: (data) => post('/announcements/admin', data, false),
  
  // 获取所有公告（管理员用）
  getAllAnnouncements: (params = {}) => {
    const { skip = 0, limit = 20, status, ...restParams } = params;
    const requestParams = { skip, limit, ...restParams };
    // 只有当status有值时才传递该参数
    if (status) {
      requestParams.status = status;
    }
    return get('/announcements/admin/all', requestParams, false);
  },
  
  // 更新公告
  updateAnnouncement: (id, data) => put(`/announcements/admin/${id}`, data, false),
  
  // 删除公告
  deleteAnnouncement: (id) => del(`/announcements/admin/${id}`, {}, false),
  
  // 上传图片
  uploadImage: (filePath) => uploadFile(filePath, 'image', 'album')
};

/**
 * 通知相关接口
 */
const notificationApi = {
  // 获取通知列表
  getNotifications: (params = {}) => get('/notifications', params, false),

  // 获取未读数量
  getUnreadCount: () => get('/notifications/unread-count', {}, false),

  // 标记已读
  markAsRead: (notificationIds) =>
    post('/notifications/mark-read', { notification_ids: notificationIds }, false)
};

/**
 * 服务页面相关接口
 */
const serviceApi = {
  // 获取服务页面数据
  getServices: () => get('/services', {}, true)
};

/**
 * 工作人员相关接口 (staff API)
 */
const staffApi = {
  // 1. 首页接口 - 获取今日统计、待处理工单等
  getHomeData: () => {
    const userInfo = wx.getStorageSync('userInfo');
    const userId = userInfo?.id || 1;
    return get('/staff/home', { user_id: userId }, false);
  },

  // 2. 工单列表接口 - 按tab筛选
  getOrders: (tab = 'all') => {
    const userInfo = wx.getStorageSync('userInfo');
    const userId = userInfo?.id || 1;
    return get('/staff/orders', { tab, user_id: userId }, false);
  },

  // 3. 接单接口
  acceptOrder: (feedbackId) => {
    const userInfo = wx.getStorageSync('userInfo');
    const userId = userInfo?.id || 1;
    return post(`/staff/orders/${feedbackId}/accept`, { user_id: userId }, false);
  },

  // 4. 开始处理接口
  startOrder: (feedbackId) => {
    const userInfo = wx.getStorageSync('userInfo');
    const userId = userInfo?.id || 1;
    return post(`/staff/orders/${feedbackId}/start`, { user_id: userId }, false);
  },

  // 5. 完成工单接口
  completeOrder: (feedbackId, solution, mediaUrls = []) => {
    const userInfo = wx.getStorageSync('userInfo');
    const userId = userInfo?.id || 1;
    return post(`/staff/orders/${feedbackId}/complete?solution=${encodeURIComponent(solution)}&user_id=${userId}`, mediaUrls, false);
  },

  // 6. 统计接口 - 按周期统计
  getStats: (period = 'week') => {
    const userInfo = wx.getStorageSync('userInfo');
    const userId = userInfo?.id || 1;
    return get('/staff/stats', { period, user_id: userId }, false);
  },

  // 7. 获取分配给当前工作人员的问题反馈
  getAssignedProblemFeedbacks: (params = {}) => {
    const userInfo = wx.getStorageSync('userInfo');
    const userId = userInfo?.id || 1;
    const { skip = 0, limit = 20, ...restParams } = params;
    return get('/problem-feedbacks/staff/assigned', { skip, limit, user_id: userId, ...restParams }, false);
  },

  // 8. 获取工作人员列表
  getStaffList: () => get('/staff', {}, false)
};

/**
 * 主任/科长相关接口 (manager API)
 */
const managerApi = {
  // 1. 审批列表接口 - 按tab筛选 (all/pending/completed)
  getApprovalList: (tab = 'all') => get('/manager/approval', { tab }, false),

  // 2. 查看工单详情接口
  getApprovalDetail: (feedbackId) => get(`/manager/approval/${feedbackId}`, {}, false),

  // 3. 审批操作接口
  // action: approve-通过, reject-驳回, transfer-转交, assign-指派, urge-催办, reassign-转派
  // reason: 驳回理由 (action=reject时必填)
  // transfer_to: 转交人员ID (action=transfer/reassign时必填)
  // assign_to: 指派人员ID (action=assign时必填)
  approvalAction: (id, action, params = {}) =>
    post(`/manager/approval/${id}/action`, {
      action,
      ...params
    }, false),

  // 4. 看板统计接口
  getDashboard: () => get('/manager/dashboard', {}, false),

  // 5. 管理页面接口 - 获取工作人员列表
  getManageData: () => get('/manager/manage', {}, false),

  // 6. 手动派单接口
  assignOrder: (feedbackId, staffId) =>
    post(`/manager/assign/${feedbackId}`, { staff_id: staffId }, false),

  // 7. 场景类型管理接口
  getVenueTypes: () => get('/venue-types', {}, false),
  
  createVenueType: (data) => {
    const { type_code, name, icon, description, time_interval, start_hour, end_hour, capacity } = data;
    return post('/venue-types', {
      type_code,
      name,
      icon,
      description,
      time_interval,
      start_hour,
      end_hour,
      capacity
    }, false);
  },
  
  updateVenueType: (id, data) => {
    const params = {};
    if (data.type_code !== undefined) params.type_code = data.type_code;
    if (data.name !== undefined) params.name = data.name;
    if (data.icon !== undefined) params.icon = data.icon;
    if (data.description !== undefined) params.description = data.description;
    if (data.time_interval !== undefined) params.time_interval = data.time_interval;
    if (data.start_hour !== undefined) params.start_hour = data.start_hour;
    if (data.end_hour !== undefined) params.end_hour = data.end_hour;
    if (data.capacity !== undefined) params.capacity = data.capacity;
    if (data.is_active !== undefined) params.is_active = data.is_active;
    return put(`/venue-types/${id}`, params, false);
  },
  
  deleteVenueType: (id) => del(`/venue-types/${id}`, {}, false),

  // 8. 场馆工作人员管理接口 (从users表获取role=staff_venue的用户)
  getVenueStaff: () => get('/venue-staff', {}, false),
  
  createVenueStaff: (data) => {
    const { username, password, nickname, phone } = data;
    return post('/venue-staff', { username, password, nickname, phone }, false);
  },
  
  updateVenueStaff: (id, data) => {
    const params = {};
    if (data.nickname !== undefined) params.nickname = data.nickname;
    if (data.phone !== undefined) params.phone = data.phone;
    if (data.is_active !== undefined) params.is_active = data.is_active;
    return put(`/venue-staff/${id}`, params, false);
  },
  
  deleteVenueStaff: (id) => del(`/venue-staff/${id}`, {}, false),

  // 9. 场馆管理接口
  getVenues: () => get('/venue', {}, false),
  
  getVenue: (id) => get(`/venue/${id}`, {}, false),
  
  createVenue: (data) => {
    const { name, venue_type, address, phone, description, capacity } = data;
    return post('/venue', { name, venue_type, address, phone, description, capacity }, false);
  },
  
  updateVenue: (id, data) => {
    const params = {};
    if (data.name !== undefined) params.name = data.name;
    if (data.venue_type !== undefined) params.venue_type = data.venue_type;
    if (data.address !== undefined) params.address = data.address;
    if (data.phone !== undefined) params.phone = data.phone;
    if (data.description !== undefined) params.description = data.description;
    if (data.capacity !== undefined) params.capacity = data.capacity;
    return put(`/venue/${id}`, params, false);
  },
  
  deleteVenue: (id) => del(`/venue/${id}`, {}, false),
  
  assignVenueStaff: (venueId, data) => {
    return post(`/venue/${venueId}/staff`, data, false);
  },

  // 10. 入口管理接口
  getEntrances: (page = 1, pageSize = 10, keyword = '') => {
    return get('/entrances', { page, page_size: pageSize, keyword }, true);
  },
  
  getEntranceList: () => get('/entrances/list', {}, false),
  
  getEntrance: (id) => get(`/entrances/${id}`, {}, true),
  
  createEntrance: (data) => {
    const { name, code, type, sort_order, description } = data;
    return post('/entrances', { name, code, type, sort_order, description }, true);
  },
  
  updateEntrance: (id, data) => {
    const params = {};
    if (data.name !== undefined) params.name = data.name;
    if (data.code !== undefined) params.code = data.code;
    if (data.type !== undefined) params.type = data.type;
    if (data.sort_order !== undefined) params.sort_order = data.sort_order;
    if (data.description !== undefined) params.description = data.description;
    return put(`/entrances/${id}`, params, true);
  },
  
  deleteEntrance: (id) => del(`/entrances/${id}`, {}, true)
};

/**
 * 角色切换接口
 */
const roleApi = {
  // 请求角色切换（第一步：confirm=false 获取确认信息）
  // 确认角色切换（第二步：confirm=true 执行切换）
  switchRole: (targetRole, confirm = false) => {
    const data = {
      target_role: targetRole,
      confirm: confirm === true
    };
    console.log('switchRole 请求参数:', data);
    return post('/switch-role', data);
  }
};

/**
 * 预约相关接口
 */
const reservationApi = {
  // 批量创建预约
  batchCreate: (data) => post('/reservations/batch', data, true),
  
  // 获取用户预约列表
  getUserReservations: (params = {}) => get('/reservations/me', params, true),
  
  // 取消预约
  cancelReservation: (id) => del(`/reservations/${id}`, {}, true),
  
  // 获取所有预约（场馆工作人员用）
  getReservations: (params = {}) => get('/reservations', params, true),
  
  // 获取工作人员授权场馆的预约列表
  getStaffVenueReservations: (params = {}) => get('/reservations/staff/venues', params, true),
  
  // 更新预约状态（场馆工作人员用）
  updateReservationStatus: (id, data) => post(`/reservations/${id}/status`, data, true),
  
  // 更新预约（用户自己用）
  updateReservation: (id, data) => put(`/reservations/${id}`, data, true),
  
  // 获取预约详情
  getReservationDetail: (id) => get(`/reservations/${id}`, {}, true),
  
  // 获取指定日期和服务类型的已占用时间段
  getOccupiedTimeSlots: (serviceType, date) => get('/occupied-slots', { service_type: serviceType, date: date }, false)
};

/**
 * 场馆相关接口
 */
const venueApi = {
  // 获取场馆信息
  getVenueInfo: (venueType = 'pingpong') => get('/venue/info', { venue_type: venueType }, false),
  
  // 更新场馆信息
  updateVenueInfo: (data) => put('/venue/info', data, false),
  
  // 获取场馆统计数据
  getVenueStats: (venueType = 'pingpong') => get('/venue/stats', { venue_type: venueType }, false),
  
  // 获取时间配置
  getTimeConfig: (venueType = 'pingpong') => get('/venue/time-config', { venue_type: venueType }, false),
  
  // 更新时间配置
  updateTimeConfig: (data) => put('/venue/time-config', data, false),
  
  // 获取工作人员被授权管理的场馆列表（后端根据当前登录用户自动获取）
  getStaffVenues: () => get('/venue/staff/venues', {}, true),
  
  // 工作人员更新被授权场馆的信息
  updateStaffVenue: (venueId, userId, data) => put(`/venue/staff/venue/${venueId}?user_id=${userId}`, data, false),
  
  // 获取工作人员授权场馆的统计数据
  getStaffVenueStats: (userId, venueId = null) => {
    const params = { user_id: userId };
    if (venueId) {
      params.venue_id = venueId;
    }
    return get('/venue/staff/stats', params, true);
  }
};

/**
 * 用户信息相关接口
 */
const userApi = {
  // 获取用户信息
  getUserInfo: () => get('/users/info', {}, true),
  
  // 更新用户信息
  updateUserInfo: (data) => put('/users/info', data, true),
};

/**
 * 食品安全相关接口
 */
const foodSafetyApi = {
  // 获取检测报告列表
  getReports: () => get('/food-safety/reports', {}, false),
  
  // 创建检测报告
  createReport: (data) => post('/food-safety/reports', data, false),
  
  // 更新检测报告
  updateReport: (id, data) => put(`/food-safety/reports/${id}`, data, false),
  
  // 删除检测报告
  deleteReport: (id) => del(`/food-safety/reports/${id}`, {}, false),
  
  // 获取留样记录列表
  getSamples: () => get('/food-safety/samples', {}, false),
  
  // 创建留样记录
  createSample: (data) => post('/food-safety/samples', data, false),
  
  // 更新留样记录
  updateSample: (id, data) => put(`/food-safety/samples/${id}`, data, false),
  
  // 删除留样记录
  deleteSample: (id) => del(`/food-safety/samples/${id}`, {}, false),
  
  // 获取食材溯源列表
  getTraces: () => get('/food-safety/traces', {}, false),
  
  // 创建食材溯源记录
  createTrace: (data) => post('/food-safety/traces', data, false),
  
  // 更新食材溯源记录
  updateTrace: (id, data) => put(`/food-safety/traces/${id}`, data, false),
  
  // 删除食材溯源记录
  deleteTrace: (id) => del(`/food-safety/traces/${id}`, {}, false)
};

/**
 * 用户管理相关接口（管理员用）
 */
const usersApi = {
  // 获取用户列表
  getUsers: (params = {}) => {
    const { skip = 0, limit = 10, role, ...restParams } = params;
    const requestParams = { skip, limit, ...restParams };
    // 只有当role有值时才传递该参数
    if (role) {
      requestParams.role = role;
    }
    return get('/users', requestParams, false);
  },
  
  // 创建用户
  createUser: (data) => post('/users', data, false),
  
  // 更新用户
  updateUser: (id, data) => put(`/users/${id}`, data, false),
  
  // 删除用户
  deleteUser: (id) => del(`/users/${id}`, {}, false)
};

/**
 * 餐厅相关接口
 */
const restaurantApi = {
  // 获取菜品列表
  getDishes: (params = {}) => get('/restaurant/dishes', params, false),
  
  // 获取菜品分类
  getCategories: () => get('/restaurant/categories', {}, false),
  
  // 获取今日概况
  getTodayOverview: () => get('/restaurant/overview/today', {}, false),
  
  // 创建菜品
  createDish: (data) => post('/restaurant/dishes', data, false),
  
  // 更新菜品
  updateDish: (id, data) => put(`/restaurant/dishes/${id}`, data, false),
  
  // 获取菜品详情
  getDish: (id) => get(`/restaurant/dishes/${id}`, {}, false),
  
  // 删除菜品
  deleteDish: (id) => del(`/restaurant/dishes/${id}`, {}, false),
  
  // 创建订单
  createOrder: (data) => post('/restaurant/orders', data, true),
  
  // 获取订单列表
  getOrders: (params = {}) => get('/restaurant/orders', params, true),
  
  // 获取订单详情
  getOrder: (id) => get(`/restaurant/orders/${id}`, {}, true),
  
  // 更新订单状态
  updateOrderStatus: (id, status) => put(`/restaurant/orders/${id}/status`, { status }, true),
  
  // 获取销售统计数据
  getSalesStats: (startDate, endDate) => get('/restaurant/stats/sales', { start_date: startDate, end_date: endDate }, true),
  
  // 删除订单
  deleteOrder: (orderId) => del(`/restaurant/orders/${orderId}`, {}, true),
  
  // 创建收货地址
  createAddress: (data) => post('/restaurant/addresses', data, true),
  
  // 获取用户地址列表
  getUserAddresses: () => get('/restaurant/addresses', {}, true),
  
  // 获取单个地址详情
  getAddress: (addressId) => get(`/restaurant/addresses/${addressId}`, {}, true),
  
  // 更新地址
  updateAddress: (addressId, data) => put(`/restaurant/addresses/${addressId}`, data, true),
  
  // 删除地址
  deleteAddress: (addressId) => del(`/restaurant/addresses/${addressId}`, {}, true),
  
  // 设置默认地址
  setDefaultAddress: (addressId) => post(`/restaurant/addresses/${addressId}/set-default`, {}, true),
  
  // 设置上次使用地址
  setLastUsedAddress: (addressId) => post(`/restaurant/addresses/${addressId}/set-last-used`, {}, true)
};

module.exports = {
  homeApi,
  authApi,
  feedbackApi,
  announcementApi,
  notificationApi,
  serviceApi,
  staffApi,
  managerApi,
  roleApi,
  reservationApi,
  venueApi,
  userApi,
  usersApi,
  restaurantApi,
  foodSafetyApi,
  permissionApi
};

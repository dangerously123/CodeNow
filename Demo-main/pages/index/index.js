// 引入 API
const { homeApi, announcementApi, roleApi } = require('../../utils/api');
const { getAnnouncementSocketInstance } = require('../../utils/socket');

Page({
  data: {
    appInfo: {},
    user: {},
    coreServices: [],
    announcements: [],
    unreadCount: 0,
    loading: false,
    cache: {
      data: null,
      lastUpdateTime: 0
    },
    lifeServices: [
      { id: 'reservation', name: '预约服务', desc: '预约各类便民服务', icon: '📅', bgColor: 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)' },
      { id: 'restaurant', name: '外卖送餐', desc: '美味餐食送到家', icon: '🍽️', bgColor: 'linear-gradient(135deg, #f093fb 0%, #f5576c 100%)' },
      { id: 'maintenance', name: '物业维修', desc: '水电气设备维修', icon: '🔧', bgColor: 'linear-gradient(135deg, #4facfe 0%, #00f2fe 100%)' },
      { id: 'food_safety', name: '放心食安', desc: '食品安全保障', icon: '✅', bgColor: 'linear-gradient(135deg, #43e97b 0%, #38f9d7 100%)' },
      { id: 'report', name: '问题反馈', desc: '反馈问题建议', icon: '💬', bgColor: 'linear-gradient(135deg, #fa709a 0%, #fee140 100%)' },
      { id: 'my-reservations', name: '我的预约', desc: '查看预约记录', icon: '📋', bgColor: 'linear-gradient(135deg, #a8edea 0%, #fed6e3 100%)' },
      { id: 'my-orders', name: '我的订单', desc: '查看订单状态', icon: '📦', bgColor: 'linear-gradient(135deg, #ff9a9e 0%, #fecfef 100%)' },
      { id: 'query', name: '进度查询', desc: '查询服务进度', icon: '🔍', bgColor: 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)' }
    ],
    displayServices: [],
    feedbackServices: [
      { id: 'report', name: '随手拍', desc: '问题上报，一键反馈', icon: '📸' }
    ]
  },

  async onLoad() {
    console.log('首页加载');
    // 检查登录状态
    this.checkLoginStatus();
    // 初始化显示的服务（最多显示4个）
    this.initDisplayServices();
    // 加载首页数据
    await this.loadHomeData();
    // 连接公告WebSocket
    this.connectAnnouncementSocket();
    
    // 监听本地存储变化，实现实时更新
    this.setupStorageListener();
  },

  // 设置本地存储监听器
  setupStorageListener() {
    // 监听storage变化
    try {
      wx.onStorageChange((res) => {
        console.log('Storage变化:', res.key, res.newValue);
        // 如果用户信息或更新标志位变化，刷新页面数据
        if (res.key === 'userInfo' || res.key === 'userInfoUpdated') {
          console.log('用户信息已更新，刷新首页');
          this.loadHomeData();
        }
      });
    } catch (error) {
      console.error('设置storage监听器失败:', error);
    }
  },

  // 初始化显示的服务（只显示指定的三个服务）
  initDisplayServices() {
    const { lifeServices } = this.data;
    // 只显示预约服务、物业维修、放心食安三个服务
    const displayServices = lifeServices.filter(item => 
      ['reservation', 'maintenance', 'food_safety'].includes(item.id)
    );
    this.setData({ displayServices });
  },

  onUnload() {
    // 页面卸载时关闭WebSocket连接
    this.disconnectAnnouncementSocket();
  },

  connectAnnouncementSocket() {
    try {
      const socket = getAnnouncementSocketInstance();
      
      // 监听公告更新消息
      socket.on('announcement_update', (data) => {
        console.log('收到公告更新:', data);
        this.handleAnnouncementUpdate(data);
      });

      // 连接WebSocket
      socket.connect().then(() => {
        console.log('公告WebSocket连接成功');
      }).catch((error) => {
        console.error('公告WebSocket连接失败:', error);
      });
    } catch (error) {
      console.error('初始化公告WebSocket失败:', error);
    }
  },

  disconnectAnnouncementSocket() {
    try {
      const socket = getAnnouncementSocketInstance();
      socket.close();
      console.log('公告WebSocket已关闭');
    } catch (error) {
      console.error('关闭公告WebSocket失败:', error);
    }
  },

  handleAnnouncementUpdate(message) {
    const { action, announcement_id, title } = message;
    console.log(`公告${action}: ${title} (ID: ${announcement_id})`);

    // 刷新公告数据
    this.loadAnnouncements();

    // 显示Toast提示
    if (action === 'created') {
      wx.showToast({
        title: `📢 新公告: ${title}`,
        icon: 'none',
        duration: 3000
      });
    } else if (action === 'deleted') {
      wx.showToast({
        title: `公告"${title}"已删除`,
        icon: 'none',
        duration: 3000
      });
    }
  },

  async loadAnnouncements() {
    try {
      const data = await announcementApi.getLatest();
      const allAnnouncements = (data || []).map(item => ({
        ...item,
        time: this.formatDateTime(item.published_at || item.time)
      }));
      
      // 最多显示3条公告
      const displayedAnnouncements = allAnnouncements.slice(0, 3);
      
      this.setData({
        announcements: displayedAnnouncements,
        allAnnouncements: allAnnouncements,
        'cache.lastUpdateTime': Date.now()
      });
      
      console.log('公告数据已刷新:', allAnnouncements);
    } catch (error) {
      console.error('刷新公告失败:', error);
    }
  },

  async onShow() {
    console.log('首页显示');
    // 每次显示页面时都刷新用户信息，确保实时更新
    await this.loadHomeData();
  },

  // 检查登录状态
  checkLoginStatus() {
    const isLoggedIn = wx.getStorageSync('isLoggedIn');
    const token = wx.getStorageSync('access_token');
    if (!isLoggedIn || !token) {
      // 未登录，跳转到登录页面
      wx.redirectTo({
        url: '/pages/login/login'
      });
    }
  },

  // 加载首页数据
  async loadHomeData() {
    this.setData({ loading: true });

    try {
      // 调用后端首页接口
      const homeData = await homeApi.getHomeData();
      console.log('首页数据:', homeData);

      // 处理核心服务数据，确保名称显示中文
      const coreServices = (homeData.core_services || []).map(service => {
        // 强制使用 emoji 图标，忽略后端返回的 icon 字段
        const emojiIcon = this.getServiceIcon(service.id);
        const processedService = {
          ...service,
          name: this.getServiceName(service.id, service.name),
          icon: emojiIcon  // 强制使用 emoji
        };
        console.log('处理服务:', service.id, '->', processedService.name, '图标:', processedService.icon);
        return processedService;
      });

      console.log('处理后的服务列表:', coreServices);

      // 格式化公告时间，并限制最多显示3条
      const allAnnouncements = (homeData.announcements || []).map(item => ({
        ...item,
        time: this.formatDateTime(item.published_at || item.time)
      }));
      
      // 最多显示3条公告
      const displayedAnnouncements = allAnnouncements.slice(0, 3);
      
      // 获取本地存储的用户信息，确保显示最新的头像和昵称
      const storedUserInfo = wx.getStorageSync('userInfo') || {};
      
      // 合并用户信息：优先使用本地存储的最新数据
      const userInfo = {
        ...homeData.user,
        ...storedUserInfo,
        // 字段名归一化
        avatar_url: storedUserInfo.avatarUrl || storedUserInfo.avatar_url || homeData.user?.avatar_url,
        nickname: storedUserInfo.nickname || storedUserInfo.name || homeData.user?.nickname || homeData.user?.name
      };
      
      // 更新页面数据 - 使用新的数据结构
      this.setData({
        appInfo: homeData.app_info || {},
        user: userInfo,
        coreServices: coreServices,
        announcements: displayedAnnouncements,
        allAnnouncements: allAnnouncements,
        feedbackStats: homeData.feedback_stats || {},
        unreadCount: homeData.unread_count?.total || 0,
        loading: false,
        'cache.data': homeData,
        'cache.lastUpdateTime': Date.now()
      }, () => {
        console.log('页面数据已更新，coreServices:', this.data.coreServices);
      });
    } catch (error) {
      console.error('加载首页数据失败:', error);
      
      // 使用本地存储的用户信息作为后备
      const storedUserInfo = wx.getStorageSync('userInfo') || {};
      const userInfo = {
        avatar_url: storedUserInfo.avatarUrl || storedUserInfo.avatar_url,
        nickname: storedUserInfo.nickname || storedUserInfo.name || '住户',
        role_display: storedUserInfo.role_display || '住户'
      };
      
      this.setData({ 
        loading: false,
        announcements: [],
        user: userInfo
      });

      // 不使用模拟数据，显示空列表
    }
  },

  // 格式化日期时间（处理UTC时间，转换为北京时间）
  formatDateTime(dateStr) {
    if (!dateStr) return '';
    
    try {
      let timeStr = dateStr;
      
      if (typeof timeStr === 'string') {
        timeStr = timeStr.replace('T', ' ');
      }
      
      const date = new Date(timeStr);
      
      if (isNaN(date.getTime())) {
        return dateStr;
      }
      
      const year = date.getFullYear();
      const month = String(date.getMonth() + 1).padStart(2, '0');
      const day = String(date.getDate()).padStart(2, '0');
      const hours = String(date.getHours()).padStart(2, '0');
      const minutes = String(date.getMinutes()).padStart(2, '0');
      
      return `${year}-${month}-${day} ${hours}:${minutes}`;
    } catch (error) {
      console.error('时间格式化错误:', error, dateStr);
      return dateStr;
    }
  },
  
  // 服务名称映射（确保显示中文）
  getServiceName(id, defaultName) {
    const nameMap = {
      'fault_report': '故障报修',
      'repair': '故障报修',
      'reservation': '预约',
      'calendar': '预约',
      'feedback': '问题反馈',
      'restaurant': '餐厅',
      'staurant': '餐厅'
    };
    // 如果 id 是 undefined 或 null，使用 defaultName
    if (!id) {
      return defaultName || '未知服务';
    }
    // 转换为小写进行匹配
    const lowerId = String(id).toLowerCase();
    return nameMap[lowerId] || defaultName || '未知服务';
  },

  // 获取服务图标
  getServiceIcon(id) {
    const iconMap = {
      'fault_report': '🔧',
      'repair': '🔧',
      'reservation': '📅',
      'calendar': '📅',
      'feedback': '💬',
      'restaurant': '🍽️',
      'staurant': '🍽️'
    };
    // 如果 id 是 undefined 或 null，返回默认图标
    if (!id) {
      return '🔹';
    }
    // 转换为小写进行匹配
    const lowerId = String(id).toLowerCase();
    return iconMap[lowerId] || '🔹';
  },

  // 加载模拟数据（备用）
  loadMockData() {
    const mockData = {
      app_info: {
        name: '智慧社区服务'
      },
      user: wx.getStorageSync('userInfo') || {},
      core_services: [
        { id: 'fault_report', name: '故障报修', color: '#3B82F6', icon: '🔧' },
        { id: 'reservation', name: '预约', color: '#10B981', icon: '📅' },
        { id: 'feedback', name: '问题反馈', color: '#F59E0B', icon: '💬' },
        { id: 'restaurant', name: '餐厅', color: '#EF4444', icon: '🍽️' }
      ],
      announcements: [
        {
          id: 1,
          title: '院区停水通知',
          summary: '因管道维修，院区将于3月11日上午9:00-12:00停水',
          time: '2026-03-10 09:00'
        },
        {
          id: 2,
          title: '垃圾分类宣传活动',
          summary: '本周末将在院区广场举办垃圾分类宣传活动',
          time: '2026-03-08 14:30'
        },
        {
          id: 3,
          title: '电梯维护通知',
          summary: '下周一起将对各栋电梯进行例行维护',
          time: '2026-03-05 16:00'
        }
      ],
      unreadCount: 0
    };

    // 处理模拟数据中的服务名称和图标
    const coreServices = mockData.core_services.map(service => ({
      ...service,
      name: this.getServiceName(service.id, service.name),
      icon: this.getServiceIcon(service.id)  // 强制使用 emoji 图标
    }));

    // 最多显示3条公告
      const displayedAnnouncements = mockData.announcements.slice(0, 3);
      
      this.setData({
        appInfo: mockData.app_info,
        user: mockData.user,
        coreServices: coreServices,
        announcements: displayedAnnouncements,
        allAnnouncements: mockData.announcements,
        feedbackStats: mockData.feedback_stats || {},
        unreadCount: mockData.unreadCount
      });
  },

  // 切换角色 - 使用后端两步确认接口
  async switchRole() {
    // 从首页数据中获取角色切换配置
    const homeData = this.data.cache.data;
    const roleSwitch = homeData?.role_switch;

    if (!roleSwitch || !roleSwitch.enabled) {
      wx.showToast({ title: '角色切换功能未启用', icon: 'none' });
      return;
    }

    const availableRoles = roleSwitch.available_roles || [];
    const items = availableRoles.map(r => r.label);

    wx.showActionSheet({
      itemList: items,
      success: async (res) => {
        const selectedRole = availableRoles[res.tapIndex];

        if (!selectedRole) {
          wx.showToast({ title: '选择无效', icon: 'none' });
          return;
        }

        // 第一步：请求后端确认
        try {
          wx.showLoading({ title: '请求中...' });
          const confirmRes = await roleApi.switchRole(selectedRole.value, false);
          wx.hideLoading();

          if (confirmRes.need_confirm) {
            // 需要用户确认，显示确认对话框
            wx.showModal({
              title: confirmRes.title || '切换角色',
              content: confirmRes.message || `确定要切换到「${selectedRole.label}」角色吗？`,
              confirmText: '确认切换',
              cancelText: '取消',
              success: (modalRes) => {
                if (modalRes.confirm) {
                  // 用户确认，执行第二步
                  this.doSwitchRole(selectedRole.value);
                }
              }
            });
          } else if (confirmRes.success) {
            // 不需要确认，直接切换
            this.handleSwitchSuccess(confirmRes);
          }
        } catch (error) {
          wx.hideLoading();
          console.error('角色切换请求失败:', error);
          wx.showToast({ title: '请求失败', icon: 'none' });
        }
      }
    });
  },

  // 执行角色切换（第二步：confirm=true）
  async doSwitchRole(targetRole) {
    try {
      wx.showLoading({ title: '切换中...' });
      const switchRes = await roleApi.switchRole(targetRole, true);
      wx.hideLoading();

      if (switchRes.success) {
        this.handleSwitchSuccess(switchRes);
      } else {
        wx.showToast({ title: switchRes.message || '切换失败', icon: 'none' });
      }
    } catch (error) {
      wx.hideLoading();
      console.error('角色切换失败:', error);
      wx.showToast({ title: '切换失败', icon: 'none' });
    }
  },

  // 处理切换成功
  handleSwitchSuccess(switchRes) {
    // 保存角色信息
    if (switchRes.role) {
      wx.setStorageSync('userRole', switchRes.role);
      wx.setStorageSync('userInfo', {
        ...wx.getStorageSync('userInfo'),
        role: switchRes.role
      });
    }

    // 保存新的 token（如果返回了）
    if (switchRes.access_token) {
      wx.setStorageSync('access_token', switchRes.access_token);
      console.log('角色切换 - 新token已保存');
    }

    wx.showToast({
      title: switchRes.message || '切换成功',
      icon: 'success',
      complete: () => {
        // 延迟跳转到对应页面
        setTimeout(() => {
          const targetPath = switchRes.path || '/pages/index/index';

          // 判断是 navigateTo 还是 switchTab
          if (targetPath.includes('/worker/') || targetPath.includes('/manager/') || targetPath.includes('/venue-staff/')) {
            wx.navigateTo({
              url: targetPath,
              fail: (err) => {
                console.error('跳转失败:', err);
                wx.showModal({
                  title: '跳转失败',
                  content: '页面跳转失败，请重试',
                  showCancel: false
                });
              }
            });
          } else {
            wx.switchTab({
              url: targetPath,
              fail: (err) => {
                console.error('跳转失败:', err);
              }
            });
          }
        }, 500);
      }
    });
  },

  // 显示所有服务
  showAllServices() {
    console.log('showAllServices called');
    wx.navigateTo({
      url: '/pages/services-list/services-list',
      success: () => {
        console.log('成功跳转到服务列表页面');
      },
      fail: (err) => {
        console.error('跳转服务列表页面失败:', err);
        wx.showToast({
          title: '跳转失败',
          icon: 'none'
        });
      }
    });
  },

  // 根据服务ID导航
  navigateToServiceById(serviceId) {
    console.log('navigateToServiceById called with serviceId:', serviceId);
    
    const serviceMap = {
      'fault_report': '/pages/report/report',
      'feedback': '/pages/feedback/feedback',
      'reservation': '/pages/reservation/index',
      'calendar': '/pages/reservation/index',
      'restaurant': '/pages/restaurant/restaurant',
      'report': '/pages/report/report',
      'food_safety': '/pages/food-safety/food-safety',
      'takeout': '/pages/restaurant/restaurant',
      'maintenance': '/pages/maintenance/maintenance',
      'my-reservations': '/pages/my-reservations/my-reservations',
      'my-orders': '/pages/my-orders/my-orders',
      'query': '/pages/query/query'
    };

    const url = serviceMap[serviceId];
    console.log('Navigation URL:', url);

    if (url) {
      wx.navigateTo({ 
        url,
        success: () => {
          console.log('Navigation success');
        },
        fail: (err) => {
          console.error('Navigation failed:', err);
          wx.showToast({
            title: '跳转失败',
            icon: 'none'
          });
        }
      });
    } else {
      wx.showToast({
        title: '功能开发中',
        icon: 'none'
      });
    }
  },

  // 导航到服务
  navigateToService(e) {
    const serviceId = e.currentTarget.dataset.id;
    this.navigateToServiceById(serviceId);
  },

  // 跳转到公告页面
  navigateToAnnouncement() {
    wx.navigateTo({
      url: '/pages/notification/notification'
    });
  },

  // 查看公告详情
  viewAnnouncementDetail(e) {
    const id = e.currentTarget.dataset.id;
    wx.navigateTo({
      url: `/pages/notification/notification?id=${id}`
    });
  },

  // 跳转到查询页面
  navigateToQuery(e) {
    const status = e.currentTarget.dataset.status;
    const url = status ? `/pages/query/query?status=${status}` : '/pages/query/query';
    wx.navigateTo({ url });
  },

  // 下拉刷新
  async onPullDownRefresh() {
    await this.loadHomeData();
    wx.stopPullDownRefresh();
  }
});

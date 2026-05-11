// 工作人员统计页面
const { staffApi, feedbackApi } = require('../../../utils/api');
const { validatePermission } = require('../../../utils/permission');

Page({
  data: {
    // 统计周期
    currentPeriod: 'week',
    periods: [
      { key: 'day', label: '今日' },
      { key: 'week', label: '本周' },
      { key: 'month', label: '本月' }
    ],
    // 统计数据
    stats: {
      total: 0,
      completed: 0,
      avgRating: 0,
      completionRate: 0
    },
    // 按状态统计
    statusStats: {
      pending: 0,
      processing: 0,
      completed: 0,
      rejected: 0
    },
    // 按类型统计
    typeStats: [],
    // 反馈分类映射
    categoryMap: {},
    loading: false,
    // 用户角色
    userRole: ''
  },

  onLoad() {
    console.log('统计页面加载');
    // 权限检查
    if (!validatePermission('/pages/worker/stats/index')) {
      return;
    }
    
    // 获取用户角色
    const userInfo = wx.getStorageSync('userInfo');
    if (userInfo && userInfo.role) {
      this.setData({ userRole: userInfo.role });
    }
    
    // 先获取反馈分类，再加载统计数据
    this.loadFeedbackCategories();
  },
  
  // 加载反馈分类
  async loadFeedbackCategories() {
    try {
      const categories = await feedbackApi.getFeedbackCategories({ page_size: 100 });
      const categoryMap = {};
      
      // 构建分类映射
      if (categories && categories.items) {
        categories.items.forEach(category => {
          categoryMap[category.id] = category.name;
        });
      }
      
      this.setData({ categoryMap });
      // 加载统计数据
      this.loadStats();
    } catch (error) {
      console.error('加载反馈分类失败:', error);
      // 即使获取分类失败，也继续加载统计数据
      this.loadStats();
    }
  },

  // 切换统计周期
  switchPeriod(e) {
    const period = e.currentTarget.dataset.key;
    this.setData({ currentPeriod: period });
    this.loadStats(period);
  },

  // 加载统计数据
  async loadStats(period = 'week') {
    this.setData({ loading: true });
    try {
      const statsData = await staffApi.getStats(period);
      console.log('统计数据:', statsData);

      // 解析后端返回的数据结构
      const summary = statsData.summary || {};
      const statusStats = statsData.by_status || {};
      
      // 处理类型统计数据，添加显示名称并去重
      const typeStats = [];
      const typeMap = {};
      
      (statsData.by_type || []).forEach(item => {
        const typeName = this.getCategoryText(item.type);
        
        // 检查是否是有效的分类（在数据库中存在）
        if (typeName !== item.type || Object.keys(this.data.categoryMap).includes(item.type)) {
          // 去重处理
          if (!typeMap[typeName]) {
            typeMap[typeName] = {
              type: item.type,
              count: item.count,
              typeName: typeName
            };
          } else {
            // 如果分类名称相同，合并数量
            typeMap[typeName].count += item.count;
          }
        }
      });
      
      // 转换为数组
      Object.values(typeMap).forEach(item => {
        typeStats.push(item);
      });
      
      this.setData({
        stats: {
          total: summary.total_orders || 0,
          completed: summary.completed_orders || 0,
          avgRating: summary.avg_rating || 0,
          completionRate: summary.completion_rate || 0
        },
        statusStats: {
          pending: statusStats.submitted || 0,
          processing: (statusStats.assigned || 0) + (statusStats.processing || 0),
          completed: (statusStats.completed || 0) + (statusStats.pending_review || 0),
          rejected: statusStats.rejected || 0
        },
        typeStats: typeStats,
        loading: false
      });
    } catch (error) {
      console.error('加载统计数据失败:', error);
      this.setData({ loading: false });
      wx.showToast({ title: '加载失败', icon: 'none' });
    }
  },

  // 获取分类文本
  getCategoryText(type) {
    // 优先使用从数据库获取的分类名称
    if (this.data.categoryMap[type]) {
      return this.data.categoryMap[type];
    }
    
    // 硬编码的默认映射作为 fallback
    const defaultCategoryMap = {
      'repair': '水电维修',
      'sanitation': '公共卫生',
      'safety': '安全隐患',
      'road_safety': '道路安全',
      'greening': '绿化养护',
      'equipment': '设备故障',
      'noise': '噪音扰民',
      'other': '其他'
    };
    return defaultCategoryMap[type] || type;
  },

  // 返回任务页面
  goToTasks() {
    const userInfo = wx.getStorageSync('userInfo');
    if (userInfo && userInfo.role === 'staff_restaurant') {
      wx.showToast({ title: '无权限访问', icon: 'none' });
      return;
    }
    wx.navigateBack({ delta: 1 });
  },

  // 跳转个人中心
  goToProfile() {
    wx.navigateTo({ url: '/pages/worker/profile/index' });
  },

  // 跳转到服务页面
  goToService() {
    wx.navigateTo({ url: '/pages/service/service' });
  },

  // 跳转到餐厅管理页面 - 仅对餐厅工作人员显示
  goToRestaurant() {
    const userInfo = wx.getStorageSync('userInfo');
    if (userInfo && userInfo.role === 'staff_restaurant') {
      wx.navigateTo({ url: '/pages/worker/restaurant/index' });
    } else {
      wx.showToast({ title: '无权限访问', icon: 'none' });
    }
  }
});

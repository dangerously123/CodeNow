const { serviceApi } = require('../../utils/api');
const { canUseFunction, validateLocationPermission } = require('../../utils/permission');

Page({
  data: {
    frequentlyUsed: [],
    feedbackStats: {},
    loading: false,
    permission: {}
  },

  onLoad() {
    console.log('服务页面加载');
    this.loadServices();
  },

  onShow() {
    console.log('服务页面显示');
    this.refreshPermission();
    this.loadServices();
  },

  async refreshPermission() {
    try {
      const location = await this.getLocation();
      if (location) {
        await validateLocationPermission(location.latitude, location.longitude, ['feedback', 'maintenance', 'announcement']);
      }
      const permission = wx.getStorageSync('permission');
      this.setData({ permission });
    } catch (error) {
      console.error('刷新权限失败:', error);
    }
  },

  getLocation() {
    return new Promise((resolve, reject) => {
      wx.getLocation({
        type: 'gcj02',
        success: resolve,
        fail: () => resolve(null)
      });
    });
  },

  async loadServices() {
    this.setData({ loading: true });

    try {
      const serviceData = await serviceApi.getServices();
      console.log('服务页面数据:', serviceData);

      this.setData({
        frequentlyUsed: serviceData.frequently_used || [],
        feedbackStats: serviceData.feedback_stats || {},
        loading: false
      });
    } catch (error) {
      console.error('加载服务页面数据失败:', error);
      this.setData({ loading: false });
      this.loadMockData();
    }
  },

  loadMockData() {
    const mockData = {
      frequently_used: [
        { id: 'my_feedbacks', name: '随手拍', count: 5 },
        { id: 'my_reservations', name: '我的预约', count: 0 },
        { id: 'my_problem_feedbacks', name: '物业维修', count: 0 },
        { id: 'my_orders', name: '我的订单', count: 0 }
      ],
      feedback_stats: {
        total: 5,
        pending: 0,
        completed: 5
      }
    };

    this.setData({
      frequentlyUsed: mockData.frequently_used,
      feedbackStats: mockData.feedback_stats
    });
  },

  navigateToFrequentService(e) {
    const serviceId = e.currentTarget.dataset.id;
    console.log('服务ID:', serviceId);

    const serviceMap = {
      'my_feedbacks': '/pages/query/query',
      'my_reservations': '/pages/my-reservations/my-reservations',
      'my_problem_feedbacks': '/pages/feedback-list/feedback-list',
      'my_orders': '/pages/my-orders/my-orders'
    };

    const url = serviceMap[serviceId];

    if (url) {
      wx.navigateTo({ url });
    } else {
      wx.showToast({
        title: '功能开发中',
        icon: 'none'
      });
    }
  },

  async onPullDownRefresh() {
    await this.loadServices();
    wx.stopPullDownRefresh();
  }
});
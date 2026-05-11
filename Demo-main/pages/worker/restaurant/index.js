const { restaurantApi } = require('../../../utils/api');

Page({
  data: {
    // 今日概览数据
    todayOrders: 0,
    todayRevenue: 0,
    pendingOrders: 0,
    loading: true,
    // 用户角色
    userRole: ''
  },

  onLoad() {
    console.log('餐厅管理页面加载');
    const userInfo = wx.getStorageSync('userInfo');
    if (!userInfo || !userInfo.role || (userInfo.role !== 'staff' && userInfo.role !== 'staff_restaurant')) {
      wx.showToast({ title: '无权限访问', icon: 'none' });
      setTimeout(() => {
        wx.navigateBack();
      }, 1000);
      return;
    }
    // 设置用户角色
    this.setData({ userRole: userInfo.role });
    this.loadOverviewData();
  },

  // 加载概览数据
  loadOverviewData() {
    this.setData({ loading: true });
    restaurantApi.getTodayOverview()
      .then(res => {
        console.log('今日概况数据:', res);
        if (res.code === 200) {
          this.setData({
            todayOrders: res.data.today_orders,
            todayRevenue: res.data.today_revenue,
            pendingOrders: res.data.pending_orders
          });
        }
      })
      .catch(err => {
        console.error('获取今日概况失败:', err);
        wx.showToast({
          title: '获取数据失败',
          icon: 'none'
        });
      })
      .finally(() => {
        this.setData({ loading: false });
      });
  },

  // 导航到菜品管理页面
  navigateToDishes() {
    wx.navigateTo({
      url: '/pages/worker/restaurant/dishes/index'
    });
  },

  // 导航到订单处理页面
  navigateToOrders() {
    wx.navigateTo({
      url: '/pages/worker/restaurant/orders/index'
    });
  },

  // 导航到统计分析页面
  navigateToStats() {
    wx.navigateTo({
      url: '/pages/worker/restaurant/stats/index'
    });
  },

  // 导航到食品安全管理页面
  navigateToFoodSafety() {
    wx.navigateTo({
      url: '/pages/worker/restaurant/food-safety/index'
    });
  },

  // 下拉刷新
  onPullDownRefresh() {
    this.loadOverviewData();
    wx.stopPullDownRefresh();
  },

  // 跳转到任务页面
  goToTasks() {
    const userInfo = wx.getStorageSync('userInfo');
    if (userInfo && userInfo.role === 'staff_restaurant') {
      wx.showToast({ title: '无权限访问', icon: 'none' });
      return;
    }
    wx.navigateTo({ url: '/pages/worker/task/index' });
  },

  // 跳转到统计页面
  goToStats() {
    const userInfo = wx.getStorageSync('userInfo');
    if (userInfo && userInfo.role === 'staff_restaurant') {
      wx.showToast({ title: '无权限访问', icon: 'none' });
      return;
    }
    wx.navigateTo({ url: '/pages/worker/stats/index' });
  },

  // 跳转到我的页面
  goToProfile() {
    const userInfo = wx.getStorageSync('userInfo');
    if (userInfo && userInfo.role === 'staff_restaurant') {
      // 跳转到餐厅工作人员专用的个人中心页面
      wx.navigateTo({ url: '/pages/worker/profile/index' });
    } else {
      // 跳转到通用的工作人员个人中心页面
      wx.navigateTo({ url: '/pages/worker/profile/index' });
    }
  }
});
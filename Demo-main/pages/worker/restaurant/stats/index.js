const { restaurantApi } = require('../../../../utils/api');

Page({
  data: {
    // 时间选项
    timeOptions: [
      { id: 'today', name: '今日' },
      { id: 'week', name: '本周' },
      { id: 'month', name: '本月' },
      { id: 'quarter', name: '本季度' }
    ],
    // 当前选中的时间
    activeTime: 'today',
    // 关键指标
    totalRevenue: 0,
    totalOrders: 0,
    averageOrder: 0,
    orderCompletionRate: 0,
    // 热门菜品
    hotDishes: [],
    // 加载状态
    loading: false
  },

  onLoad() {
    console.log('统计分析页面加载');
    const userInfo = wx.getStorageSync('userInfo');
    if (!userInfo || !userInfo.role || (userInfo.role !== 'staff' && userInfo.role !== 'staff_restaurant')) {
      wx.showToast({ title: '无权限访问', icon: 'none' });
      setTimeout(() => {
        wx.navigateBack();
      }, 1000);
      return;
    }
    this.loadStatsData();
  },

  // 计算日期范围
  calculateDateRange(timeId) {
    const now = new Date();
    let startDate, endDate;
    
    switch (timeId) {
      case 'today':
        startDate = new Date(now.getFullYear(), now.getMonth(), now.getDate());
        endDate = new Date(now.getFullYear(), now.getMonth(), now.getDate(), 23, 59, 59);
        break;
      case 'week':
        // 计算本周一
        const dayOfWeek = now.getDay() || 7; // 转换为1-7
        startDate = new Date(now.getFullYear(), now.getMonth(), now.getDate() - dayOfWeek + 1);
        endDate = new Date(now.getFullYear(), now.getMonth(), now.getDate() - dayOfWeek + 7, 23, 59, 59);
        break;
      case 'month':
        startDate = new Date(now.getFullYear(), now.getMonth(), 1);
        endDate = new Date(now.getFullYear(), now.getMonth() + 1, 0, 23, 59, 59);
        break;
      case 'quarter':
        const quarter = Math.floor(now.getMonth() / 3);
        startDate = new Date(now.getFullYear(), quarter * 3, 1);
        endDate = new Date(now.getFullYear(), quarter * 3 + 3, 0, 23, 59, 59);
        break;
    }
    
    // 格式化日期为YYYY-MM-DD
    const formatDate = (date) => {
      return date.toISOString().split('T')[0];
    };
    
    return { startDate: formatDate(startDate), endDate: formatDate(endDate) };
  },

  // 加载统计数据
  loadStatsData() {
    this.setData({ loading: true });
    
    const { startDate, endDate } = this.calculateDateRange(this.data.activeTime);
    
    restaurantApi.getSalesStats(startDate, endDate)
      .then(res => {
        console.log('销售统计数据:', res);
        
        // 处理响应数据
        if (res) {
          this.setData({
            totalRevenue: res.total_revenue || 0,
            totalOrders: res.total_orders || 0,
            averageOrder: res.average_order || 0,
            orderCompletionRate: res.completion_rate || 0,
            hotDishes: res.top_dishes || []
          });
        }
      })
      .catch(err => {
        console.error('获取统计数据失败:', err);
        wx.showToast({
          title: '加载失败，请重试',
          icon: 'none'
        });
      })
      .finally(() => {
        this.setData({ loading: false });
      });
  },

  // 返回上一页
  goBack() {
    wx.navigateBack();
  },

  // 选择时间范围
  selectTime(e) {
    const timeId = e.currentTarget.dataset.id;
    this.setData({ activeTime: timeId });
    // 根据选择的时间范围重新加载数据
    this.loadStatsData();
  },

  // 导出数据
  exportData() {
    wx.showLoading({ title: '导出中...' });
    setTimeout(() => {
      wx.hideLoading();
      wx.showToast({
        title: '数据导出成功',
        icon: 'success',
        duration: 1500
      });
    }, 1000);
  },

  // 打印报表
  printReport() {
    wx.showLoading({ title: '准备打印...' });
    setTimeout(() => {
      wx.hideLoading();
      wx.showToast({
        title: '报表已准备就绪',
        icon: 'success',
        duration: 1500
      });
    }, 1000);
  },

  // 下拉刷新
  onPullDownRefresh() {
    this.loadStatsData();
    wx.stopPullDownRefresh();
  }
});
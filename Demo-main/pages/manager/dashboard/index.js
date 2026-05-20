// 引入 API
const { managerApi } = require('../../../utils/api');
const { validatePermission } = require('../../../utils/permission');

Page({
  data: {
    // 统计数据
    stats: {
      pendingCount: 0,
      approvedToday: 0,
      rejectedToday: 0,
      totalProcessed: 0
    },
    // 趋势数据
    trend: {
      approved: 0,
      rejected: 0
    },
    // 分类统计
    categoryStats: [],
    // 最近动态
    recentActivities: []
  },

  onLoad() {
    // 隐藏首页按钮（小房子）
    wx.hideHomeButton();
    // 权限检查
    if (!validatePermission('/pages/manager/dashboard/index')) {
      return;
    }
    
    // 权限验证通过，加载数据
    this.loadDashboardData();
  },

  onShow() {
    this.loadDashboardData();
  },

  // 加载看板数据
  async loadDashboardData() {
    try {
      const res = await managerApi.getDashboard();
      
      // 处理分类统计数据，计算百分比
      const categoryStatsRaw = res.category_stats || [];
      const totalCount = categoryStatsRaw.reduce((sum, item) => sum + (item.count || 0), 0);
      
      const categoryStats = categoryStatsRaw.map(item => {
        const category = item.type_display || item.category || 'other';
        const count = item.count || 0;
        const percentage = totalCount > 0 ? Math.round((count / totalCount) * 100) : 0;
        return {
          category: category,
          count: count,
          percentage: percentage,
          icon: this.getCategoryIcon(category),
          label: this.getCategoryLabel(category),
          class: this.getCategoryClass(category)
        };
      });
      
      // 处理最近动态数据
      const recentActivities = (res.recent_activities || []).map(item => {
        return {
          id: item.id,
          type: item.status,
          icon: item.status === 'completed' ? '✅' : '❌',
          text: `${item.submitter_name}的工单${item.status_display}`,
          time: this.formatTime(item.updated_at)
        };
      });
      
      this.setData({
        stats: res.stats || this.data.stats,
        trend: res.trend || this.data.trend,
        categoryStats: categoryStats,
        recentActivities: recentActivities
      });
    } catch (error) {
      console.error('加载看板数据失败:', error);
    }
  },
  
  // 格式化时间
  formatTime(timeString) {
    if (!timeString) return '';
    const date = new Date(timeString);
    return `${date.getMonth() + 1}月${date.getDate()}日 ${date.getHours()}:${date.getMinutes()}`;
  },

  // 跳转到审批页面
  goToApproval() {
    wx.redirectTo({
      url: '/pages/manager/approval/index'
    });
  },

  // 跳转到管理页面
  goToAdmin() {
    wx.redirectTo({
      url: '/pages/manager/manage/index'
    });
  },

  // 获取分类图标
  getCategoryIcon(category) {
    const icons = {
      '其他': '📦',
      '公共卫生': '🧹',
      '水电维修': '⚡',
      '设施维护': '🔧',
      '建议反馈': '💡',
      'suggestion': '💡',
      'other': '📦',
      'public-health': '🧹',
      'electric': '⚡',
      'maintenance': '🔧'
    };
    return icons[category] || '📋';
  },

  // 获取分类标签
  getCategoryLabel(category) {
    const labels = {
      'other': '其他',
      'public-health': '公共卫生',
      'electric': '水电维修',
      'maintenance': '设施维护',
      'suggestion': '建议反馈'
    };
    return labels[category] || category;
  },

  // 获取分类样式类
  getCategoryClass(category) {
    const classNames = {
      'other': 'other',
      'public-health': 'public-health',
      'electric': 'electric',
      'maintenance': 'maintenance',
      'suggestion': 'suggestion'
    };
    return classNames[category] || 'other';
  }

});

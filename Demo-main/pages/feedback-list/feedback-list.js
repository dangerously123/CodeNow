// 引入 API
const { feedbackApi } = require('../../utils/api');

// 维修类型映射
const typeMap = {
  'feature': { text: '功能建议', icon: '💡' },
  'content': { text: '内容错误', icon: '📝' },
  'experience': { text: '使用体验', icon: '😊' },
  'water': { text: '水管维修', icon: '💧' },
  'electricity': { text: '电路维修', icon: '⚡' },
  'internet': { text: '网络维修', icon: '📶' },
  'gas': { text: '燃气维修', icon: '🔥' },
  'appliance': { text: '家电维修', icon: '🔧' },
  'repair': { text: '综合维修', icon: '🛠️' },
  'other': { text: '其他问题', icon: '📋' }
};

// 状态映射
const statusMap = {
  'pending': { text: '待处理', color: '#999' },
  'submitted': { text: '待派单', color: '#999' },
  'processing': { text: '处理中', color: '#ff9500' },
  'resolved': { text: '已解决', color: '#52c41a' },
  'closed': { text: '已关闭', color: '#007aff' },
  'completed': { text: '已完成', color: '#52c41a' },
  'assigned': { text: '已派单', color: '#52c41a' },
  'waiting': { text: '待接单', color: '#ff9500' },
  'reviewing': { text: '待验收', color: '#007aff' }
};

// 优先级映射
const priorityMap = {
  'low': { text: '低', color: '#10b981', bg: '#d1fae5' },
  'medium': { text: '中', color: '#f59e0b', bg: '#fef3c7' },
  'high': { text: '高', color: '#ef4444', bg: '#fee2e2' }
};

// 格式化时间函数（后端已返回北京时间）
function formatTime(timeString) {
  if (!timeString) return '';
  
  try {
    // 检查是否已经是格式化好的时间字符串（包含空格分隔日期和时间）
    if (timeString.includes(' ') && timeString.includes('-')) {
      // 直接返回，后端已处理为北京时间
      return timeString;
    }
    
    // 处理ISO格式时间字符串
    const date = new Date(timeString);
    if (isNaN(date.getTime())) {
      return timeString.replace('T', ' ').replace(/\.\d+Z?$/, '');
    }
    
    // 兼容旧格式，直接格式化显示
    const year = date.getFullYear();
    const month = String(date.getMonth() + 1).padStart(2, '0');
    const day = String(date.getDate()).padStart(2, '0');
    const hours = String(date.getHours()).padStart(2, '0');
    const minutes = String(date.getMinutes()).padStart(2, '0');
    const seconds = String(date.getSeconds()).padStart(2, '0');
    
    return `${year}-${month}-${day} ${hours}:${minutes}:${seconds}`;
  } catch {
    return timeString.replace('T', ' ').replace(/\.\d+Z?$/, '');
  }
}

Page({
  data: {
    feedbacks: [],
    loading: false,
    hasMore: true,
    skip: 0,
    limit: 20,
    statusFilter: 'all'
  },

  async onLoad() {
    console.log('反馈列表页面加载');
    this.checkLoginStatus();
    await this.loadFeedbacks();
  },

  async onShow() {
    console.log('反馈列表页面显示');
    // 每次显示页面时刷新数据
    this.setData({ skip: 0 });
    await this.loadFeedbacks();
  },

  // 检查登录状态
  checkLoginStatus() {
    const isLoggedIn = wx.getStorageSync('isLoggedIn');
    const token = wx.getStorageSync('access_token');
    if (!isLoggedIn || !token) {
      wx.redirectTo({
        url: '/pages/login/login'
      });
    }
  },

  // 加载反馈列表
  async loadFeedbacks(isLoadMore = false) {
    if (this.data.loading) return;
    
    this.setData({ loading: true });
    
    try {
      const params = {
        skip: isLoadMore ? this.data.skip : 0,
        limit: this.data.limit
      };
      
      const response = await feedbackApi.getProblemFeedbacks(params);
      console.log('反馈列表响应:', response);
      
      const feedbacks = response.items || [];
      
      // 格式化工单数据
      const formattedFeedbacks = feedbacks.map(item => {
        const typeInfo = typeMap[item.type] || { text: item.type, icon: '📋' };
        const statusInfo = statusMap[item.status] || { text: item.status, color: '#999' };
        const priorityInfo = priorityMap[item.priority] || { text: item.priority, color: '#999' };
        
        return {
          id: item.id,
          feedbackNo: item.feedback_no,
          type: item.type,
          typeText: typeInfo.text,
          typeIcon: typeInfo.icon,
          title: item.title,
          description: item.description,
          contactInfo: item.contact_info,
          status: item.status,
          statusText: statusInfo.text,
          statusColor: statusInfo.color,
          priority: item.priority,
          priorityText: priorityInfo.text,
          priorityColor: priorityInfo.color,
          priorityBgColor: priorityInfo.bg,
          createdAt: formatTime(item.created_at),
          updatedAt: formatTime(item.updated_at),
          mediaFiles: item.media_files || []
        };
      });
      
      const newFeedbacks = isLoadMore 
        ? [...this.data.feedbacks, ...formattedFeedbacks]
        : formattedFeedbacks;
      
      this.setData({
        feedbacks: newFeedbacks,
        loading: false,
        hasMore: formattedFeedbacks.length === this.data.limit,
        skip: isLoadMore ? this.data.skip + this.data.limit : this.data.limit
      });
    } catch (error) {
      console.error('加载反馈列表失败:', error);
      this.setData({ loading: false });
      wx.showToast({ title: '加载失败，请重试', icon: 'none' });
    }
  },

  // 切换状态筛选
  changeStatusFilter(e) {
    const statusFilter = e.currentTarget.dataset.status;
    this.setData({ 
      statusFilter,
      skip: 0
    });
    this.loadFeedbacks();
  },

  // 查看反馈详情
  viewFeedbackDetail(e) {
    const feedbackId = e.currentTarget.dataset.id;
    wx.navigateTo({
      url: `/pages/feedback-detail/feedback-detail?id=${feedbackId}`
    });
  },

  // 下拉刷新
  async onPullDownRefresh() {
    this.setData({ skip: 0 });
    await this.loadFeedbacks();
    wx.stopPullDownRefresh();
  },

  // 上拉加载更多
  async onReachBottom() {
    if (this.data.hasMore && !this.data.loading) {
      await this.loadFeedbacks(true);
    }
  },

  // 返回上一页
  goBack() {
    wx.navigateBack();
  }
});
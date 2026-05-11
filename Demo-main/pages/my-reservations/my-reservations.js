// 引入 API
const { reservationApi } = require('../../utils/api');

// 格式化时间函数（转换为北京时间）
function formatTime(timeString) {
  if (!timeString) return '';
  
  try {
    let date = new Date(timeString);
    if (isNaN(date.getTime())) {
      return timeString.replace('T', ' ').replace(/\.\d+Z?$/, '');
    }
    
    // 如果时间字符串不带时区标记（没有Z或+08:00等），假设是UTC时间
    // 手动添加8小时转换为北京时间
    let hours = date.getUTCHours() + 8;
    let day = date.getUTCDate();
    let month = date.getUTCMonth() + 1;
    let year = date.getUTCFullYear();
    
    // 处理跨天情况
    if (hours >= 24) {
      hours -= 24;
      day += 1;
      // 处理跨月情况（简化处理）
      const daysInMonth = [31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31];
      if (day > daysInMonth[month - 1]) {
        day = 1;
        month += 1;
        if (month > 12) {
          month = 1;
          year += 1;
        }
      }
    }
    
    const minutes = date.getUTCMinutes();
    const seconds = date.getUTCSeconds();
    
    return `${year}-${String(month).padStart(2, '0')}-${String(day).padStart(2, '0')} ${String(hours).padStart(2, '0')}:${String(minutes).padStart(2, '0')}:${String(seconds).padStart(2, '0')}`;
  } catch {
    return timeString.replace('T', ' ').replace(/\.\d+Z?$/, '');
  }
}

Page({
  data: {
    // 预约列表
    reservations: [],
    // 加载状态
    loading: false
  },

  onLoad() {
    console.log('我的预约页面加载');
    this.loadReservations();
  },

  onShow() {
    console.log('我的预约页面显示');
    // 每次显示页面时刷新数据
    this.loadReservations();
  },

  // 返回上一页
  goBack() {
    wx.navigateBack();
  },

  // 加载预约列表
  async loadReservations() {
    this.setData({ loading: true });

    try {
      // 调用后端API获取用户的预约列表
      const reservations = await reservationApi.getUserReservations();
      console.log('预约列表数据:', reservations);

      // 处理状态文本和时间格式
      const processedReservations = reservations.map(item => ({
        ...item,
        status_text: this.getStatusText(item.status),
        created_at: formatTime(item.created_at)
      }));

      this.setData({
        reservations: processedReservations,
        loading: false
      });
    } catch (error) {
      console.error('加载预约列表失败:', error);
      this.setData({ loading: false });

      // 加载失败时显示空状态
      this.setData({ reservations: [] });
      
      wx.showToast({
        title: '加载失败，请重试',
        icon: 'none'
      });
    }
  },

  // 获取状态文本
  getStatusText(status) {
    const statusMap = {
      'pending': '待确认',
      'confirmed': '已确认',
      'cancelled': '已取消',
      'completed': '已完成'
    };
    return statusMap[status] || status;
  },

  // 取消预约
  async cancelReservation(e) {
    const reservationId = e.currentTarget.dataset.id;
    
    wx.showModal({
      title: '取消预约',
      content: '确定要取消这个预约吗？',
      success: async (res) => {
        if (res.confirm) {
          try {
            await reservationApi.cancelReservation(reservationId);
            wx.showToast({
              title: '预约已取消',
              icon: 'success'
            });
            // 重新加载预约列表
            this.loadReservations();
          } catch (error) {
            console.error('取消预约失败:', error);
            wx.showToast({
              title: '取消失败，请重试',
              icon: 'none'
            });
          }
        }
      }
    });
  },

  // 下拉刷新
  async onPullDownRefresh() {
    await this.loadReservations();
    wx.stopPullDownRefresh();
  }
});
// 服务列表页面
const app = getApp();

Page({
  data: {
    services: [
      { id: 'reservation', name: '预约服务', desc: '预约各类便民服务', icon: '📅', bgColor: 'linear-gradient(135deg, #667eea 0%, #764ba2 100%)' },
      { id: 'maintenance', name: '物业维修', desc: '水电气设备维修', icon: '🔧', bgColor: 'linear-gradient(135deg, #4facfe 0%, #00f2fe 100%)' }
    ]
  },

  onLoad() {
    console.log('服务列表页面加载');
  },

  goBack() {
    wx.navigateBack({
      fail: () => {
        wx.switchTab({
          url: '/pages/index/index'
        });
      }
    });
  },

  navigateToService(e) {
    const serviceId = e.currentTarget.dataset.id;
    console.log('选择服务:', serviceId);
    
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
    console.log('导航到:', url);

    if (url) {
      wx.navigateTo({ 
        url,
        success: () => {
          console.log('导航成功');
        },
        fail: (err) => {
          console.error('导航失败:', err);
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
  }
});

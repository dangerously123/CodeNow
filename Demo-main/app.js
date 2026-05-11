const { validateLocationPermission } = require('./utils/permission');

App({
  onLaunch() {
    console.log('App launched');
    this.validatePermissionOnLaunch();
  },

  onShow() {
    console.log('App showed');
  },

  onHide() {
    console.log('App hidden');
  },

  async validatePermissionOnLaunch() {
    try {
      const location = await this.getLocation();
      if (location) {
        await validateLocationPermission(location.latitude, location.longitude, ['feedback', 'maintenance', 'announcement']);
      }
    } catch (error) {
      console.error('启动时权限验证失败:', error);
    }
  },

  getLocation() {
    return new Promise((resolve, reject) => {
      wx.getLocation({
        type: 'gcj02',
        success: (res) => {
          console.log('获取位置成功:', res);
          resolve({
            latitude: res.latitude,
            longitude: res.longitude
          });
        },
        fail: (err) => {
          console.warn('获取位置失败:', err);
          resolve(null);
        }
      });
    });
  },

  checkAppAccess() {
    const permission = wx.getStorageSync('permission');
    return permission?.can_use_app !== false;
  },

  globalData: {
    userInfo: null
  }
});
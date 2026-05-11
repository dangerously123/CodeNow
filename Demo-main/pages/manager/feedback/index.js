// 引入权限验证
const { validatePermission } = require('../../../utils/permission');

Page({
  onLoad() {
    // 权限检查
    validatePermission('/pages/manager/feedback/index');
  },

  // 返回管理端首页
  goBack() {
    wx.redirectTo({
      url: '/pages/manager/dashboard/index'
    });
  }
});
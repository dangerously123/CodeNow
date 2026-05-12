// 引入权限验证
const { validatePermission } = require('../../../utils/permission');

Page({
  onLoad() {
    // 隐藏首页按钮（小房子）
    wx.hideHomeButton();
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
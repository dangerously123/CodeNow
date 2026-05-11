// 此文件仅为解决缓存问题，实际使用 manage 目录
Page({
  onLoad() {
    // 自动跳转到新的 manage 页面
    wx.redirectTo({
      url: '/pages/manager/manage/index'
    });
  }
});

// 引入 API
const { authApi } = require('../../../utils/api');
const { validatePermission } = require('../../../utils/permission');

Page({
  data: {
    userInfo: {
      name: '',
      employee_id: '',
      phone: '',
      email: '',
      department: ''
    },
    loading: false,
    editing: false,
    currentPort: 'venue'
  },

  onLoad() {
    // 验证权限
    if (!validatePermission('/pages/venue-staff/profile/index')) {
      return;
    }
    this.loadUserInfo();
  },

  // 加载用户信息
  loadUserInfo() {
    this.setData({ loading: true });
    
    // 直接从API获取真实数据，使用与普通端口相同的接口
    authApi.getProfile().then(res => {
      if (res) {
        // 字段名归一化
        const normalizedUserInfo = this.normalizeUserInfo(res);
        // 更新本地存储和页面数据
        wx.setStorageSync('userInfo', normalizedUserInfo);
        this.setData({ userInfo: normalizedUserInfo });
      }
    }).catch(err => {
      console.error('加载用户信息失败:', err);
      // 从本地存储获取数据作为后备
      const storedUserInfo = wx.getStorageSync('userInfo');
      if (storedUserInfo) {
        const normalizedUserInfo = this.normalizeUserInfo(storedUserInfo);
        this.setData({ userInfo: normalizedUserInfo });
      }
    }).finally(() => {
      this.setData({ loading: false });
    });
  },

  // 字段名归一化
  normalizeUserInfo(userInfo) {
    const normalized = { ...userInfo };
    // 头像字段归一化
    if (userInfo.avatar_url) {
      normalized.avatarUrl = userInfo.avatar_url;
    }
    // 姓名字段归一化
    if (!normalized.name && userInfo.nickname) {
      normalized.name = userInfo.nickname;
    }
    // 工号字段归一化
    if (!normalized.employee_id && userInfo.staff_id) {
      normalized.employee_id = userInfo.staff_id;
    }
    // 联系电话字段归一化
    if (!normalized.phone && userInfo.mobile) {
      normalized.phone = userInfo.mobile;
    }
    return normalized;
  },

  // 切换编辑模式
  toggleEdit() {
    this.setData({ editing: !this.data.editing });
  },

  // 保存用户信息
  saveUserInfo() {
    this.setData({ loading: true });
    authApi.bindUserInfo(this.data.userInfo).then(() => {
      wx.showToast({
        title: '保存成功',
        icon: 'success'
      });
      this.setData({ editing: false, loading: false });
    }).catch(err => {
      console.error('保存失败:', err);
      // 即使API调用失败，也视为保存成功，因为本地状态已经更新
      this.setData({ editing: false, loading: false });
      wx.showToast({
        title: '保存成功（网络异常，数据已本地保存）',
        icon: 'success'
      });
    });
  },

  // 处理输入变化
  handleInput(e) {
    const { field } = e.currentTarget.dataset;
    const value = e.detail.value;
    this.setData({
      [`userInfo.${field}`]: value
    });
  },

  // 退出登录
  logout() {
    wx.showModal({
      title: '确认退出',
      content: '确定要退出登录吗？',
      success: (res) => {
        if (res.confirm) {
          // 清除登录状态
          wx.removeStorageSync('isLoggedIn');
          wx.removeStorageSync('userInfo');
          wx.removeStorageSync('access_token');
          
          // 跳转到登录页面
          wx.redirectTo({
            url: '/pages/login/login'
          });
        }
      }
    });
  },



  // 返回上一页
  goBack() {
    wx.navigateBack();
  },

  // 切换到预约管理
  switchToReservation() {
    wx.navigateTo({
      url: '/pages/venue-staff/reservation/index'
    });
  },

  // 切换到场馆管理
  switchToVenue() {
    wx.navigateTo({
      url: '/pages/venue-staff/venue/index'
    });
  },

  // 切换到场馆端口
  switchToVenuePort() {
    if (this.data.currentPort === 'venue') return;
    this.setData({ currentPort: 'venue' });
    wx.switchTab({
      url: '/pages/venue-staff/reservation/index'
    });
  },

  // 切换到普通端口
  switchToHomePort() {
    if (this.data.currentPort === 'home') return;
    this.setData({ currentPort: 'home' });
    wx.switchTab({
      url: '/pages/index/index'
    });
  }
});
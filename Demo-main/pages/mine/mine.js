// 引入 API
const { authApi } = require('../../utils/api');

Page({
  data: {
    userInfo: {},
    loginType: '',
    loading: false,
    // 用户统计信息
    stats: {
      totalFeedbacks: 0,
      pendingFeedbacks: 0,
      completedFeedbacks: 0
    }
  },

  async onLoad() {
    console.log('我的页面加载');
    this.checkLoginStatus();
    await this.loadUserInfo();
    
    // 监听来自编辑页面的刷新事件
    try {
      const eventChannel = this.getOpenerEventChannel();
      if (eventChannel && typeof eventChannel.on === 'function') {
        eventChannel.on('refreshUserInfo', async () => {
          console.log('收到刷新用户信息的事件');
          await this.loadUserInfo();
        });
      }
    } catch (error) {
      console.error('监听事件通道失败:', error);
    }
  },

  async onShow() {
    console.log('=== 我的页面显示 ===');
    console.log('当前时间:', new Date().toISOString());
    // 每次显示页面时刷新用户信息，确保数据实时更新
    console.log('开始刷新用户信息...');
    await this.loadUserInfo();
    console.log('用户信息刷新完成');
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

  // 角色映射
  getRoleText(role) {
    const roleMap = {
      'resident': '普通用户',
      'staff': '工作人员',
      'staff_maintenance': '维修人员',
      'staff_restaurant': '餐厅工作人员',
      'staff_venue': '场馆工作人员',
      'manager': '管理员',
      'admin': '系统管理员',
      'worker': '维修人员'
    };
    return roleMap[role] || (role || '未设置');
  },

  // 加载用户信息
  async loadUserInfo() {
    console.log('=== 开始加载用户信息 ===');
    this.setData({ loading: true });

    try {
      // 从后端获取最新用户信息
      console.log('调用authApi.getProfile()...');
      let userInfo = await authApi.getProfile();
      console.log('从后端获取的用户信息:', userInfo);

      // 检查用户信息是否为空
      if (!userInfo || Object.keys(userInfo).length === 0) {
        console.error('后端返回的用户信息为空');
        throw new Error('用户信息为空');
      }

      // 将admin角色统一修改为manager
      if (userInfo.role === 'admin') {
        userInfo.role = 'manager';
      }

      // 确保字段名称一致
      // 后端返回的是avatar_url，前端使用的是avatarUrl
      if (userInfo.avatar_url) {
        userInfo.avatarUrl = userInfo.avatar_url;
      }

      // 判断登录方式
      let loginType = '未知';
      if (userInfo.openid) {
        loginType = '微信登录';
      } else if (userInfo.phone) {
        loginType = '手机号登录';
      }
      console.log('登录方式:', loginType);

      // 更新本地存储
      console.log('更新本地存储...');
      wx.setStorageSync('userInfo', userInfo);
      console.log('本地存储已更新');

      // 检查本地存储是否成功
      const storedUserInfo = wx.getStorageSync('userInfo');
      console.log('本地存储的用户信息:', storedUserInfo);

      this.setData({
        userInfo,
        loginType,
        roleText: this.getRoleText(userInfo.role),
        loading: false
      });
      console.log('页面数据已更新');
      console.log('更新后的数据:', {
        nickname: userInfo.nickname,
        phone: userInfo.phone,
        avatarUrl: userInfo.avatarUrl,
        role: userInfo.role
      });

      // 加载用户统计数据
      await this.loadUserStats();

    } catch (error) {
      console.error('加载用户信息失败:', error);
      this.setData({ loading: false });

      // 如果加载失败，使用本地存储的数据
      const localUserInfo = wx.getStorageSync('userInfo') || {};
      console.log('本地存储的用户信息（失败时）:', localUserInfo);
      let loginType = '未知';
      if (localUserInfo.nickname) {
        loginType = '微信登录';
      } else if (localUserInfo.phone) {
        loginType = '手机号登录';
      }

      this.setData({
        userInfo: localUserInfo,
        loginType,
        roleText: this.getRoleText(localUserInfo.role)
      });
      console.log('使用本地存储的用户信息');
    }
  },

  // 加载用户统计数据
  async loadUserStats() {
    try {
      // 这里可以从后端获取用户统计数据
      // 暂时使用本地存储的数据
      const records = wx.getStorageSync('reportRecords') || [];
      const pendingCount = records.filter(r => r.status === 'pending' || r.status === 'submitted').length;
      const completedCount = records.filter(r => r.status === 'completed').length;

      this.setData({
        stats: {
          totalFeedbacks: records.length,
          pendingFeedbacks: pendingCount,
          completedFeedbacks: completedCount
        }
      });
    } catch (error) {
      console.error('加载统计数据失败:', error);
    }
  },

  // 编辑个人信息
  editProfile() {
    wx.navigateTo({
      url: '/pages/mine/edit-profile',
      success: (res) => {
        // 创建事件通道
        const eventChannel = res.eventChannel;
        if (eventChannel) {
          console.log('事件通道创建成功');
        }
      }
    });
  },

  // 查看我的上报
  viewMyFeedbacks() {
    wx.navigateTo({
      url: '/pages/query/query'
    });
  },

  // 查看待处理
  viewPendingFeedbacks() {
    wx.navigateTo({
      url: '/pages/query/query?status=pending'
    });
  },

  // 查看已完成
  viewCompletedFeedbacks() {
    wx.navigateTo({
      url: '/pages/query/query?status=completed'
    });
  },

  // 退出登录
  logout() {
    wx.showModal({
      title: '退出登录',
      content: '确定要退出登录吗？',
      success: (res) => {
        if (res.confirm) {
          // 清除登录状态
          wx.removeStorageSync('access_token');
          wx.removeStorageSync('userInfo');
          wx.removeStorageSync('isLoggedIn');

          // 显示提示
          wx.showToast({
            title: '已退出登录',
            icon: 'success'
          });

          // 跳转到登录页面
          setTimeout(() => {
            wx.redirectTo({
              url: '/pages/login/login'
            });
          }, 1000);
        }
      }
    });
  },

  // 返回首页
  goBack() {
    wx.redirectTo({
      url: '/pages/index/index'
    });
  },

  goHome() {
    wx.redirectTo({
      url: '/pages/index/index'
    });
  },

  // 下拉刷新
  async onPullDownRefresh() {
    await this.loadUserInfo();
    wx.stopPullDownRefresh();
  }
});

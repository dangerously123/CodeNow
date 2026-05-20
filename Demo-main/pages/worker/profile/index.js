// 工作人员个人中心页面
const { staffApi, restaurantApi, userApi, authApi } = require('../../../utils/api');
const { validatePermission } = require('../../../utils/permission');

Page({
  data: {
    userInfo: {
      name: '工作人员',
      role: '维修人员',
      avatar: '',
      phone: ''
    },
    // 今日工作统计
    todayStats: {
      completed: 0,
      processing: 0
    },
    // 用户角色
    userRole: '',
    // 当前端口
    currentPort: 'worker',
    // 登录方式
    loginType: '',
    // 加载状态
    loading: false
  },

  onLoad() {
    console.log('个人中心页面加载');
    // 权限检查
    if (!validatePermission('/pages/worker/profile/index')) {
      return;
    }
    
    // 获取用户角色
    const userInfo = wx.getStorageSync('userInfo');
    if (userInfo && userInfo.role) {
      this.setData({ userRole: userInfo.role });
    }
    this.loadUserInfo();
    this.loadTodayStats();
  },

  onShow() {
    this.loadTodayStats();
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
      // 后端返回的是avatar_url，前端使用的是avatar
      if (userInfo.avatar_url) {
        userInfo.avatar = userInfo.avatar_url;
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

      this.setData({
        userInfo: {
          name: userInfo.nickname || userInfo.name || '工作人员',
          role: this.getRoleText(userInfo.role),
          avatar: userInfo.avatar || '',
          phone: userInfo.phone || ''
        },
        loginType,
        loading: false
      });
      console.log('页面数据已更新');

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
        userInfo: {
          name: localUserInfo.nickname || localUserInfo.name || '工作人员',
          role: this.getRoleText(localUserInfo.role),
          avatar: localUserInfo.avatar_url || '',
          phone: localUserInfo.phone || ''
        },
        loginType
      });
      console.log('使用本地存储的用户信息');
    }
  },

  getRoleText(role) {
    const roleMap = {
      'staff_maintenance': '维修人员',
      'staff_restaurant': '餐厅工作人员',
      'staff_venue': '场馆工作人员',
      'worker': '维修人员',
      'manager': '管理员',
      'admin': '系统管理员',
      'resident': '普通用户'
    };
    return roleMap[role] || '工作人员';
  },

  async loadTodayStats() {
    try {
      const userInfo = wx.getStorageSync('userInfo');
      if (userInfo && userInfo.role === 'staff_restaurant') {
        // 加载餐厅相关的统计数据
        const statsData = await restaurantApi.getTodayOverview();
        this.setData({
          todayStats: {
            completed: statsData.today_orders - statsData.pending_orders || 0,
            processing: statsData.pending_orders || 0
          }
        });
      } else {
        // 加载维修工单的统计数据
        const statsData = await staffApi.getStats('day');
        // 确保 completed 是数字
        let completed = statsData.summary?.completed_orders || 0;
        // 如果是布尔值，转换为数字
        if (typeof completed === 'boolean') {
          completed = completed ? 1 : 0;
        }
        this.setData({
          todayStats: {
            completed: completed,
            processing: (statsData.by_status?.assigned || 0) + (statsData.by_status?.processing || 0)
          }
        });
      }
    } catch (error) {
      console.error('加载今日统计失败:', error);
    }
  },

  // 编辑个人信息
  editProfile() {
    wx.navigateTo({
      url: '/pages/mine/edit-profile',
      success: (res) => {
        const eventChannel = res.eventChannel;
        if (eventChannel) {
          console.log('事件通道创建成功');
        }
      }
    });
  },

  // 返回任务页面
  goToTasks() {
    const userInfo = wx.getStorageSync('userInfo');
    if (userInfo && userInfo.role === 'staff_restaurant') {
      wx.showToast({ title: '无权限访问', icon: 'none' });
      return;
    }
    wx.navigateBack({ delta: 1 });
  },

  // 跳转到餐厅管理页面 - 仅对餐厅工作人员显示
  goToRestaurant() {
    const userInfo = wx.getStorageSync('userInfo');
    if (userInfo && userInfo.role === 'staff_restaurant') {
      wx.navigateTo({ url: '/pages/worker/restaurant/index' });
    } else {
      wx.showToast({ title: '无权限访问', icon: 'none' });
    }
  },

  // 切换到工作人员端口
  switchToWorkerPort() {
    if (this.data.currentPort === 'worker') return;
    this.setData({ currentPort: 'worker' });
    wx.switchTab({
      url: '/pages/worker/task/index'
    });
  },

  // 切换到普通端口
  switchToHomePort() {
    if (this.data.currentPort === 'home') return;
    this.setData({ currentPort: 'home' });
    wx.switchTab({
      url: '/pages/index/index'
    });
  },

  // 退出登录
  logout() {
    wx.showModal({
      title: '退出登录',
      content: '确定要退出登录吗？',
      success: (res) => {
        if (res.confirm) {
          // 清除登录信息
          wx.removeStorageSync('access_token');
          wx.removeStorageSync('userInfo');
          wx.removeStorageSync('isLoggedIn');

          // 显示提示
          wx.showToast({
            title: '已退出登录',
            icon: 'success'
          });

          // 跳转到登录页
          setTimeout(() => {
            wx.redirectTo({
              url: '/pages/login/login'
            });
          }, 1000);
        }
      }
    });
  }
});
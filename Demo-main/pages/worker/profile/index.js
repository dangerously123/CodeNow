// 工作人员个人中心页面
const { staffApi, restaurantApi, userApi } = require('../../../utils/api');
const { validatePermission } = require('../../../utils/permission');

Page({
  data: {
    userInfo: {
      name: '工作人员',
      role: '维修人员',
      avatar: ''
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
    // 编辑状态
    editing: false,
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

  loadUserInfo() {
    // 从本地存储获取用户信息
    const userInfo = wx.getStorageSync('userInfo');
    if (userInfo) {
      this.setData({
        userInfo: {
          name: userInfo.nickname || userInfo.name || '工作人员',
          role: this.getRoleText(userInfo.role),
          avatar: userInfo.avatar_url || ''
        }
      });
    }
  },

  getRoleText(role) {
    const roleMap = {
      'staff_maintenance': '维修人员',
      'staff_restaurant': '餐厅工作人员',
      'staff_venue': '场馆工作人员',
      'worker': '维修人员',
      'manager': '管理员',
      'admin': '系统管理员'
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

  // 返回任务页面
  goToTasks() {
    const userInfo = wx.getStorageSync('userInfo');
    if (userInfo && userInfo.role === 'staff_restaurant') {
      wx.showToast({ title: '无权限访问', icon: 'none' });
      return;
    }
    wx.navigateBack({ delta: 1 });
  },

  // 跳转统计页面
  goToStats() {
    const userInfo = wx.getStorageSync('userInfo');
    if (userInfo && userInfo.role === 'staff_restaurant') {
      wx.showToast({ title: '无权限访问', icon: 'none' });
      return;
    }
    wx.navigateBack({ delta: 1 });
  },

  // 跳转到服务页面
  goToService() {
    wx.navigateTo({ url: '/pages/service/service' });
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

  // 切换编辑模式
  toggleEdit() {
    this.setData({ editing: !this.data.editing });
  },

  // 处理昵称输入
  handleNicknameInput(e) {
    this.setData({
      'userInfo.name': e.detail.value
    });
  },

  // 保存用户信息
  async saveUserInfo() {
    const { userInfo } = this.data;
    
    if (!userInfo.name || userInfo.name.trim() === '') {
      wx.showToast({
        title: '请输入昵称',
        icon: 'none'
      });
      return;
    }

    this.setData({ loading: true });

    try {
      // 调用API更新用户信息
      await userApi.updateUserInfo({
        nickname: userInfo.name
      });

      // 更新本地存储
      const storedUserInfo = wx.getStorageSync('userInfo');
      storedUserInfo.nickname = userInfo.name;
      wx.setStorageSync('userInfo', storedUserInfo);

      wx.showToast({
        title: '保存成功',
        icon: 'success'
      });

      this.setData({ editing: false });
    } catch (error) {
      console.error('保存失败:', error);
      wx.showToast({
        title: '保存失败，请重试',
        icon: 'none'
      });
    } finally {
      this.setData({ loading: false });
    }
  },

  // 退出登录
  logout() {
    wx.showModal({
      title: '确认退出',
      content: '是否确认退出登录？',
      success: (res) => {
        if (res.confirm) {
          // 清除登录信息
          wx.removeStorageSync('access_token');
          wx.removeStorageSync('userInfo');
          wx.removeStorageSync('isLoggedIn');

          // 跳转到登录页
          wx.redirectTo({
            url: '/pages/login/login'
          });
        }
      }
    });
  }
});

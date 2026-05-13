// 引入 API
const { managerApi, authApi, userApi } = require('../../../utils/api');

Page({
  data: {
    // 用户信息
    userInfo: {
      name: '管理员',
      role: 'manager',
      avatarUrl: ''
    },
    // 工作人员列表
    staffList: [],
    // 功能菜单
    functionMenus: [
      { id: 1, name: '人员管理', icon: '👥' },
      { id: 5, name: '最新公告', icon: '📢' },
      { id: 7, name: '分类管理', icon: '🏷️' },
      { id: 10, name: '场馆管理', icon: '🏟️' },
      { id: 11, name: '入口管理', icon: '🚪' },
      { id: 8, name: '更多功能', icon: '➕' }
    ],
    // 设置列表
    settingsList: [
      { id: 1, name: '消息通知', icon: '🔔', value: '已开启' }
    ],
    // 编辑状态
    editing: false,
    // 加载状态
    loading: false
  },

  onLoad() {
    // 隐藏首页按钮（小房子）
    wx.hideHomeButton();
    // 加载用户信息
    this.loadUserInfo();
    // 权限检查
    this.checkPermission();
    
    // 监听本地存储变化，实现实时更新
    this.setupStorageListener();
  },
  
  onShow() {
    // 每次显示页面时刷新用户信息
    this.loadUserInfo();
  },
  
  // 设置本地存储监听器
  setupStorageListener() {
    try {
      wx.onStorageChange((res) => {
        console.log('Storage变化:', res.key, res.newValue);
        // 如果用户信息或更新标志位变化，刷新用户信息
        if (res.key === 'userInfo' || res.key === 'userInfoUpdated') {
          console.log('用户信息已更新，刷新管理页面');
          this.loadUserInfo();
        }
      });
    } catch (error) {
      console.error('设置storage监听器失败:', error);
    }
  },

  // 权限检查
  checkPermission() {
    const userInfo = wx.getStorageSync('userInfo') || {};
    let role = userInfo.role || '';
    
    // 将admin角色统一修改为manager
    if (role === 'admin') {
      role = 'manager';
    }
    
    // 只有管理员角色可以访问此页面
    const adminRoles = ['manager', 'director', 'section_chief'];
    if (!adminRoles.includes(role)) {
      wx.showToast({
        title: '权限不足，无法访问此页面',
        icon: 'none',
        duration: 2000
      });
      
      // 延迟跳转，确保用户看到提示
      setTimeout(() => {
        // 根据用户角色跳转到对应页面
        const roleRoutes = {
          'resident': '/pages/index/index',
          'staff': '/pages/worker/task/index'
        };
        
        const targetUrl = roleRoutes[role] || '/pages/index/index';
        wx.redirectTo({ url: targetUrl });
      }, 1000);
      return;
    }
    
    // 权限验证通过，加载数据
    this.loadManageData();
  },

  // 加载用户信息
  async loadUserInfo() {
    try {
      const res = await authApi.getProfile();
      this.setData({
        'userInfo.name': res.nickname || res.name || '管理员',
        'userInfo.role': res.role || 'manager',
        'userInfo.avatarUrl': res.avatar_url || res.avatarUrl || ''
      });
    } catch (error) {
      console.error('加载用户信息失败:', error);
      // 失败时使用本地存储的用户信息
      const userInfo = wx.getStorageSync('userInfo');
      if (userInfo) {
        this.setData({
          'userInfo.name': userInfo.nickname || userInfo.name || '管理员',
          'userInfo.role': userInfo.role || 'manager',
          'userInfo.avatarUrl': userInfo.avatar_url || userInfo.avatarUrl || ''
        });
      }
    }
  },

  // 加载管理页面数据
  async loadManageData() {
    try {
      const res = await managerApi.getManageData();
      this.setData({
        staffList: res.staff_list || []
      });
    } catch (error) {
      console.error('加载管理数据失败:', error);
    }
  },

  // 菜单点击
  onMenuTap(e) {
    const item = e.currentTarget.dataset.item;
    
    // 人员管理跳转到对应页面
    if (item.id === 1) {
      wx.redirectTo({
        url: '/pages/manager/account/index'
      });
    } else if (item.id === 5) {
      // 公告管理跳转到对应页面
      wx.redirectTo({
        url: '/pages/manager/manage/announcement/index'
      });
    } else if (item.id === 7) {
      // 分类管理跳转到对应页面
      wx.redirectTo({
        url: '/pages/manager/manage/category/index'
      });
    } else if (item.id === 10) {
      // 场馆管理跳转到对应页面
      wx.navigateTo({
        url: '/pages/manager/manage/venue/index'
      });
    } else if (item.id === 11) {
      // 入口管理跳转到对应页面
      wx.navigateTo({
        url: '/pages/manager/manage/entrance/index'
      });
    } else {
      wx.showToast({
        title: `${item.name}功能开发中`,
        icon: 'none'
      });
    }
  },

  // 设置项点击
  onSettingTap(e) {
    const item = e.currentTarget.dataset.item;
    wx.showToast({
      title: `${item.name}功能开发中`,
      icon: 'none'
    });
  },

  // 退出登录
  logout() {
    wx.showModal({
      title: '确认退出',
      content: '确定要退出登录吗？',
      success: (res) => {
        if (res.confirm) {
          wx.removeStorageSync('access_token');
          wx.removeStorageSync('userInfo');
          wx.removeStorageSync('isLoggedIn');
          wx.removeStorageSync('userRole');

          wx.showToast({
            title: '已退出登录',
            icon: 'success'
          });

          setTimeout(() => {
            wx.redirectTo({
              url: '/pages/login/login'
            });
          }, 1500);
        }
      }
    });
  },

  // 跳转到审批页面
  goToApproval() {
    wx.redirectTo({
      url: '/pages/manager/approval/index'
    });
  },

  // 跳转到看板页面
  goToDashboard() {
    wx.redirectTo({
      url: '/pages/manager/dashboard/index'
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

});

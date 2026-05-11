// 引入 API
const { authApi } = require('../../utils/api');

Page({
  data: {
    phone: '',
    code: '',
    account: '',
    password: '',
    countdown: 0,
    activeTab: 'login', // 'login' 或 'register'
    // 注册表单数据
    registerUsername: '',
    registerPassword: '',
    registerConfirmPassword: '',
    registerPhone: '',
    registerEmail: '',
    agreeTerms: false
  },
  
  onLoad() {
    console.log('登录页面加载');
    // 检查是否已登录
    this.checkLoginStatus();
  },
  
  // 检查登录状态
  checkLoginStatus() {
    const isLoggedIn = wx.getStorageSync('isLoggedIn');
    const token = wx.getStorageSync('access_token');
    if (isLoggedIn && token) {
      // 已登录，根据角色跳转到对应页面
      const userInfo = wx.getStorageSync('userInfo') || {};
      this.redirectByRole(userInfo);
    }
  },
  
  // 处理账号输入
  bindAccountInput(e) {
    this.setData({
      account: e.detail.value
    });
  },
  
  // 处理密码输入
  bindPasswordInput(e) {
    this.setData({
      password: e.detail.value
    });
  },
  
  // 处理手机号输入
  bindPhoneInput(e) {
    this.setData({
      phone: e.detail.value
    });
  },
  
  // 处理验证码输入
  bindCodeInput(e) {
    this.setData({
      code: e.detail.value
    });
  },
  
  // 切换标签页
  switchTab(e) {
    const tab = e.currentTarget.dataset.tab;
    this.setData({
      activeTab: tab
    });
  },
  
  // 处理注册用户名输入
  bindRegisterUsernameInput(e) {
    this.setData({
      registerUsername: e.detail.value
    });
  },
  
  // 处理注册密码输入
  bindRegisterPasswordInput(e) {
    this.setData({
      registerPassword: e.detail.value
    });
  },
  
  // 处理注册确认密码输入
  bindRegisterConfirmPasswordInput(e) {
    this.setData({
      registerConfirmPassword: e.detail.value
    });
  },
  
  // 处理注册手机号输入
  bindRegisterPhoneInput(e) {
    this.setData({
      registerPhone: e.detail.value
    });
  },
  
  // 处理注册邮箱输入
  bindRegisterEmailInput(e) {
    this.setData({
      registerEmail: e.detail.value
    });
  },
  
  // 切换协议同意状态
  toggleAgreeTerms() {
    this.setData({
      agreeTerms: !this.data.agreeTerms
    });
  },
  
  // 获取验证码
  getVerificationCode() {
    const phone = this.data.phone;
    if (!phone) {
      wx.showToast({
        title: '请输入手机号',
        icon: 'none'
      });
      return;
    }
    if (!/^1[3-9]\d{9}$/.test(phone)) {
      wx.showToast({
        title: '请输入正确的手机号',
        icon: 'none'
      });
      return;
    }
    // 模拟发送验证码
    wx.showLoading({
      title: '发送中...'
    });
    setTimeout(() => {
      wx.hideLoading();
      wx.showToast({
        title: '验证码已发送',
        icon: 'success'
      });
      // 开始倒计时
      this.startCountdown();
    }, 1000);
  },
  
  // 开始倒计时
  startCountdown() {
    let countdown = 60;
    this.setData({ countdown });
    const timer = setInterval(() => {
      countdown--;
      this.setData({ countdown });
      if (countdown <= 0) {
        clearInterval(timer);
      }
    }, 1000);
  },
  
  // 账号登录
  accountLogin() {
    const account = this.data.account;
    const password = this.data.password;
    if (!account) {
      wx.showToast({
        title: '请输入账号',
        icon: 'none'
      });
      return;
    }
    if (!password) {
      wx.showToast({
        title: '请输入密码',
        icon: 'none'
      });
      return;
    }
    
    // 实际调用API登录
    wx.showLoading({
      title: '登录中...'
    });
    
    authApi.accountLogin(account, password).then(res => {
      wx.hideLoading();
      if (res.access_token) {
        // 存储登录状态
        wx.setStorageSync('isLoggedIn', true);
        wx.setStorageSync('userInfo', res.user);
        wx.setStorageSync('access_token', res.access_token);
        
        // 显示登录成功提示
        wx.showToast({
          title: '登录成功',
          icon: 'success'
        });
        
        // 记录登录日志
        this.logLogin(res.user);
        
        // 根据用户角色跳转到对应页面
        this.redirectByRole(res.user);
      } else {
        wx.showToast({
          title: '登录失败',
          icon: 'none'
        });
      }
    }).catch(err => {
      wx.hideLoading();
      console.error('登录失败:', err);
      wx.showToast({
        title: err.message || '账号或密码错误',
        icon: 'none'
      });
    });
  },
  
  // 手机短信登录
  phoneLogin() {
    const phone = this.data.phone;
    const code = this.data.code;
    if (!phone) {
      wx.showToast({
        title: '请输入手机号',
        icon: 'none'
      });
      return;
    }
    if (!code) {
      wx.showToast({
        title: '请输入验证码',
        icon: 'none'
      });
      return;
    }
    
    // 实际调用API登录
    wx.showLoading({
      title: '登录中...'
    });
    
    // 调用短信登录API
    authApi.smsLogin(phone, code).then(res => {
      wx.hideLoading();
      if (res.access_token) {
        // 存储登录状态
        wx.setStorageSync('isLoggedIn', true);
        wx.setStorageSync('userInfo', res.user);
        wx.setStorageSync('access_token', res.access_token);
        
        // 显示登录成功提示
        wx.showToast({
          title: '登录成功',
          icon: 'success'
        });
        
        // 记录登录日志
        this.logLogin(res.user);
        
        // 根据用户角色跳转到对应页面
        this.redirectByRole(res.user);
      } else {
        wx.showToast({
          title: '登录失败',
          icon: 'none'
        });
      }
    }).catch(err => {
      wx.hideLoading();
      console.error('登录失败:', err);
      wx.showToast({
        title: err.message || '手机号或验证码错误',
        icon: 'none'
      });
    });
  },
  
  // 记录登录日志
  logLogin(userInfo) {
    const logData = {
      userId: userInfo.account || userInfo.phone,
      role: userInfo.role,
      name: userInfo.name,
      loginTime: new Date().toISOString(),
      device: '微信小程序'
    };
    
    console.log('用户登录:', logData);
    
    // 这里可以将日志发送到后端服务器
    // 暂时存储到本地存储
    const loginLogs = wx.getStorageSync('loginLogs') || [];
    loginLogs.push(logData);
    wx.setStorageSync('loginLogs', loginLogs);
  },

  // 根据用户角色跳转到对应页面
  redirectByRole(userInfo) {
    console.log('用户信息:', userInfo);
    let role = userInfo.role || 'resident';
    console.log('用户角色:', role);

    // 将admin角色统一修改为manager
    if (role === 'admin') {
      role = 'manager';
    }

    // 定义不同角色对应的默认端口页面
    const roleDefaultPorts = {
      'resident': '/pages/index/index',  // 居民服务端口
      'staff': '/pages/worker/task/index',  // 物业工作端口
      'staff_maintenance': '/pages/worker/task/index',  // 维修工作人员端口
      'staff_venue': '/pages/venue-staff/reservation/index',  // 场馆工作人员端口
      'staff_restaurant': '/pages/worker/restaurant/index',  // 餐厅工作人员端口 - 直接进入餐厅管理
      'manager': '/pages/manager/dashboard/index',  // 管理层端口
      'director': '/pages/manager/dashboard/index',  // 管理层端口
      'section_chief': '/pages/manager/dashboard/index'  // 管理层端口
    };

    // 获取对应角色的默认页面路径
    const targetUrl = roleDefaultPorts[role] || roleDefaultPorts['resident'];
    console.log('目标页面:', targetUrl);

    // 延迟跳转，确保用户看到登录成功提示
    setTimeout(() => {
      // 先设置TabBar
      if (role === 'staff_venue') {
        // 为场馆工作人员设置专用TabBar
        const tabBarConfig = {
          color: '#999999',
          selectedColor: '#007aff',
          backgroundColor: '#ffffff',
          borderStyle: 'black',
          list: [
            {
              pagePath: 'pages/venue-staff/reservation/index',
              text: '预约管理'
            },
            {
              pagePath: 'pages/venue-staff/venue/index',
              text: '场馆管理'
            },
            {
              pagePath: 'pages/venue-staff/profile/index',
              text: '我的'
            }
          ]
        };
        
        // 直接更新TabBar项
        tabBarConfig.list.forEach((item, index) => {
          wx.setTabBarItem({
            index: index,
            pagePath: item.pagePath,
            text: item.text
          });
        });
        
        // 强制显示TabBar
        wx.showTabBar();
        
        // 使用reLaunch跳转到目标页面，确保TabBar能够正确显示
        wx.reLaunch({
          url: targetUrl,
          success: () => {
            console.log('跳转成功');
          },
          fail: (err) => {
            console.error('跳转失败:', err);
          }
        });
      } else {
        // 为普通用户设置默认TabBar
        const tabBarConfig = {
          color: '#999999',
          selectedColor: '#007aff',
          backgroundColor: '#ffffff',
          borderStyle: 'black',
          list: [
            {
              pagePath: 'pages/index/index',
              text: '首页'
            },
            {
              pagePath: 'pages/service/service',
              text: '服务'
            },
            {
              pagePath: 'pages/mine/mine',
              text: '我的'
            }
          ]
        };
        
        // 直接更新TabBar项
        tabBarConfig.list.forEach((item, index) => {
          wx.setTabBarItem({
            index: index,
            pagePath: item.pagePath,
            text: item.text
          });
        });
        
        // 强制显示TabBar
        wx.showTabBar();
        
        // 使用reLaunch跳转到目标页面，确保TabBar能够正确显示
        wx.reLaunch({
          url: targetUrl,
          success: () => {
            console.log('跳转成功');
          },
          fail: (err) => {
            console.error('跳转失败:', err);
          }
        });
      }
    }, 1000);
  },
  
  // 注册
  register() {
    const { registerUsername, registerPassword, registerConfirmPassword, registerPhone, registerEmail, agreeTerms } = this.data;
    
    // 表单验证
    if (!registerUsername) {
      wx.showToast({
        title: '请输入用户名',
        icon: 'none'
      });
      return;
    }
    
    if (!registerPassword) {
      wx.showToast({
        title: '请输入密码',
        icon: 'none'
      });
      return;
    }
    
    if (registerPassword !== registerConfirmPassword) {
      wx.showToast({
        title: '两次输入的密码不一致',
        icon: 'none'
      });
      return;
    }
    
    // 密码强度验证
    if (!/^(?=.*[a-z])(?=.*[A-Z])(?=.*\d)(?=.*[@$!%*?&])[A-Za-z\d@$!%*?&]{8,}$/.test(registerPassword)) {
      wx.showToast({
        title: '密码至少8位，包含大小写字母、数字和特殊符号',
        icon: 'none'
      });
      return;
    }
    
    if (registerPhone && !/^1[3-9]\d{9}$/.test(registerPhone)) {
      wx.showToast({
        title: '请输入正确的手机号',
        icon: 'none'
      });
      return;
    }
    
    if (registerEmail && !/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(registerEmail)) {
      wx.showToast({
        title: '请输入正确的邮箱',
        icon: 'none'
      });
      return;
    }
    
    if (!agreeTerms) {
      wx.showToast({
        title: '请阅读并同意用户协议和隐私政策',
        icon: 'none'
      });
      return;
    }
    
    // 实际调用API注册
    wx.showLoading({
      title: '注册中...'
    });
    
    authApi.register({
      username: registerUsername,
      password: registerPassword,
      confirm_password: registerConfirmPassword,
      email: registerEmail,
      phone: registerPhone,
      agree_terms: agreeTerms,
      role: 'resident'
    }).then(res => {
      wx.hideLoading();
      if (res.message === 'User registered successfully') {
        wx.showToast({
          title: '注册成功',
          icon: 'success'
        });
        // 切换到登录页
        this.setData({ activeTab: 'login' });
      } else {
        wx.showToast({
          title: '注册失败',
          icon: 'none'
        });
      }
    }).catch(err => {
      wx.hideLoading();
      wx.showToast({
        title: err.message || '注册失败',
        icon: 'none'
      });
    });
  }
});

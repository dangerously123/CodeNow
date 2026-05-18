const { authApi } = require('../../utils/api');

Page({
  data: {
    isLoading: false,
    phone: '',
    code: '',
    isCodeSending: false,
    codeButtonText: '获取验证码'
  },

  onLoad() {
    console.log('登录页面加载');
    this.checkLoginStatus();
  },

  checkLoginStatus() {
    const isLoggedIn = wx.getStorageSync('isLoggedIn');
    const token = wx.getStorageSync('access_token');
    if (isLoggedIn && token) {
      const userInfo = wx.getStorageSync('userInfo') || {};
      this.redirectByRole(userInfo);
    }
  },

  async onWechatLogin() {
    if (this.data.isLoading) return;

    this.setData({ isLoading: true });

    try {
      wx.showLoading({ title: '正在登录...' });

      console.log('=== 微信一键登录开始 ===');

      console.log('步骤1: 获取微信登录凭证...');
      const loginRes = await new Promise((resolve, reject) => {
        wx.login({
          success: resolve,
          fail: reject
        });
      });

      console.log('登录凭证:', loginRes);

      if (!loginRes.code) {
        throw new Error('获取登录凭证失败');
      }

      console.log('步骤2: 调用登录接口...');
      console.log('请求URL:', `/auth/wechat/login?code=${loginRes.code}`);

      const res = await authApi.wechatLogin(loginRes.code, {});

      console.log('步骤3: 登录响应:', res);
      console.log('响应类型:', typeof res);
      console.log('响应字符串:', JSON.stringify(res));

      wx.hideLoading();

      if (res.access_token || res.token) {
        const accessToken = res.access_token || res.token;
        const userData = res.user || res;
        
        console.log('步骤4: 用户数据:', userData);
        console.log('用户ID:', userData.id);
        console.log('用户角色:', userData.role);
        
        wx.setStorageSync('isLoggedIn', true);
        wx.setStorageSync('userInfo', userData);
        wx.setStorageSync('access_token', accessToken);

        wx.showToast({
          title: '登录成功',
          icon: 'success'
        });

        this.logLogin(userData);
        this.redirectByRole(userData);
      } else {
        console.error('登录响应异常，缺少必要字段:', res);
        wx.showToast({
          title: '登录失败，请重试',
          icon: 'none'
        });
        this.setData({ isLoading: false });
      }
    } catch (err) {
      wx.hideLoading();
      this.setData({ isLoading: false });

      console.error('=== 微信登录失败 ===');
      console.error('错误详情:', err);
      console.error('错误消息:', err.message);

      if (err.statusCode === 401) {
        wx.showModal({
          title: '登录失败',
          content: '账号未授权，请联系管理员',
          showCancel: false
        });
      } else {
        wx.showToast({
          title: err.message || '登录失败，请重试',
          icon: 'none'
        });
      }
    }
  },

  logLogin(userInfo) {
    const logData = {
      userId: userInfo.account || userInfo.phone || userInfo.openid || userInfo.id,
      role: userInfo.role,
      name: userInfo.name || userInfo.nickName,
      loginTime: new Date().toISOString(),
      device: '微信小程序'
    };

    console.log('用户登录日志:', logData);

    const loginLogs = wx.getStorageSync('loginLogs') || [];
    loginLogs.push(logData);
    wx.setStorageSync('loginLogs', loginLogs);
  },

  redirectByRole(userInfo) {
    console.log('用户信息:', userInfo);
    let role = userInfo.role || 'resident';
    console.log('用户角色:', role);

    if (role === 'admin') {
      role = 'manager';
    }

    const roleDefaultPorts = {
      'resident': '/pages/index/index',
      'staff': '/pages/worker/task/index',
      'staff_maintenance': '/pages/worker/task/index',
      'staff_venue': '/pages/venue-staff/reservation/index',
      'staff_restaurant': '/pages/worker/restaurant/index',
      'manager': '/pages/manager/dashboard/index',
      'director': '/pages/manager/dashboard/index',
      'section_chief': '/pages/manager/dashboard/index'
    };

    const targetUrl = roleDefaultPorts[role] || roleDefaultPorts['resident'];
    console.log('目标页面:', targetUrl);

    setTimeout(() => {
      if (role === 'staff_venue') {
        const tabBarConfig = {
          color: '#999999',
          selectedColor: '#007aff',
          backgroundColor: '#ffffff',
          borderStyle: 'black',
          list: [
            { pagePath: 'pages/venue-staff/reservation/index', text: '预约管理' },
            { pagePath: 'pages/venue-staff/venue/index', text: '场馆管理' },
            { pagePath: 'pages/venue-staff/profile/index', text: '我的' }
          ]
        };

        tabBarConfig.list.forEach((item, index) => {
          wx.setTabBarItem({ index, pagePath: item.pagePath, text: item.text });
        });

        wx.showTabBar();
        wx.reLaunch({ url: targetUrl });
      } else {
        const tabBarConfig = {
          color: '#999999',
          selectedColor: '#007aff',
          backgroundColor: '#ffffff',
          borderStyle: 'black',
          list: [
            { pagePath: 'pages/index/index', text: '首页' },
            { pagePath: 'pages/service/service', text: '服务' },
            { pagePath: 'pages/mine/mine', text: '我的' }
          ]
        };

        tabBarConfig.list.forEach((item, index) => {
          wx.setTabBarItem({ index, pagePath: item.pagePath, text: item.text });
        });

        wx.showTabBar();
        wx.reLaunch({ url: targetUrl });
      }
    }, 1000);
  },

  onPhoneInput(e) {
    const phone = e.detail.value;
    this.setData({ phone });
  },

  onCodeInput(e) {
    const code = e.detail.value;
    this.setData({ code });
  },

  get canSubmit() {
    const { phone, code } = this.data;
    return phone.length === 11 && code.length === 6;
  },

  async onGetCode() {
    const { phone } = this.data;
    if (!phone || phone.length !== 11) {
      wx.showToast({
        title: '请输入正确的手机号',
        icon: 'none'
      });
      return;
    }

    this.setData({ isCodeSending: true, codeButtonText: '发送中...' });

    try {
      console.log('=== 获取验证码 ===');
      console.log('手机号:', phone);

      const res = await authApi.smsLogin(phone, null);
      console.log('获取验证码响应:', res);

      if (res.success || res.code === 0) {
        wx.showToast({
          title: '验证码已发送',
          icon: 'success'
        });
        this.startCodeTimer();
      } else {
        throw new Error(res.message || '获取验证码失败');
      }
    } catch (err) {
      console.error('获取验证码失败:', err);
      wx.showToast({
        title: err.message || '获取验证码失败',
        icon: 'none'
      });
      this.setData({ isCodeSending: false, codeButtonText: '获取验证码' });
    }
  },

  startCodeTimer() {
    let countdown = 60;
    this.setData({ codeButtonText: `${countdown}秒后重试` });

    const timer = setInterval(() => {
      countdown--;
      if (countdown <= 0) {
        clearInterval(timer);
        this.setData({ 
          isCodeSending: false, 
          codeButtonText: '获取验证码' 
        });
      } else {
        this.setData({ codeButtonText: `${countdown}秒后重试` });
      }
    }, 1000);
  },

  async onPhoneLogin() {
    const { phone, code } = this.data;
    
    if (!this.canSubmit) {
      wx.showToast({
        title: '请填写完整信息',
        icon: 'none'
      });
      return;
    }

    this.setData({ isLoading: true });

    try {
      wx.showLoading({ title: '正在登录...' });

      console.log('=== 手机号验证码登录 ===');
      console.log('手机号:', phone);
      console.log('验证码:', code);

      const res = await authApi.smsLogin(phone, code);
      console.log('登录响应:', res);

      wx.hideLoading();

      if (res.access_token || res.token) {
        const accessToken = res.access_token || res.token;
        const userData = res.user || res;

        console.log('用户数据:', userData);

        wx.setStorageSync('isLoggedIn', true);
        wx.setStorageSync('userInfo', userData);
        wx.setStorageSync('access_token', accessToken);

        wx.showToast({
          title: '登录成功',
          icon: 'success'
        });

        this.logLogin(userData);
        this.redirectByRole(userData);
      } else {
        throw new Error(res.message || '登录失败');
      }
    } catch (err) {
      wx.hideLoading();
      this.setData({ isLoading: false });

      console.error('手机号登录失败:', err);

      if (err.statusCode === 401) {
        wx.showModal({
          title: '登录失败',
          content: '账号未授权，请联系管理员',
          showCancel: false
        });
      } else {
        wx.showToast({
          title: err.message || '登录失败，请重试',
          icon: 'none'
        });
      }
    }
  }
});
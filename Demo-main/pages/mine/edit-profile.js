// 引入 API
const { userApi, authApi } = require('../../utils/api');

Page({
  data: {
    userInfo: {},
    phoneEditable: false,
    loading: false
  },

  async onLoad(options) {
    console.log('编辑个人信息页面加载');
    await this.loadUserInfo();
    
    // 获取事件通道（用于通知首页刷新）
    this.eventChannel = this.getOpenerEventChannel?.() || null;
  },

  // 加载用户信息
  async loadUserInfo() {
    this.setData({ loading: true });

    try {
      // 从后端获取最新用户信息
      let userInfo = await authApi.getProfile();
      console.log('用户信息:', userInfo);

      // 检查手机号是否已绑定
      const phoneEditable = !userInfo.phone;

      this.setData({
        userInfo,
        phoneEditable,
        loading: false
      });
    } catch (error) {
      console.error('加载用户信息失败:', error);
      this.setData({ loading: false });
      
      // 如果加载失败，使用本地存储的数据
      const localUserInfo = wx.getStorageSync('userInfo') || {};
      const phoneEditable = !localUserInfo.phone;
      
      this.setData({
        userInfo: localUserInfo,
        phoneEditable
      });
    }
  },

  // 绑定昵称输入
  bindNicknameInput(e) {
    this.setData({
      'userInfo.nickname': e.detail.value
    });
  },

  // 绑定手机号输入
  bindPhoneInput(e) {
    this.setData({
      'userInfo.phone': e.detail.value
    });
  },

  // 选择头像
  chooseAvatar() {
    wx.chooseImage({
      count: 1,
      sizeType: ['compressed'],
      sourceType: ['album', 'camera'],
      success: (res) => {
        const tempFilePaths = res.tempFilePaths;
        console.log('选择的头像:', tempFilePaths[0]);
        
        // 上传头像到服务器
        this.uploadAvatar(tempFilePaths[0]);
      },
      fail: (err) => {
        console.error('选择头像失败:', err);
      }
    });
  },

  // 上传头像到服务器
  uploadAvatar(filePath) {
    wx.showLoading({ title: '上传中...' });
    
    const { API_URL } = require('../../env.js');

    wx.uploadFile({
      url: `${API_URL}/upload/image`,
      filePath: filePath,
      name: 'file',
      header: {
        'Authorization': `Bearer ${wx.getStorageSync('token')}`
      },
      success: (res) => {
        console.log('头像上传结果:', res.data);
        try {
          const result = JSON.parse(res.data);
          if (result.success && result.data && result.data.url) {
            this.setData({
              'userInfo.avatarUrl': result.data.url
            });
            wx.showToast({
              title: '头像上传成功',
              icon: 'success'
            });
          } else {
            console.error('头像上传失败:', result.message);
            wx.showToast({
              title: '头像上传失败',
              icon: 'none'
            });
          }
        } catch (e) {
          console.error('解析上传结果失败:', e);
          wx.showToast({
            title: '上传失败',
            icon: 'none'
          });
        }
      },
      fail: (err) => {
        console.error('头像上传失败:', err);
        wx.showToast({
          title: '上传失败',
          icon: 'none'
        });
      },
      complete: () => {
        wx.hideLoading();
      }
    });
  },

  // 保存个人信息
  async saveProfile() {
    console.log('=== 开始保存个人信息 ===');
    const { userInfo } = this.data;
    console.log('当前用户信息:', userInfo);
    
    // 验证表单
    if (!userInfo.nickname) {
      wx.showToast({
        title: '请输入昵称',
        icon: 'none'
      });
      return;
    }
    
    if (!userInfo.phone) {
      wx.showToast({
        title: '请输入手机号',
        icon: 'none'
      });
      return;
    }
    
    // 验证手机号格式
    const phoneRegex = /^1[3-9]\d{9}$/;
    if (!phoneRegex.test(userInfo.phone)) {
      wx.showToast({
        title: '请输入正确的手机号',
        icon: 'none'
      });
      return;
    }
    
    this.setData({ loading: true });
    
    try {
      // 准备更新数据
      const updateData = {
        nickname: userInfo.nickname,
        phone: userInfo.phone
      };
      
      // 如果有头像URL（已上传到服务器的），添加头像字段
      if (userInfo.avatarUrl && userInfo.avatarUrl.indexOf('http') !== -1) {
        updateData.avatar_url = userInfo.avatarUrl;
        console.log('检测到头像URL，添加到更新数据:', userInfo.avatarUrl);
      }
      console.log('准备更新的数据:', updateData);
      
      // 调用API更新用户信息
      let updatedUserInfo;
      try {
        console.log('尝试使用authApi更新用户信息...');
        updatedUserInfo = await authApi.bindUserInfo(updateData);
        console.log('通过authApi更新用户信息成功:', updatedUserInfo);
        
        // 验证返回的数据
        if (!updatedUserInfo || Object.keys(updatedUserInfo).length === 0) {
          console.error('后端返回的更新数据为空');
          throw new Error('更新失败，返回数据为空');
        }
      } catch (error) {
        console.error('authApi更新失败:', error);
        throw error;
      }
      
      // 重新获取最新的用户信息，确保数据同步
      try {
        console.log('重新获取最新的用户信息...');
        const latestUserInfo = await authApi.getProfile();
        console.log('重新获取的最新用户信息:', latestUserInfo);
        
        // 验证返回的数据
        if (latestUserInfo && Object.keys(latestUserInfo).length > 0) {
          updatedUserInfo = latestUserInfo;
        }
      } catch (error) {
        console.error('重新获取用户信息失败，使用更新后的数据:', error);
      }
      
      // 更新本地存储
      console.log('更新本地存储...');
      wx.setStorageSync('userInfo', updatedUserInfo);
      console.log('本地存储已更新');
      
      // 显示成功提示
      wx.showToast({
        title: '保存成功',
        icon: 'success',
        duration: 1500
      });
      console.log('保存成功，准备返回上一页');
      
      // 通过事件通道通知首页刷新用户信息
      if (this.eventChannel && typeof this.eventChannel.emit === 'function') {
        console.log('发送用户信息更新事件');
        this.eventChannel.emit('userInfoUpdated', updatedUserInfo);
      } else {
        // 如果没有事件通道，使用wx.setStorage触发首页监听
        console.log('触发storage变化通知');
        // 额外设置一个标志位触发监听
        wx.setStorageSync('userInfoUpdated', Date.now());
      }
      
      // 延迟返回上一页
      setTimeout(() => {
        console.log('返回上一页');
        wx.navigateBack({
          delta: 1
        });
      }, 1500);
    } catch (error) {
      console.error('保存个人信息失败:', error);
      this.setData({ loading: false });
      
      // 显示错误提示
      wx.showToast({
        title: '保存失败，请重试',
        icon: 'none',
        duration: 2000
      });
    }
  },

  // 返回上一页
  goBack() {
    wx.navigateBack();
  }
});
// 引入 API
const { authApi, userApi } = require('../../../../utils/api');

Page({
  data: {
    userInfo: {},
    phoneEditable: false,
    loading: false
  },

  async onLoad(options) {
    console.log('编辑个人信息页面加载');
    await this.loadUserInfo();
    
    this.eventChannel = this.getOpenerEventChannel?.() || null;
  },

  async loadUserInfo() {
    this.setData({ loading: true });

    try {
      let userInfo = await authApi.getProfile();
      console.log('用户信息:', userInfo);

      const phoneEditable = !userInfo.phone;

      this.setData({
        userInfo,
        phoneEditable,
        loading: false
      });
    } catch (error) {
      console.error('加载用户信息失败:', error);
      this.setData({ loading: false });
      
      const localUserInfo = wx.getStorageSync('userInfo') || {};
      const phoneEditable = !localUserInfo.phone;
      
      this.setData({
        userInfo: localUserInfo,
        phoneEditable
      });
    }
  },

  bindNicknameInput(e) {
    this.setData({
      'userInfo.nickname': e.detail.value
    });
  },

  bindPhoneInput(e) {
    this.setData({
      'userInfo.phone': e.detail.value
    });
  },

  chooseAvatar() {
    wx.chooseImage({
      count: 1,
      sizeType: ['compressed'],
      sourceType: ['album', 'camera'],
      success: (res) => {
        const tempFilePaths = res.tempFilePaths;
        console.log('选择的头像:', tempFilePaths[0]);
        
        this.uploadAvatar(tempFilePaths[0]);
      },
      fail: (err) => {
        console.error('选择头像失败:', err);
      }
    });
  },

  uploadAvatar(filePath) {
    wx.showLoading({ title: '上传中...' });
    
    const { API_URL } = require('../../../../../env.js');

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

  async saveProfile() {
    console.log('=== 开始保存个人信息 ===');
    const { userInfo } = this.data;
    console.log('当前用户信息:', userInfo);
    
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
      const updateData = {
        nickname: userInfo.nickname,
        phone: userInfo.phone
      };
      
      if (userInfo.avatarUrl && userInfo.avatarUrl.indexOf('http') !== -1) {
        updateData.avatar_url = userInfo.avatarUrl;
        console.log('检测到头像URL，添加到更新数据:', userInfo.avatarUrl);
      }
      console.log('准备更新的数据:', updateData);
      
      let updatedUserInfo;
      try {
        console.log('尝试使用userApi更新用户信息...');
        updatedUserInfo = await userApi.updateUserInfo(updateData);
        console.log('通过userApi更新用户信息成功:', updatedUserInfo);
        
        if (!updatedUserInfo || Object.keys(updatedUserInfo).length === 0) {
          console.error('后端返回的更新数据为空');
          throw new Error('更新失败，返回数据为空');
        }
      } catch (error) {
        console.error('userApi更新失败:', error);
        throw error;
      }
      
      try {
        console.log('重新获取最新的用户信息...');
        const latestUserInfo = await authApi.getProfile();
        console.log('重新获取的最新用户信息:', latestUserInfo);
        
        if (latestUserInfo && Object.keys(latestUserInfo).length > 0) {
          updatedUserInfo = latestUserInfo;
        }
      } catch (error) {
        console.error('重新获取用户信息失败，使用更新后的数据:', error);
      }
      
      console.log('更新本地存储...');
      wx.setStorageSync('userInfo', updatedUserInfo);
      console.log('本地存储已更新');
      
      wx.showToast({
        title: '保存成功',
        icon: 'success',
        duration: 1500
      });
      console.log('保存成功，准备返回上一页');
      
      if (this.eventChannel && typeof this.eventChannel.emit === 'function') {
        console.log('发送用户信息更新事件');
        this.eventChannel.emit('userInfoUpdated', updatedUserInfo);
      } else {
        console.log('触发storage变化通知');
        wx.setStorageSync('userInfoUpdated', Date.now());
      }
      
      setTimeout(() => {
        console.log('返回上一页');
        wx.navigateBack({
          delta: 1
        });
      }, 1500);
    } catch (error) {
      console.error('保存个人信息失败:', error);
      this.setData({ loading: false });
      
      wx.showToast({
        title: '保存失败，请重试',
        icon: 'none',
        duration: 2000
      });
    }
  },

  goBack() {
    wx.navigateBack();
  }
});
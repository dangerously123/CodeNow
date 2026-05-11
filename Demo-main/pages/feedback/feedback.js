// 引入 API
const { homeApi, feedbackApi } = require('../../utils/api');

// 防抖函数
function debounce(fn, delay) {
  let timer = null;
  return function() {
    clearTimeout(timer);
    timer = setTimeout(() => {
      fn.apply(this, arguments);
    }, delay);
  };
}

Page({
  data: {
    // 反馈分类列表
    categoryList: [
      { value: 'problem', label: '问题类', icon: '⚠️' },
      { value: 'suggestion', label: '建议类', icon: '💡' },
      { value: 'complaint', label: '投诉类', icon: '😤' },
      { value: 'other', label: '其他类', icon: '📝' }
    ],
    // 表单数据
    feedbackCategory: '',
    title: '',
    description: '',
    contactInfo: '',
    uploadedFiles: [],
    // 加载状态
    loading: false,
    // 提交状态
    submitting: false
  },
  
  async onLoad(options) {
    console.log('问题反馈页面加载', options);
    // 检查登录状态
    this.checkLoginStatus();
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
  
  // 选择分类
  selectCategory(e) {
    const category = e.currentTarget.dataset.category;
    this.setData({
      feedbackCategory: category
    });
  },
  
  // 处理标题输入
  bindTitleInput: debounce(function(e) {
    this.setData({ title: e.detail.value });
  }, 300),
  
  // 处理描述输入
  bindDescriptionInput: debounce(function(e) {
    this.setData({ description: e.detail.value });
  }, 300),
  
  // 处理联系方式输入
  bindContactInfoInput: debounce(function(e) {
    this.setData({ contactInfo: e.detail.value });
  }, 300),
  
  // 选择图片 - 显示操作菜单
  chooseImage() {
    const remainingCount = 9 - this.data.uploadedFiles.length;
    if (remainingCount <= 0) {
      wx.showToast({ title: '最多上传9张图片', icon: 'none' });
      return;
    }

    wx.showActionSheet({
      itemList: ['拍照', '从相册选择'],
      success: (res) => {
        if (res.tapIndex === 0) {
          // 拍照
          this.takePhoto(remainingCount);
        } else if (res.tapIndex === 1) {
          // 从相册选择
          this.selectFromAlbum(remainingCount);
        }
      }
    });
  },

  // 拍照
  async takePhoto(count) {
    wx.chooseMedia({
      count: 1,
      mediaType: ['image'],
      sourceType: ['camera'],
      sizeType: ['compressed'],
      success: async (res) => {
        const tempFile = res.tempFiles[0];
        // 立即上传到后端
        await this.uploadImageFile(tempFile.tempFilePath, 'camera');
      },
      fail: (err) => {
        if (err.errMsg && !err.errMsg.includes('cancel')) {
          wx.showToast({ title: '拍照失败', icon: 'none' });
        }
      }
    });
  },

  // 从相册选择
  async selectFromAlbum(count) {
    wx.chooseMedia({
      count: count,
      mediaType: ['image'],
      sourceType: ['album'],
      sizeType: ['compressed'],
      success: async (res) => {
        // 逐个上传到后端
        for (const file of res.tempFiles) {
          await this.uploadImageFile(file.tempFilePath, 'album');
        }
      },
      fail: (err) => {
        if (err.errMsg && !err.errMsg.includes('cancel')) {
          wx.showToast({ title: '选择图片失败', icon: 'none' });
        }
      }
    });
  },

  // 上传图片到后端
  async uploadImageFile(filePath, sourceType) {
    wx.showLoading({ title: '上传中...' });
    try {
      const result = await feedbackApi.uploadFile(filePath, 'image', sourceType);
      console.log('上传成功:', result);
      
      // 转换相对路径为完整URL
      const BASE_URL = 'http://localhost:8000';
      const fileUrl = result.file_url ? BASE_URL + result.file_url : filePath;
      const thumbnailUrl = result.thumbnail_url ? BASE_URL + result.thumbnail_url : null;
      
      // 添加到已上传列表
      const newFile = {
        url: fileUrl,
        type: 'image',
        thumbnailUrl: thumbnailUrl,
        width: result.width,
        height: result.height,
        sourceType: sourceType
      };
      
      this.setData({
        uploadedFiles: [...this.data.uploadedFiles, newFile]
      });
      
      wx.hideLoading();
      wx.showToast({ 
        title: result.tips || '上传成功', 
        icon: 'success',
        duration: 1500
      });
    } catch (error) {
      wx.hideLoading();
      console.error('上传失败:', error);
      wx.showToast({ title: '上传失败', icon: 'none' });
    }
  },
  
  // 语音输入
  startVoiceInput() {
    const that = this;
    
    // 检查是否支持语音识别
    if (!wx.getRecorderManager) {
      wx.showToast({ 
        title: '当前设备不支持语音输入', 
        icon: 'none' 
      });
      return;
    }
    
    const recorderManager = wx.getRecorderManager();
    
    recorderManager.onStart(() => {
      wx.showToast({
        title: '正在录音...',
        icon: 'none',
        duration: 60000
      });
    });
    
    recorderManager.onStop((res) => {
      wx.hideToast();
      
      // 模拟语音识别结果（实际项目中需要调用语音识别API）
      wx.showModal({
        title: '语音输入',
        content: '请手动输入或使用语音识别API',
        editable: true,
        placeholderText: '请输入语音识别结果',
        success: (modalRes) => {
          if (modalRes.confirm && modalRes.content.trim()) {
            const newDescription = that.data.description 
              ? that.data.description + '\n' + modalRes.content 
              : modalRes.content;
            that.setData({ description: newDescription });
          }
        }
      });
    });
    
    recorderManager.onError((err) => {
      wx.hideToast();
      console.error('录音错误:', err);
      wx.showToast({ 
        title: '录音失败，请重试', 
        icon: 'none' 
      });
    });
    
    // 开始录音
    try {
      recorderManager.start({
        duration: 60000,
        sampleRate: 16000,
        numberOfChannels: 1,
        encodeBitRate: 48000,
        format: 'mp3'
      });
    } catch (error) {
      console.error('启动录音失败:', error);
      wx.showToast({ 
        title: '启动录音失败', 
        icon: 'none' 
      });
    }
  },

  // 删除文件
  deleteFile(e) {
    const index = e.currentTarget.dataset.index;
    const uploadedFiles = [...this.data.uploadedFiles];
    uploadedFiles.splice(index, 1);
    this.setData({ uploadedFiles });
  },
  
  // 提交反馈
  async submitFeedback() {
    // 表单验证
    if (!this.data.feedbackCategory) {
      wx.showToast({ title: '请选择反馈分类', icon: 'none' });
      return;
    }
    if (!this.data.title) {
      wx.showToast({ title: '请填写反馈标题', icon: 'none' });
      return;
    }
    if (!this.data.description) {
      wx.showToast({ title: '请填写反馈内容', icon: 'none' });
      return;
    }
    
    this.setData({ submitting: true });
    
    try {
      // 构建媒体文件列表
      const mediaFiles = this.data.uploadedFiles.map(file => ({
        media_type: file.type || 'image',
        file_url: file.url,
        file_size: file.size || 0,
        thumbnail_url: file.thumbnailUrl || file.url
      }));
      
      // 构建提交数据
      const feedbackData = {
        type: this.data.feedbackCategory,
        title: this.data.title,
        description: this.data.description,
        contact_info: this.data.contactInfo,
        media_files: mediaFiles
      };
      
      console.log('提交反馈数据:', feedbackData);
      
      // 调用创建问题反馈API
      const result = await feedbackApi.createProblemFeedback(feedbackData);
      console.log('提交结果:', result);
      
      this.setData({ submitting: false });
      
      wx.showToast({ 
        title: '反馈提交成功', 
        icon: 'success',
        duration: 2000
      });
      
      // 重置表单
      this.resetForm();
      
      // 跳转到首页
      setTimeout(() => {
        wx.switchTab({ url: '/pages/index/index' });
      }, 1500);
      
    } catch (error) {
      this.setData({ submitting: false });
      console.error('提交失败:', error);
      
      // 显示详细的错误信息
      let errorMsg = '提交失败，请重试';
      if (error.message) {
        errorMsg = error.message;
      }
      
      wx.showModal({
        title: '提交失败',
        content: errorMsg,
        showCancel: false
      });
    }
  },
  
  // 重置表单
  resetForm() {
    this.setData({
      feedbackCategory: '',
      title: '',
      description: '',
      contactInfo: '',
      uploadedFiles: []
    });
  },
  
  // 返回首页
  goBack() {
    wx.navigateBack();
  }
});
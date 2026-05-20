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
  
  // 选择媒体 - 显示操作菜单
  chooseMedia() {
    const remainingCount = 9 - this.data.uploadedFiles.length;
    if (remainingCount <= 0) {
      wx.showToast({ title: '最多上传9个文件', icon: 'none' });
      return;
    }

    wx.showActionSheet({
      itemList: ['拍照/视频', '从相册选择', '语音录制'],
      success: (res) => {
        if (res.tapIndex === 0) {
          // 拍照/视频
          this.takeMedia(remainingCount);
        } else if (res.tapIndex === 1) {
          // 从相册选择
          this.selectFromAlbum(remainingCount);
        } else if (res.tapIndex === 2) {
          // 语音录制
          this.startVoiceInput();
        }
      }
    });
  },

  // 拍照/录像
  async takeMedia(count) {
    const that = this;
    
    if (wx.chooseMedia) {
      wx.chooseMedia({
        count: 1,
        mediaType: ['image', 'video'],
        sourceType: ['camera'],
        sizeType: ['compressed'],
        maxDuration: 60,
        success: async (res) => {
          try {
            const tempFile = res.tempFiles[0];
            if (tempFile.type === 'image') {
              await that.uploadImageFile(tempFile.tempFilePath, 'camera');
            } else if (tempFile.type === 'video') {
              await that.uploadVideoFile(tempFile.tempFilePath, tempFile.duration, 'camera');
            }
          } catch (error) {
            console.error('处理拍摄文件失败:', error);
            wx.showToast({ title: '处理文件失败', icon: 'none' });
          }
        },
        fail: (err) => {
          console.error('chooseMedia 失败:', err);
          if (err.errMsg && !err.errMsg.includes('cancel')) {
            if (err.errMsg.includes('auth deny')) {
              wx.showModal({
                title: '权限不足',
                content: '请在系统设置中开启相机权限',
                showCancel: false
              });
            } else {
              wx.showToast({ title: '拍摄失败', icon: 'none' });
            }
          }
        }
      });
    } else {
      wx.showToast({ title: '当前版本不支持拍摄', icon: 'none' });
    }
  },

  // 从相册选择
  async selectFromAlbum(count) {
    const that = this;
    
    if (wx.chooseMedia) {
      wx.chooseMedia({
        count: count,
        mediaType: ['image', 'video'],
        sourceType: ['album'],
        sizeType: ['compressed'],
        maxDuration: 60,
        success: async (res) => {
          try {
            for (const file of res.tempFiles) {
              if (file.type === 'image') {
                await that.uploadImageFile(file.tempFilePath, 'album');
              } else if (file.type === 'video') {
                await that.uploadVideoFile(file.tempFilePath, file.duration, 'album');
              }
            }
          } catch (error) {
            console.error('处理相册文件失败:', error);
            wx.showToast({ title: '处理文件失败', icon: 'none' });
          }
        },
        fail: (err) => {
          console.error('chooseMedia 失败:', err);
          if (err.errMsg && !err.errMsg.includes('cancel')) {
            if (err.errMsg.includes('auth deny')) {
              wx.showModal({
                title: '权限不足',
                content: '请在系统设置中开启相册权限',
                showCancel: false
              });
            } else {
              wx.showToast({ title: '选择文件失败', icon: 'none' });
            }
          }
        }
      });
    } else {
      wx.showToast({ title: '当前版本不支持选择文件', icon: 'none' });
    }
  },

  // 上传图片到后端
  async uploadImageFile(filePath, sourceType) {
    wx.showLoading({ title: '上传中...' });
    try {
      const result = await feedbackApi.uploadFile(filePath, 'image', sourceType);
      console.log('=== 上传结果详情 ===');
      console.log('原始返回:', result);
      
      // 处理不同的数据结构
      let fileUrl = null;
      let thumbnailUrl = null;
      let tips = '上传成功';
      let width = 0;
      let height = 0;
      
      // 检查上传是否成功
      if (result && typeof result === 'object') {
        // 检查是否有错误
        if (result.success === false || result.error || result.code === 500) {
          throw new Error(result.message || '上传失败');
        }
        
        if (result.file_url) {
          fileUrl = result.file_url;
        } else if (result.data && result.data.url) {
          fileUrl = result.data.url;
        } else if (result.url) {
          fileUrl = result.url;
        }
        
        if (result.thumbnail_url) {
          thumbnailUrl = result.thumbnail_url;
        } else if (result.data && result.data.thumbnail_url) {
          thumbnailUrl = result.data.thumbnail_url;
        } else if (result.data && result.data.thumbnail) {
          thumbnailUrl = result.data.thumbnail;
        }
        
        if (result.tips) {
          tips = result.tips;
        } else if (result.message) {
          tips = result.message;
        }
        
        width = result.width || result.data?.width || 0;
        height = result.height || result.data?.height || 0;
      }
      
      // 检查文件URL是否有效（必须是http/https开头）
      if (!fileUrl || !fileUrl.startsWith('http')) {
        throw new Error('上传失败：未获取到有效的文件URL');
      }
      
      const { BASE_URL } = require('../../env.js');
      
      // 确保 URL 是完整的
      if (!fileUrl.startsWith('http')) {
        fileUrl = BASE_URL + fileUrl;
      }
      if (thumbnailUrl && !thumbnailUrl.startsWith('http')) {
        thumbnailUrl = BASE_URL + thumbnailUrl;
      }
      
      console.log('最终文件URL:', fileUrl);
      console.log('缩略图URL:', thumbnailUrl);
      
      const newFile = {
        url: fileUrl,
        type: 'image',
        thumbnailUrl: thumbnailUrl,
        width: width,
        height: height,
        sourceType: sourceType
      };
      
      this.setData({
        uploadedFiles: [...this.data.uploadedFiles, newFile]
      });
      
      wx.showToast({ 
        title: tips || '上传成功', 
        icon: 'success',
        duration: 1500
      });
    } catch (error) {
      console.error('=== 上传失败详情 ===');
      console.error('错误信息:', error.message);
      
      try {
        const newFile = {
          url: filePath,
          type: 'image',
          thumbnailUrl: null,
          sourceType: sourceType,
          isLocal: true
        };
        
        this.setData({
          uploadedFiles: [...this.data.uploadedFiles, newFile]
        });
        
        wx.showToast({ 
          title: '已保存到本地，稍后同步', 
          icon: 'none',
          duration: 2000
        });
      } catch (e) {
        console.error('保存本地文件失败:', e);
        wx.showToast({ title: '上传失败', icon: 'none' });
      }
    } finally {
      wx.hideLoading();
    }
  },

  // 上传视频到后端
  async uploadVideoFile(filePath, duration, sourceType) {
    wx.showLoading({ title: '上传中...' });
    try {
      const result = await feedbackApi.uploadFile(filePath, 'video', sourceType);
      console.log('=== 视频上传结果详情 ===');
      console.log('原始返回:', result);
      
      let fileUrl = null;
      let thumbnailUrl = null;
      let tips = '上传成功';
      
      // 检查上传是否成功
      if (result && typeof result === 'object') {
        // 检查是否有错误
        if (result.success === false || result.error || result.code === 500) {
          throw new Error(result.message || '上传失败');
        }
        
        if (result.file_url) {
          fileUrl = result.file_url;
        } else if (result.data && result.data.url) {
          fileUrl = result.data.url;
        } else if (result.url) {
          fileUrl = result.url;
        }
        
        if (result.thumbnail_url) {
          thumbnailUrl = result.thumbnail_url;
        } else if (result.data && result.data.thumbnail_url) {
          thumbnailUrl = result.data.thumbnail_url;
        } else if (result.data && result.data.thumbnail) {
          thumbnailUrl = result.data.thumbnail;
        }
        
        if (result.tips) {
          tips = result.tips;
        } else if (result.message) {
          tips = result.message;
        }
      }
      
      // 检查文件URL是否有效（必须是http/https开头）
      if (!fileUrl || !fileUrl.startsWith('http')) {
        throw new Error('上传失败：未获取到有效的文件URL');
      }
      
      const { BASE_URL } = require('../../env.js');
      
      // 确保 URL 是完整的
      if (!fileUrl.startsWith('http')) {
        fileUrl = BASE_URL + fileUrl;
      }
      if (thumbnailUrl && !thumbnailUrl.startsWith('http')) {
        thumbnailUrl = BASE_URL + thumbnailUrl;
      }
      
      console.log('最终文件URL:', fileUrl);
      console.log('缩略图URL:', thumbnailUrl);
      
      const newFile = {
        url: fileUrl,
        type: 'video',
        thumbnailUrl: thumbnailUrl,
        duration: duration,
        durationStr: String(duration),
        sourceType: sourceType
      };
      
      this.setData({
        uploadedFiles: [...this.data.uploadedFiles, newFile]
      });
      
      wx.showToast({ 
        title: tips || '上传成功', 
        icon: 'success',
        duration: 1500
      });
    } catch (error) {
      console.error('=== 视频上传失败详情 ===');
      console.error('错误信息:', error.message);
      
      try {
        const newFile = {
          url: filePath,
          type: 'video',
          thumbnailUrl: null,
          duration: duration,
          durationStr: String(duration),
          sourceType: sourceType,
          isLocal: true
        };
        
        this.setData({
          uploadedFiles: [...this.data.uploadedFiles, newFile]
        });
        
        wx.showToast({ 
          title: '已保存到本地，稍后同步', 
          icon: 'none',
          duration: 2000
        });
      } catch (e) {
        console.error('保存本地视频失败:', e);
        wx.showToast({ title: '上传失败', icon: 'none' });
      }
    } finally {
      wx.hideLoading();
    }
  },
  
  initRecorderManager() {
    if (!wx.getRecorderManager) {
      return;
    }
    const recorderManager = wx.getRecorderManager();
    
    recorderManager.onStart(() => {
      console.log('录音开始');
    });
    
    recorderManager.onStop(async (res) => {
      const tempFilePath = res.tempFilePath;
      
      wx.showLoading({ title: '上传音频中...' });
      
      try {
        const result = await feedbackApi.uploadFile(tempFilePath, 'voice', 'record');
        console.log('音频上传结果:', result);
        
        let fileUrl = null;
        if (result && typeof result === 'object') {
          if (result.url) {
            fileUrl = result.url;
          } else if (result.file_url) {
            fileUrl = result.file_url;
          } else if (result.data && result.data.url) {
            fileUrl = result.data.url;
          }
        }
        
        if (!fileUrl || !fileUrl.startsWith('http')) {
          throw new Error('上传失败：未获取到有效的文件URL');
        }
        
        const voiceFile = {
          url: fileUrl,
          type: 'voice',
          duration: res.duration,
          durationStr: (res.duration / 1000).toFixed(1),
          isNew: true
        };
        
        this.setData({
          uploadedFiles: [...this.data.uploadedFiles, voiceFile],
          isRecording: false
        });
        
        wx.hideLoading();
        wx.showToast({
          title: '语音录制成功',
          icon: 'success',
          duration: 1500
        });
      } catch (error) {
        console.error('音频上传失败:', error);
        wx.hideLoading();
        wx.showToast({
          title: '音频上传失败，请重试',
          icon: 'none',
          duration: 2000
        });
        this.setData({ isRecording: false });
      }
    });
    
    recorderManager.onError((err) => {
      console.error('录音失败:', err);
      this.setData({ isRecording: false });
      wx.showToast({ title: '录音失败，请重试', icon: 'none' });
    });
    
    this.setData({ recorderManager });
  },

  // 语音输入
  startVoiceInput() {
    if (!wx.getRecorderManager) {
      wx.showToast({ 
        title: '当前设备不支持语音输入', 
        icon: 'none' 
      });
      return;
    }
    
    if (!this.data.recorderManager) {
      this.initRecorderManager();
    }
    
    const { recorderManager } = this.data;
    
    recorderManager.start({
      duration: 60000,
      sampleRate: 44100,
      numberOfChannels: 1,
      encodeBitRate: 192000,
      format: 'mp3'
    });
    
    this.setData({ isRecording: true });
    wx.showToast({ 
      title: '开始录音，点击结束', 
      icon: 'none',
      duration: 2000
    });
    
    setTimeout(() => {
      const { isRecording } = this.data;
      if (isRecording) {
        recorderManager.stop();
        this.setData({ isRecording: false });
        wx.showToast({ title: '录音已自动停止', icon: 'none' });
      }
    }, 30000);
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
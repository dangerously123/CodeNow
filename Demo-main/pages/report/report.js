const { homeApi, feedbackApi, staffApi, userApi, authApi } = require('../../utils/api');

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
    categoryList: [
      { value: 'problem', label: '问题类', icon: '⚠️' },
      { value: 'suggestion', label: '建议类', icon: '💡' },
      { value: 'complaint', label: '投诉类', icon: '😤' },
      { value: 'other', label: '其他类', icon: '📝' }
    ],
    eventCategory: 'other',
    eventTime: '',
    description: '',
    contactInfo: '',
    phone: '',
    isAutoFilled: false,
    uploadedFiles: [],
    isEditMode: false,
    isResubmit: false,
    autoSubmit: false,
    isRecording: false,
    recorderManager: null,
    recordingFile: null,
    audioManager: null,
    categoryMapping: {},
    reverseMapping: {}
  },
  
  async onLoad(options) {
    console.log('随手拍页面加载', options);
    this.checkLoginStatus();
    this.refreshTime();
    await this.getUserInfo();
    await this.loadCategoryMapping();
    this.initRecorderManager();
    this.initAudioManager();
    
    const isEditMode = options.edit === 'true';
    const isResubmit = options.resubmit === 'true';
    const autoSubmit = options.autoSubmit === 'true';
    const ticketId = options.id;
    
    this.setData({ isEditMode, isResubmit, autoSubmit });
    this.ticketId = ticketId;
    
    if (isEditMode) {
      const eventChannel = this.getOpenerEventChannel();
      eventChannel.on('editTicket', (data) => {
        console.log('编辑工单数据:', data);
        this.fillFormData(data.ticket);
        if (data.isResubmit) {
          this.setData({ isResubmit: true });
        }
        if (data.autoSubmit) {
          this.setData({ autoSubmit: true });
        }
      });
      
      try {
        const ticket = await feedbackApi.getFeedbackDetail(ticketId);
        this.fillFormData(ticket);
      } catch (error) {
        console.error('加载工单详情失败:', error);
        wx.showToast({ title: '加载失败', icon: 'none' });
      }
      
      if (autoSubmit) {
        setTimeout(() => {
          this.submitReport();
        }, 1000);
      }
    }
  },
  
  checkLoginStatus() {
    const isLoggedIn = wx.getStorageSync('isLoggedIn');
    const token = wx.getStorageSync('access_token');
    if (!isLoggedIn || !token) {
      wx.redirectTo({
        url: '/pages/login/login'
      });
    }
  },
  
  async getUserInfo() {
    console.log('开始获取用户信息...');
    try {
      const localUserInfo = wx.getStorageSync('userInfo');
      console.log('从本地存储获取到的用户信息:', localUserInfo);
      
      if (localUserInfo) {
        const phone = localUserInfo.phone || localUserInfo.contact_phone || localUserInfo.mobile;
        console.log('从用户信息提取到的手机号码:', phone);
        
        if (phone) {
          this.setData({
            phone: phone,
            isAutoFilled: true
          });
          console.log('自动填充用户绑定的手机号:', phone);
          return;
        }
      }
      
      const savedPhone = wx.getStorageSync('lastUsedPhone');
      if (savedPhone) {
        console.log('使用上次保存的电话号码:', savedPhone);
        this.setData({
          phone: savedPhone,
          isAutoFilled: true
        });
        return;
      }
      
      console.log('未找到保存的电话，保持为空');
      this.setData({
        phone: '',
        isAutoFilled: false
      });
    } catch (error) {
      console.error('获取用户信息失败:', error);
      this.setData({
        phone: '',
        isAutoFilled: false
      });
    }
  },
  
  fillFormData(ticket) {
    let eventCategory = ticket.type || 'other';
    const { categoryMapping } = this.data;
    
    if (categoryMapping && ticket.type) {
      eventCategory = categoryMapping[ticket.type] || 'other';
    }
    
    this.setData({
      eventCategory,
      description: ticket.description || '',
      contactInfo: ticket.location?.room || ticket.household_number || '',
      phone: ticket.contact?.contact_phone || ticket.contact_phone || ''
    });
    
    if (ticket.mediaFiles && ticket.mediaFiles.length > 0) {
      const uploadedFiles = ticket.mediaFiles.map(file => ({
        url: file.file_url || file.url,
        type: 'image',
        thumbnailUrl: file.thumbnail_url
      }));
      this.setData({ uploadedFiles });
    }
  },
  
  async loadCategoryMapping() {
    try {
      const result = await feedbackApi.getCategoryMapping();
      console.log('获取分类映射:', result);
      
      if (result && result.data) {
        this.setData({
          categoryMapping: result.data.mapping || {},
          reverseMapping: result.data.reverse_mapping || {}
        });
        
        if (result.data.main_categories && result.data.main_categories.length > 0) {
          this.setData({
            categoryList: result.data.main_categories
          });
        }
      }
    } catch (error) {
      console.error('加载分类映射失败:', error);
    }
  },
  
  getMappedCategory(mainCategory) {
    const { reverseMapping } = this.data;
    const subCategories = reverseMapping[mainCategory];
    
    if (subCategories && subCategories.length > 0) {
      return subCategories[0];
    }
    
    const defaultMapping = {
      'problem': 'sanitation',
      'suggestion': 'suggestion',
      'complaint': 'complaint',
      'other': 'other'
    };
    
    return defaultMapping[mainCategory] || 'other';
  },
  
  selectCategory(e) {
    const category = e.currentTarget.dataset.category;
    this.setData({
      eventCategory: category
    });
  },
  
  refreshTime() {
    const now = new Date();
    const year = now.getFullYear();
    const month = String(now.getMonth() + 1).padStart(2, '0');
    const day = String(now.getDate()).padStart(2, '0');
    const hours = String(now.getHours()).padStart(2, '0');
    const minutes = String(now.getMinutes()).padStart(2, '0');
    const eventTime = `${year}-${month}-${day} ${hours}:${minutes}`;
    this.setData({ eventTime });
  },
  
  bindDescriptionInput: debounce(function(e) {
    this.setData({ description: e.detail.value });
  }, 300),
  
  bindContactInfoInput: debounce(function(e) {
    this.setData({ contactInfo: e.detail.value });
  }, 300),
  
  bindPhoneInput: debounce(function(e) {
    const phone = e.detail.value;
    this.setData({ phone });
    if (phone) {
      wx.setStorageSync('lastUsedPhone', phone);
      this.savePhoneToServer(phone);
    }
  }, 300),
  
  async savePhoneToServer(phone) {
    try {
      console.log('尝试保存电话号码到服务器:', phone);
      const localUserInfo = wx.getStorageSync('userInfo');
      
      if (localUserInfo) {
        const result = await userApi.updateUserInfo({ phone });
        console.log('电话号码保存成功:', result);
        
        const updatedUserInfo = { ...localUserInfo, phone };
        wx.setStorageSync('userInfo', updatedUserInfo);
      }
    } catch (error) {
      console.error('保存电话号码到服务器失败:', error);
    }
  },
  
  initRecorderManager() {
    const recorderManager = wx.getRecorderManager();
    this.setData({ recorderManager });
    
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
          isNew: true
        };
        
        this.setData({
          uploadedFiles: [...this.data.uploadedFiles, voiceFile],
          recordingFile: voiceFile,
          isRecording: false
        });
        
        wx.hideLoading();
        wx.showToast({
          title: '录音成功',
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
  },
  
  initAudioManager() {
    const audioManager = wx.createInnerAudioContext();
    audioManager.onError((err) => {
      console.error('音频播放失败:', err);
    });
    this.setData({ audioManager });
  },
  
  toggleVoiceRecord() {
    const { isRecording, recorderManager } = this.data;
    
    if (isRecording) {
      recorderManager.stop();
      this.setData({ isRecording: false });
      wx.showToast({ title: '录音已结束', icon: 'none' });
    } else {
      wx.getSetting({ 
        success: (res) => {
          if (!res.authSetting['scope.record']) {
            wx.authorize({ 
              scope: 'scope.record',
              success: () => {
                this.startRecording();
              },
              fail: () => {
                wx.showModal({
                  title: '录音权限',
                  content: '需要录音权限才能使用语音输入功能',
                  showCancel: false
                });
              }
            });
          } else {
            this.startRecording();
          }
        }
      });
    }
  },
  
  startRecording() {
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
  
  playVoice(e) {
    const index = e.currentTarget.dataset.index;
    const file = this.data.uploadedFiles[index];
    
    if (file.type === 'voice') {
      const { audioManager } = this.data;
      audioManager.src = file.url;
      audioManager.play();
    }
  },
  
  chooseMedia() {
    const remainingCount = 9 - this.data.uploadedFiles.length;
    if (remainingCount <= 0) {
      wx.showToast({ title: '最多上传9个文件', icon: 'none' });
      return;
    }

    wx.showActionSheet({
      itemList: ['拍照', '从相册选择'],
      success: (res) => {
        if (res.tapIndex === 0) {
          this.takePhoto();
        } else if (res.tapIndex === 1) {
          this.selectFromAlbum(remainingCount);
        }
      }
    });
  },
  
  async takePhoto() {
    const that = this;
    
    if (wx.chooseMedia) {
      wx.chooseMedia({
        count: 1,
        mediaType: ['image', 'video'],
        sourceType: ['camera'],
        sizeType: ['compressed'],
        camera: 'back',
        success: async (res) => {
          try {
            const tempFile = res.tempFiles[0];
            await that.uploadMediaFile(tempFile.tempFilePath, tempFile.type, 'camera');
          } catch (error) {
            console.error('处理拍照文件失败:', error);
            wx.showToast({ title: '处理图片失败', icon: 'none' });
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
              wx.showToast({ title: '拍照失败', icon: 'none' });
            }
          }
        }
      });
    } else {
      wx.showToast({ title: '当前版本不支持拍照', icon: 'none' });
    }
  },
  
  async selectFromAlbum(count) {
    wx.chooseMedia({
      count: count,
      mediaType: ['image', 'video'],
      sourceType: ['album'],
      sizeType: ['compressed'],
      success: async (res) => {
        for (const file of res.tempFiles) {
          await this.uploadMediaFile(file.tempFilePath, file.type, 'album');
        }
      },
      fail: (err) => {
        if (err.errMsg && !err.errMsg.includes('cancel')) {
          wx.showToast({ title: '选择文件失败', icon: 'none' });
        }
      }
    });
  },
  
  async uploadMediaFile(filePath, type, sourceType) {
    wx.showLoading({ title: '上传中...' });
    try {
      const result = await feedbackApi.uploadFile(filePath, type, sourceType);
      console.log('=== 上传结果详情 ===');
      console.log('原始返回:', result);
      console.log('result类型:', typeof result);
      
      // 处理不同的数据结构
      let fileUrl = null;
      let thumbnailUrl = null;
      let fileType = type || 'image';
      let tips = '上传成功';
      
      // 检查上传是否成功
      if (result && typeof result === 'object') {
        // 检查是否有错误
        if (result.success === false || result.error || result.code === 500) {
          throw new Error(result.message || '上传失败');
        }
        
        // 尝试多种数据结构获取文件URL
        if (result.file_url) {
          fileUrl = result.file_url;
        } else if (result.data && result.data.url) {
          fileUrl = result.data.url;
        } else if (result.url) {
          fileUrl = result.url;
        }
        
        // 获取缩略图URL（仅视频）
        if (result.thumbnail_url) {
          thumbnailUrl = result.thumbnail_url;
        } else if (result.data && result.data.thumbnail_url) {
          thumbnailUrl = result.data.thumbnail_url;
        } else if (result.data && result.data.thumbnail) {
          thumbnailUrl = result.data.thumbnail;
        }
        
        // 获取文件类型
        if (result.type) {
          fileType = result.type;
        } else if (result.data && result.data.type) {
          fileType = result.data.type;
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
      console.log('文件类型:', fileType);
      
      const newFile = {
        url: fileUrl,
        type: fileType,
        thumbnailUrl: thumbnailUrl,
        sourceType: sourceType,
        filePath: filePath // 保存原始本地路径，用于显示预览
      };
      
      this.setData({
        uploadedFiles: [...this.data.uploadedFiles, newFile]
      });
      
      console.log('当前已上传文件列表:', this.data.uploadedFiles);
      
      wx.showToast({ 
        title: tips || '上传成功', 
        icon: 'success',
        duration: 1500
      });
    } catch (error) {
      console.error('=== 上传失败详情 ===');
      console.error('错误对象:', error);
      console.error('错误信息:', error.message);
      
      // 如果上传失败，尝试使用本地文件路径展示
      try {
        const newFile = {
          url: filePath,
          type: type || 'image',
          thumbnailUrl: null,
          sourceType: sourceType,
          isLocal: true // 标记为本地文件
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
  
  deleteFile(e) {
    const index = e.currentTarget.dataset.index;
    const uploadedFiles = [...this.data.uploadedFiles];
    uploadedFiles.splice(index, 1);
    this.setData({ uploadedFiles });
  },
  
  onVideoError(e) {
    const index = e.currentTarget.dataset.index;
    console.error('视频播放失败:', e.detail);
    
    wx.showModal({
      title: '视频播放失败',
      content: '该视频无法播放，请尝试重新上传或选择其他视频',
      showCancel: false
    });
  },
  
  async submitReport() {
    wx.showLoading({ title: '提交中...' });
    
    try {
      console.log('=== 准备提交的媒体文件 ===');
      console.log('uploadedFiles:', JSON.stringify(this.data.uploadedFiles, null, 2));
      
      const mediaFiles = this.data.uploadedFiles.map(file => ({
        media_type: file.type || 'image',
        file_url: file.url,
        file_size: file.size || 0,
        thumbnail_url: file.thumbnailUrl || null
      }));
      
      console.log('=== 转换后的媒体文件 ===');
      console.log('mediaFiles:', JSON.stringify(mediaFiles, null, 2));
      
      let feedbackData;
      if (this.data.isEditMode) {
        feedbackData = {
          description: this.data.description,
          media_files: mediaFiles
        };
      } else {
        const mappedType = this.getMappedCategory(this.data.eventCategory);
        
        feedbackData = {
          type: mappedType,
          main_category: this.data.eventCategory,
          title: this.data.description.substring(0, 20) + (this.data.description.length > 20 ? '...' : ''),
          description: this.data.description,
          location: {
            address: null,
            room: this.data.contactInfo || null
          },
          contact: {
            contact_name: '',
            contact_phone: this.data.phone || ''
          },
          media_files: mediaFiles,
          household_number: this.data.contactInfo || null
        };
      }
      
      console.log('========== 提交数据详情 ==========');
      console.log('完整数据:', JSON.stringify(feedbackData, null, 2));
      console.log('===================================');
      
      let result;
      if (this.data.isEditMode) {
        if (this.data.isResubmit) {
          await feedbackApi.updateStatus(this.ticketId, 'processing');
          const mediaUrls = feedbackData.media_files.map(file => file.file_url);
          result = await staffApi.completeOrder(this.ticketId, feedbackData.description, mediaUrls);
        } else {
          const mediaUrls = feedbackData.media_files.map(file => file.file_url);
          result = await staffApi.completeOrder(this.ticketId, feedbackData.description, mediaUrls);
        }
      } else {
        result = await feedbackApi.createFeedback(feedbackData);
      }
      
      console.log('提交结果:', result);
      
      if (result._warning === 'backend_serialization_error') {
        wx.showToast({ 
          title: '提交成功', 
          icon: 'success',
          duration: 2000
        });
      } else {
        wx.showToast({ title: '提交成功', icon: 'success' });
      }
      
      if (this.data.isEditMode) {
        setTimeout(() => {
          wx.navigateBack();
        }, 1500);
      } else {
        this.resetForm();
        
        setTimeout(() => {
          wx.switchTab({ url: '/pages/index/index' });
        }, 1500);
      }
      
    } catch (error) {
      console.error('提交失败:', error);
      
      let errorMsg = '提交失败，请重试';
      if (error.message) {
        errorMsg = error.message;
      }
      
      wx.showModal({
        title: '提交失败',
        content: errorMsg,
        showCancel: false
      });
    } finally {
      wx.hideLoading();
    }
  },
  
  resetForm() {
    this.setData({
      eventCategory: 'other',
      description: '',
      contactInfo: '',
      uploadedFiles: []
    });
  },
  
  goBack() {
    wx.redirectTo({ url: '/pages/index/index' });
  },
  
  goHome() {
    wx.redirectTo({ url: '/pages/index/index' });
  }
});
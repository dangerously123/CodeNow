const { homeApi, feedbackApi, userApi, authApi, managerApi } = require('../../utils/api');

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
      { value: 'water', label: '水管维修', icon: '💧', description: '水龙头、水管、热水器等' },
      { value: 'electricity', label: '电路维修', icon: '⚡', description: '电路故障、灯具维修等' },
      { value: 'internet', label: '网络维修', icon: '📶', description: '宽带、Wi-Fi等' },
      { value: 'gas', label: '燃气维修', icon: '🔥', description: '燃气管道、热水器等' },
      { value: 'appliance', label: '家电维修', icon: '🔧', description: '空调、洗衣机等' },
      { value: 'repair', label: '综合维修', icon: '🛠️', description: '其他维修事项' }
    ],
    eventCategory: 'repair',
    eventTime: '',
    description: '',
    contactInfo: '',
    phone: '',
    isAutoFilled: false,
    uploadedFiles: [],
    isEditMode: false,
    
    repairTime: '',
    entranceInfo: '',
    entranceOptions: [],
    
    categoryMapping: {},
    reverseMapping: {},
    
    showDatePicker: false,
    showTimePicker: false,
    yearList: [],
    monthList: [],
    currentYear: 2026,
    currentMonth: 0,
    days: [],
    selectedDate: '',
    selectedDateForTime: '',
    hours: [],
    minutes: [],
    selectedHour: '09',
    selectedMinute: '00',
    
    // 语音相关字段
    isRecording: false,
    recorderManager: null,
    recordingFile: null,
    audioManager: null
  },
  
  async onLoad(options) {
    console.log('物业维修页面加载', options);
    this.checkLoginStatus();
    this.refreshTime();
    await this.getUserInfo();
    this.initRepairTime();
    await this.loadEntranceOptions();
    this.initRecorderManager();
    this.initAudioManager();
  },
  
  async loadEntranceOptions() {
    try {
      const res = await managerApi.getEntranceList();
      const options = res
        .filter(e => !e.is_deleted)
        .sort((a, b) => (a.sort_order || 0) - (b.sort_order || 0))
        .map(e => ({
          value: e.code,
          label: e.name
        }));
      this.setData({ entranceOptions: options });
    } catch (error) {
      console.error('加载入口选项失败:', error);
      // 使用默认选项
      this.setData({
        entranceOptions: [
          { value: 'east_gate', label: '东门' },
          { value: 'west_gate', label: '西门' },
          { value: 'south_gate', label: '南门' },
          { value: 'north_gate', label: '北门' },
          { value: 'unit_1', label: '1单元门' },
          { value: 'unit_2', label: '2单元门' },
          { value: 'unit_3', label: '3单元门' },
          { value: 'other_entrance', label: '其他入口' }
        ]
      });
    }
  },
  
  initRepairTime() {
    const now = new Date();
    const year = now.getFullYear();
    const month = String(now.getMonth() + 1).padStart(2, '0');
    const day = String(now.getDate()).padStart(2, '0');
    const hours = String(now.getHours()).padStart(2, '0');
    const minutes = String(now.getMinutes()).padStart(2, '0');
    const repairTime = `${year}-${month}-${day} ${hours}:${minutes}`;
    this.setData({ repairTime });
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
    try {
      const localUserInfo = wx.getStorageSync('userInfo');
      if (localUserInfo) {
        const phone = localUserInfo.phone || localUserInfo.contact_phone || localUserInfo.mobile;
        if (phone) {
          this.setData({
            phone: phone,
            isAutoFilled: true
          });
          return;
        }
      }
      
      const savedPhone = wx.getStorageSync('lastUsedPhone');
      if (savedPhone) {
        this.setData({
          phone: savedPhone,
          isAutoFilled: true
        });
        return;
      }
      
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
      const localUserInfo = wx.getStorageSync('userInfo');
      if (localUserInfo) {
        const result = await userApi.updateUserInfo({ phone });
        const updatedUserInfo = { ...localUserInfo, phone };
        wx.setStorageSync('userInfo', updatedUserInfo);
      }
    } catch (error) {
      console.error('保存电话号码失败:', error);
    }
  },
  
  bindRepairTimeChange(e) {
    this.setData({ repairTime: e.detail.value });
  },
  
  showTimePicker() {
    this.setData({ showDatePicker: true });
    this.generateCalendar();
  },
  
  generateCalendar() {
    const now = new Date();
    const currentYear = now.getFullYear();
    const currentMonth = now.getMonth();
    const currentDay = now.getDate();
    
    const selectedDate = this.data.repairTime?.split(' ')[0] || '';
    let selectedYear = currentYear;
    let selectedMonth = currentMonth;
    if (selectedDate) {
      const parts = selectedDate.split('-');
      selectedYear = parseInt(parts[0]);
      selectedMonth = parseInt(parts[1]) - 1;
    }
    
    const yearList = [];
    for (let y = currentYear; y <= currentYear + 1; y++) {
      yearList.push(y);
    }
    
    const monthList = [];
    for (let m = 1; m <= 12; m++) {
      monthList.push({ value: m - 1, label: `${m}月` });
    }
    
    const firstDay = new Date(selectedYear, selectedMonth, 1).getDay();
    const daysInMonth = new Date(selectedYear, selectedMonth + 1, 0).getDate();
    
    const days = [];
    for (let i = 0; i < firstDay; i++) {
      days.push({ day: 0, disabled: true, isToday: false, isSelected: false });
    }
    
    for (let d = 1; d <= daysInMonth; d++) {
      const dateStr = `${selectedYear}-${String(selectedMonth + 1).padStart(2, '0')}-${String(d).padStart(2, '0')}`;
      const isToday = selectedYear === currentYear && selectedMonth === currentMonth && d === currentDay;
      const isSelected = selectedDate === dateStr;
      const isPast = new Date(selectedYear, selectedMonth, d) < new Date(currentYear, currentMonth, currentDay);
      
      days.push({
        day: d,
        disabled: isPast,
        isToday: isToday,
        isSelected: isSelected,
        dateStr: dateStr
      });
    }
    
    this.setData({
      yearList,
      monthList,
      currentYear: selectedYear,
      currentMonth: selectedMonth,
      days,
      maxDateStr: `${currentYear + 1}-${String(currentMonth + 1).padStart(2, '0')}-${String(currentDay).padStart(2, '0')}`
    });
  },
  
  prevMonth() {
    let month = this.data.currentMonth - 1;
    let year = this.data.currentYear;
    
    if (month < 0) {
      month = 11;
      year -= 1;
    }
    
    this.setData({ currentYear: year, currentMonth: month });
    this.generateCalendar();
  },
  
  nextMonth() {
    let month = this.data.currentMonth + 1;
    let year = this.data.currentYear;
    
    if (month > 11) {
      month = 0;
      year += 1;
    }
    
    const now = new Date();
    const maxYear = now.getFullYear() + 1;
    const maxMonth = now.getMonth();
    
    if (year > maxYear || (year === maxYear && month > maxMonth)) {
      return;
    }
    
    this.setData({ currentYear: year, currentMonth: month });
    this.generateCalendar();
  },
  
  selectDate(e) {
    const day = e.currentTarget.dataset.day;
    if (day === 0) return;
    
    const dateStr = e.currentTarget.dataset.date;
    const dateObj = new Date(this.data.currentYear, this.data.currentMonth, day);
    const now = new Date();
    now.setHours(0, 0, 0, 0);
    
    if (dateObj < now) {
      wx.showToast({ title: '不能选择过去的日期', icon: 'none' });
      return;
    }
    
    this.setData({
      selectedDate: dateStr,
      showDatePicker: false
    });
    
    this.showTimeSelector(dateStr);
  },
  
  showTimeSelector(selectedDate) {
    const now = new Date();
    const today = `${now.getFullYear()}-${String(now.getMonth() + 1).padStart(2, '0')}-${String(now.getDate()).padStart(2, '0')}`;
    
    let startHour = 0;
    let startMinute = 0;
    if (selectedDate === today) {
      startHour = now.getHours();
      startMinute = Math.ceil(now.getMinutes() / 30) * 30;
      if (startMinute >= 60) {
        startHour += 1;
        startMinute = 0;
      }
    }
    
    const hours = [];
    for (let h = startHour; h < 24; h++) {
      hours.push(String(h).padStart(2, '0'));
    }
    
    const minutes = ['00', '30'];
    
    if (hours.length === 0) {
      hours.push('09');
    }
    
    this.setData({
      showTimePicker: true,
      selectedDateForTime: selectedDate,
      hours,
      minutes,
      selectedHour: hours[0] || '09',
      selectedMinute: minutes[0] || '00'
    });
  },
  
  selectHour(e) {
    this.setData({ selectedHour: e.currentTarget.dataset.hour });
  },
  
  selectMinute(e) {
    this.setData({ selectedMinute: e.currentTarget.dataset.minute });
  },
  
  confirmTime() {
    const repairTime = `${this.data.selectedDateForTime} ${this.data.selectedHour}:${this.data.selectedMinute}`;
    this.setData({
      repairTime,
      showTimePicker: false
    });
    wx.showToast({ title: '时间选择成功', icon: 'success' });
  },
  
  cancelTimePicker() {
    this.setData({ showTimePicker: false });
  },
  
  cancelDatePicker() {
    this.setData({ showDatePicker: false });
  },
  
  selectEntrance(e) {
    const entrance = e.currentTarget.dataset.value;
    this.setData({ entranceInfo: entrance });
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
    const that = this;
    
    if (wx.chooseMedia) {
      wx.chooseMedia({
        count: count,
        mediaType: ['image', 'video'],
        sourceType: ['album'],
        sizeType: ['compressed'],
        success: async (res) => {
          try {
            for (const file of res.tempFiles) {
              await that.uploadMediaFile(file.tempFilePath, file.type, 'album');
            }
          } catch (error) {
            console.error('处理相册文件失败:', error);
            wx.showToast({ title: '处理图片失败', icon: 'none' });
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
      wx.showToast({ title: '当前版本不支持选择图片', icon: 'none' });
    }
  },
  
  async uploadMediaFile(filePath, type, sourceType) {
    wx.showLoading({ title: '上传中...' });
    try {
      const result = await feedbackApi.uploadFile(filePath, type, sourceType);
      console.log('=== 上传结果详情 ===');
      console.log('原始返回:', result);
      
      // 处理不同的数据结构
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
      
      let fileType = type || 'image';
      if (result.type) {
        fileType = result.type;
      } else if (result.data && result.data.type) {
        fileType = result.data.type;
      }
      
      const durationStr = fileType === 'video' ? String(result.duration || 0) : (fileType === 'voice' ? ((result.duration || 0) / 1000).toFixed(1) : '');
      
      const newFile = {
        url: fileUrl,
        type: fileType,
        thumbnailUrl: thumbnailUrl,
        sourceType: sourceType,
        filePath: filePath,
        duration: result.duration || 0,
        durationStr: durationStr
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
        const durationStr = type === 'video' ? '0' : (type === 'voice' ? '0.0' : '');
        const newFile = {
          url: filePath,
          type: type || 'image',
          thumbnailUrl: null,
          sourceType: sourceType,
          filePath: filePath,
          isLocal: true,
          duration: 0,
          durationStr: durationStr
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
  
  initRecorderManager() {
    if (!wx.getRecorderManager) {
      return;
    }
    const recorderManager = wx.getRecorderManager();
    
    recorderManager.onStart(() => {
      console.log('录音开始');
    });
    
    recorderManager.onStop((res) => {
      const tempFilePath = res.tempFilePath;
      const voiceFile = {
        url: tempFilePath,
        filePath: tempFilePath,
        type: 'voice',
        duration: res.duration,
        durationStr: (res.duration / 1000).toFixed(1),
        isNew: true
      };
      
      this.setData({
        uploadedFiles: [...this.data.uploadedFiles, voiceFile],
        isRecording: false
      });
      
      wx.showLoading({ title: '正在识别语音...' });
      setTimeout(() => {
        wx.hideLoading();
        wx.showToast({
          title: '语音录制成功',
          icon: 'success',
          duration: 1500
        });
      }, 1000);
    });
    
    recorderManager.onError((err) => {
      console.error('录音失败:', err);
      this.setData({ isRecording: false });
      wx.showToast({ title: '录音失败，请重试', icon: 'none' });
    });
    
    this.setData({ recorderManager });
  },

  initAudioManager() {
    const audioManager = wx.createInnerAudioContext();
    audioManager.onError((err) => {
      console.error('音频播放失败:', err);
      wx.showToast({ title: '音频播放失败', icon: 'none' });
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
    }, 60000);
  },
  
  playVoice(e) {
    const index = e.currentTarget.dataset.index;
    const file = this.data.uploadedFiles[index];
    
    if (file.type === 'voice') {
      const { audioManager } = this.data;
      audioManager.stop();
      audioManager.src = file.url;
      audioManager.play();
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

  previewVideo(e) {
    const videoUrl = e.currentTarget.dataset.url;
    wx.playVideo({
      src: videoUrl,
      showCenterPlayBtn: true,
      controls: true
    });
  },
  
  async submitReport() {
    if (!this.data.description.trim()) {
      wx.showToast({ title: '请填写问题描述', icon: 'none' });
      return;
    }
    if (!this.data.phone.trim()) {
      wx.showToast({ title: '请填写联系电话', icon: 'none' });
      return;
    }
    if (!this.data.contactInfo.trim()) {
      wx.showToast({ title: '请填写房号信息', icon: 'none' });
      return;
    }
    if (!this.data.repairTime) {
      wx.showToast({ title: '请选择预约维修时间', icon: 'none' });
      return;
    }
    if (!this.data.entranceInfo) {
      wx.showToast({ title: '请选择入口信息', icon: 'none' });
      return;
    }
    
    wx.showLoading({ title: '提交中...' });
    
    try {
      const mediaFiles = this.data.uploadedFiles.map(file => ({
        media_type: file.type || 'image',
        file_url: file.url,
        file_size: file.size || 0,
        thumbnail_url: file.thumbnailUrl || file.url
      }));
      
      const feedbackData = {
        type: this.data.eventCategory,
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
        room_number: this.data.contactInfo || null,
        household_number: this.data.contactInfo || null,
        repair_time: this.data.repairTime,
        entrance_info: this.data.entranceInfo,
        is_maintenance: true
    };
      
      console.log('提交物业维修工单:', feedbackData);
      
      const result = await feedbackApi.createMaintenance(feedbackData);
      
      wx.hideLoading();
      wx.showToast({ title: '提交成功', icon: 'success' });
      
      setTimeout(() => {
        wx.switchTab({ url: '/pages/index/index' });
      }, 1500);
      
    } catch (error) {
      wx.hideLoading();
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
    }
  },
  
  goBack() {
    wx.redirectTo({ url: '/pages/index/index' });
  },
  
  goHome() {
    wx.redirectTo({ url: '/pages/index/index' });
  }
});
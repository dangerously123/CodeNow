// 引入 API
const { venueApi } = require('../../../utils/api');

Page({
  data: {
    venueType: 'pingpong', // 默认场馆类型
    venueTypeIndex: 0, // 默认选中第一个
    venueTypes: [
      { value: 'pingpong', label: '乒乓球场' },
      { value: 'badminton', label: '羽毛球场' },
      { value: 'barber', label: '理发店' }
    ],
    selectedVenueLabel: '乒乓球场', // 默认标签
    timeConfig: {
      closed_today: false,
      open_time: '09:00',
      close_time: '21:00',
      time_slots: []
    },
    isEditing: false
  },

  onLoad(options) {
    // 获取场馆类型
    const venueType = options.type || wx.getStorageSync('venueType') || 'pingpong';
    this.setData({ venueType });
    wx.setStorageSync('venueType', venueType);
    
    this.loadTimeConfig();
  },

  onShow() {
    this.loadTimeConfig();
  },

  // 加载时间配置
  async loadTimeConfig() {
    try {
      // 优先从本地存储获取数据
      const storedTimeConfig = wx.getStorageSync('timeConfig');
      if (storedTimeConfig) {
        console.log('使用本地存储数据:', storedTimeConfig);
        this.setData({ timeConfig: storedTimeConfig });
      } else {
        // 尝试调用API获取时间配置
        try {
          const response = await venueApi.getTimeConfig();
          
          if (response) {
            this.setData({ timeConfig: response });
            // 保存到本地存储
            wx.setStorageSync('timeConfig', response);
          }
        } catch (apiError) {
          console.error('API调用失败，使用默认数据:', apiError);
          // 使用默认数据
          const defaultTimeConfig = {
            closed_today: false,
            open_time: '09:00',
            close_time: '21:00',
            time_slots: this.generateTimeSlots('09:00', '21:00')
          };
          
          this.setData({ timeConfig: defaultTimeConfig });
          // 保存到本地存储
          wx.setStorageSync('timeConfig', defaultTimeConfig);
        }
      }
    } catch (error) {
      console.error('加载时间配置失败:', error);
      wx.showToast({
        title: '加载失败，请重试',
        icon: 'none'
      });
    }
  },

  // 生成时间段
  generateTimeSlots(startTime, endTime) {
    const slots = [];
    const start = this.timeToMinutes(startTime);
    const end = this.timeToMinutes(endTime);
    
    for (let i = start; i < end; i += 60) {
      const slotStart = this.minutesToTime(i);
      const slotEnd = this.minutesToTime(i + 60);
      slots.push({
        id: i,
        start: slotStart,
        end: slotEnd,
        available: true
      });
    }
    
    return slots;
  },

  // 时间转分钟
  timeToMinutes(time) {
    const [hours, minutes] = time.split(':').map(Number);
    return hours * 60 + minutes;
  },

  // 分钟转时间
  minutesToTime(minutes) {
    const hours = Math.floor(minutes / 60);
    const mins = minutes % 60;
    return `${hours.toString().padStart(2, '0')}:${mins.toString().padStart(2, '0')}`;
  },

  // 切换编辑模式
  toggleEdit() {
    this.setData({ isEditing: !this.data.isEditing });
  },

  // 保存时间配置
  async saveTimeConfig() {
    try {
      const { timeConfig, venueType } = this.data;

      wx.showLoading({ title: '保存中...' });

      // 重新生成时间段
      const updatedTimeConfig = {
        ...timeConfig,
        time_slots: this.generateTimeSlots(timeConfig.open_time, timeConfig.close_time)
      };

      // 尝试调用API保存时间配置
      try {
        const response = await venueApi.updateTimeConfig(updatedTimeConfig);

        if (response) {
          wx.showToast({ title: '保存成功', icon: 'success' });
          this.setData({
            isEditing: false,
            timeConfig: response
          });
          
          // 保存到本地存储，确保数据持久化
          wx.setStorageSync('timeConfig', response);
        }
      } catch (apiError) {
        console.error('API调用失败，使用本地状态更新:', apiError);
        // 即使API调用失败，也更新本地状态
        this.setData({
          isEditing: false,
          timeConfig: updatedTimeConfig
        });
        
        // 保存到本地存储，确保数据持久化
        wx.setStorageSync('timeConfig', updatedTimeConfig);
        
        wx.showToast({ 
          title: '保存成功（网络异常，数据已本地保存）', 
          icon: 'success'
        });
      }
    } catch (error) {
      console.error('保存时间配置失败:', error);
      wx.showToast({
        title: '保存失败，请重试',
        icon: 'none'
      });
    } finally {
      wx.hideLoading();
    }
  },

  // 表单输入处理
  onInputChange(e) {
    const { field } = e.currentTarget.dataset;
    const { value } = e.detail;
    
    this.setData({
      [`timeConfig.${field}`]: value
    });
  },

  // 开关处理
  onSwitchChange(e) {
    const { field } = e.currentTarget.dataset;
    const { value } = e.detail;
    
    this.setData({
      [`timeConfig.${field}`]: value
    });
  },

  // 切换场馆类型
  onChangeVenueType(e) {
    const index = e.detail.value;
    const selectedType = this.data.venueTypes[index];
    this.setData({
      venueTypeIndex: index,
      venueType: selectedType.value,
      selectedVenueLabel: selectedType.label
    });
    wx.setStorageSync('venueType', selectedType.value);
    this.loadTimeConfig();
  },

  // 跳转到场馆管理
  goToVenue() {
    wx.navigateTo({
      url: '/pages/venue-staff/venue/index'
    });
  },

  // 跳转到预约管理
  goToReservation() {
    wx.navigateTo({
      url: '/pages/venue-staff/reservation/index'
    });
  },

  // 跳转到个人中心
  goToProfile() {
    wx.navigateTo({
      url: '/pages/venue-staff/profile/index'
    });
  },

  // 返回上一页
  goBack() {
    wx.navigateBack();
  }
});
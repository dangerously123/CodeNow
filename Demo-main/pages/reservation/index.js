// 引入 API
const { reservationApi } = require('../../utils/api');

Page({
  data: {
    // 服务类型
    selectedService: 'pingpong',
    serviceNames: {
      pingpong: '乒乓球场',
      badminton: '羽毛球场',
      barber: '理发店'
    },
    // 日期
    selectedDate: '',
    // 时间选择弹窗
    timePickerVisible: false,
    // 场馆列表
    venueList: [],
    // 场馆配置信息
    venueConfigs: {},
    // 时间间隔配置
    timeIntervals: {},
    // 服务时间范围
    serviceHours: {},
    // 时间段列表
    timeSlots: [],
    // 已选择的时间段
    selectedTimeSlots: [],
    // 已占用的时间段
    occupiedTimeSlots: [],
    // 加载状态
    loading: false,
    // 日历可见状态
    calendarVisible: false
  },

  onLoad() {
    // 设置默认日期为今天
    const today = new Date();
    today.setHours(0, 0, 0, 0);
    const year = today.getFullYear();
    const month = (today.getMonth() + 1).toString().padStart(2, '0');
    const day = today.getDate().toString().padStart(2, '0');
    const todayString = `${year}-${month}-${day}`;
    
    // 从本地存储恢复服务类型和日期选择
    const savedService = wx.getStorageSync('selectedService') || 'pingpong';
    let savedDate = wx.getStorageSync('selectedDate');
    
    // 如果保存的日期是过去的日期，使用今天的日期
    if (savedDate) {
      const savedDateObj = new Date(savedDate);
      savedDateObj.setHours(0, 0, 0, 0);
      if (savedDateObj < today) {
        savedDate = todayString;
      }
    } else {
      savedDate = todayString;
    }
    
    // 清除之前选择的时间段（重新打开页面时清除）
    wx.removeStorageSync('selectedTimeSlots');
    
    this.setData({
      selectedDate: savedDate,
      selectedService: savedService,
      selectedTimeSlots: []  // 重新打开页面时清空时间段选择
    });
    
    // 加载场馆配置信息
    this.loadVenueConfigs();
    
    console.log('页面加载，时间段已清空');
  },

  onShow() {
    console.log('预约服务页面显示');
    // 页面显示时重新加载场馆配置信息
    this.loadVenueConfigs();
  },

  // 加载场馆配置信息
  async loadVenueConfigs() {
    try {
      wx.showLoading({ title: '加载场馆信息...' });
      
      try {
        const service = this.data.selectedService || 'pingpong';
        const timeConfigResponse = await this.callApi('get', '/venue/time-config', { venue_type: service }, false);
        console.log('获取到的场馆时间配置:', timeConfigResponse);
        this.setData({ timeConfig: timeConfigResponse });
      } catch (timeConfigError) {
        console.error('加载场馆时间配置失败:', timeConfigError);
        this.setData({
          timeConfig: {
            closed_today: false,
            open_time: '09:00',
            close_time: '21:00'
          }
        });
      }
      
      await this.loadVenueList();
      this.generateTimeSlots();
      
    } catch (error) {
      console.error('加载场馆配置失败:', error);
      this.generateTimeSlots();
    } finally {
      wx.hideLoading();
    }
  },
  
  // 加载场馆列表
  async loadVenueList() {
    try {
      const response = await this.callApi('get', '/venue/list', null, false);
      console.log('获取到的场馆列表:', response);
      
      const venueIcons = {
        'pingpong': '🏓',
        'badminton': '🏸',
        'barber': '💈',
        'basketball': '🏀',
        'football': '⚽',
        'swimming': '🏊',
        'gym': '💪'
      };
      
      const venueList = response.map(venue => ({
        venue_type: venue.venue_type,
        name: venue.name,
        icon: venueIcons[venue.venue_type] || '🏛️'
      }));
      
      const venueConfigs = {};
      const timeIntervals = {};
      const serviceHours = {};
      const serviceNames = {};
      
      response.forEach(venue => {
        venueConfigs[venue.venue_type] = venue;
        timeIntervals[venue.venue_type] = venue.time_slot_interval || 60;
        serviceHours[venue.venue_type] = {
          start: this.parseTimeToFloat(venue.open_time_mon || '09:00'),
          end: this.parseTimeToFloat(venue.close_time_mon || '21:00')
        };
        serviceNames[venue.venue_type] = venue.name;
      });
      
      this.setData({
        venueList,
        venueConfigs,
        timeIntervals,
        serviceHours,
        serviceNames
      });
      
      // 如果当前选中的服务类型不存在于新列表中，选择第一个
      if (venueList.length > 0 && !venueList.some(v => v.venue_type === this.data.selectedService)) {
        this.setData({ selectedService: venueList[0].venue_type });
        wx.setStorageSync('selectedService', venueList[0].venue_type);
      }
    } catch (error) {
      console.error('加载场馆列表失败:', error);
      // 使用默认场馆列表
      this.setDefaultVenues();
    }
  },
  
  // 设置默认场馆列表
  setDefaultVenues() {
    const venueList = [
      { venue_type: 'pingpong', name: '乒乓球场', icon: '🏓' },
      { venue_type: 'badminton', name: '羽毛球场', icon: '🏸' },
      { venue_type: 'barber', name: '理发店', icon: '💈' }
    ];
    
    const venueConfigs = {};
    const timeIntervals = {};
    const serviceHours = {};
    const serviceNames = {};
    
    venueList.forEach(venue => {
      venueConfigs[venue.venue_type] = { venue_type: venue.venue_type, name: venue.name };
      timeIntervals[venue.venue_type] = venue.venue_type === 'barber' ? 30 : 60;
      serviceHours[venue.venue_type] = { start: 9.0, end: 21.0 };
      serviceNames[venue.venue_type] = venue.name;
    });
    
    this.setData({
      venueList,
      venueConfigs,
      timeIntervals,
      serviceHours,
      serviceNames
    });
  },
  
  // 将时间字符串转换为浮点数
  parseTimeToFloat(timeStr) {
    const parts = timeStr.split(':');
    return parseFloat(parts[0]) + parseFloat(parts[1]) / 60;
  },

  // 返回上一页
  goBack() {
    wx.navigateBack();
  },

  // 选择服务类型
  async selectService(e) {
    const service = e.currentTarget.dataset.service;
    
    wx.setStorageSync('selectedService', service);
    wx.setStorageSync('selectedTimeSlots', []);
    
    this.setData({
      selectedService: service,
      selectedTimeSlots: []
    });
    
    try {
      const timeConfigResponse = await this.callApi('get', '/venue/time-config', { venue_type: service }, false);
      this.setData({ timeConfig: timeConfigResponse });
    } catch (error) {
      console.error('更新时间配置失败:', error);
    }
    
    this.generateTimeSlots();
    console.log('选择服务类型:', service);
  },

  // 打开日历
  openCalendar() {
    this.setData({
      calendarVisible: true
    });
  },

  // 关闭日历
  closeCalendar() {
    this.setData({
      calendarVisible: false
    });
  },

  // 日历确认选择
  handleCalendarConfirm(e) {
    const newDate = e.detail.date;
    
    wx.setStorageSync('selectedDate', newDate);
    wx.setStorageSync('selectedTimeSlots', []);
    
    this.setData({
      selectedDate: newDate,
      selectedTimeSlots: [],
      calendarVisible: false
    });
    
    this.generateTimeSlots();
  },

  // 打开时间选择弹窗
  async openTimePicker() {
    await this.generateTimeSlots();
    this.setData({ timePickerVisible: true });
    console.log('打开时间选择弹窗，当前时间槽数量:', this.data.timeSlots.length);
    console.log('当前已选择的时间段:', this.data.selectedTimeSlots);
    
    this.timeUpdateInterval = setInterval(() => {
      this.generateTimeSlots();
    }, 2000);
  },

  // 关闭时间选择弹窗
  closeTimePicker() {
    // 清除定时器
    if (this.timeUpdateInterval) {
      clearInterval(this.timeUpdateInterval);
      this.timeUpdateInterval = null;
    }
    this.setData({ timePickerVisible: false });
  },

  // 生成时间槽
  async generateTimeSlots() {
    const service = this.data.selectedService;
    const date = this.data.selectedDate;
    const currentSelectedSlots = this.data.selectedTimeSlots || [];
    const timeConfig = this.data.timeConfig || {
      closed_today: false,
      open_time: '09:00',
      close_time: '21:00'
    };
    
    console.log('生成时间槽时，当前已选择的时间段:', currentSelectedSlots);
    console.log('服务类型:', service);
    console.log('日期:', date);
    console.log('时间配置:', timeConfig);
    
    // 检查是否为今天且场馆不开放
    const today = new Date();
    const todayString = `${today.getFullYear()}-${(today.getMonth() + 1).toString().padStart(2, '0')}-${today.getDate().toString().padStart(2, '0')}`;
    
    if (date === todayString && timeConfig.closed_today) {
      console.log('今日场馆不开放');
      this.setData({ timeSlots: [] });
      return;
    }
    
    try {
      // 显示加载状态
      wx.showLoading({ title: '加载时间段...' });
      
      // 调用后端API获取所有时间段及占用状态（无需认证）
      try {
        const response = await this.callApi('get', '/venue/time-slots', {
          venue_type: service,
          date: date
        }, false);
        
        console.log('获取到的时间段:', response);
        
        const timeSlots = response.map(item => {
          const [startTime, endTime] = item.slot.split('-');
          const slotKey = item.slot;
          const isSelected = currentSelectedSlots.includes(slotKey);
          
          return {
            id: slotKey,
            startTime,
            endTime,
            isSelected: isSelected,
            isOccupied: item.is_occupied
          };
        });
        
        console.log('生成的时间槽数量:', timeSlots.length);
        console.log('生成的时间槽:', timeSlots);
        this.setData({ timeSlots });
      } catch (apiError) {
        console.error('API调用失败，使用默认时间段:', apiError);
        this.generateDefaultTimeSlots();
      }
    } catch (error) {
      console.error('生成时间槽失败:', error);
      // 如果API调用失败，使用默认时间段
      this.generateDefaultTimeSlots();
    } finally {
      wx.hideLoading();
    }
  },

  // 生成默认时间槽（当API调用失败时使用）
  generateDefaultTimeSlots() {
    const service = this.data.selectedService;
    const interval = this.data.timeIntervals[service] || 60; // 默认1小时
    const timeConfig = this.data.timeConfig || {
      closed_today: false,
      open_time: '09:00',
      close_time: '21:00'
    };
    const currentSelectedSlots = this.data.selectedTimeSlots || [];
    
    console.log('使用默认时间槽生成');
    console.log('时间配置:', timeConfig);
    
    // 解析开放时间和结束时间
    const [openHour, openMinute] = timeConfig.open_time.split(':').map(Number);
    const [closeHour, closeMinute] = timeConfig.close_time.split(':').map(Number);
    
    const timeSlots = [];
    let currentMinutes = openHour * 60 + openMinute;
    const endMinutes = closeHour * 60 + closeMinute;
    
    while (currentMinutes < endMinutes) {
      const startTime = `${Math.floor(currentMinutes / 60).toString().padStart(2, '0')}:${(currentMinutes % 60).toString().padStart(2, '0')}`;
      
      // 计算结束时间
      const endMinutesSlot = currentMinutes + interval;
      if (endMinutesSlot > endMinutes) {
        break; // 不生成超过结束时间的时间段
      }
      const endTime = `${Math.floor(endMinutesSlot / 60).toString().padStart(2, '0')}:${(endMinutesSlot % 60).toString().padStart(2, '0')}`;
      
      // 检查该时间段是否已被选择
      const slotKey = `${startTime}-${endTime}`;
      const isSelected = currentSelectedSlots.includes(slotKey);
      
      timeSlots.push({
        id: slotKey,
        startTime,
        endTime,
        isSelected: isSelected,
        isOccupied: false
      });
      
      // 更新当前时间
      currentMinutes += interval;
    }
    
    console.log('生成的默认时间槽数量:', timeSlots.length);
    this.setData({ timeSlots });
  },

  // 选择时间段
  selectTimeSlot(e) {
    const slotId = e.currentTarget.dataset.slotId;
    const slot = this.data.timeSlots.find(s => s.id === slotId);
    
    if (!slot) {
      console.error('找不到对应的时间槽:', slotId);
      return;
    }
    
    if (slot.isOccupied) {
      wx.showToast({
        title: '该时间段已被占用',
        icon: 'none'
      });
      return;
    }
    
    let selectedTimeSlots = [...this.data.selectedTimeSlots];
    const slotKey = `${slot.startTime}-${slot.endTime}`;
    
    if (selectedTimeSlots.includes(slotKey)) {
      selectedTimeSlots = selectedTimeSlots.filter(key => key !== slotKey);
    } else {
      selectedTimeSlots.push(slotKey);
    }
    
    const updatedTimeSlots = this.data.timeSlots.map(s => ({
      ...s,
      isSelected: `${s.startTime}-${s.endTime}` === slotKey ? !s.isSelected : s.isSelected
    }));
    
    console.log('选择时间段后:', selectedTimeSlots);
    this.setData({ selectedTimeSlots, timeSlots: updatedTimeSlots });
  },
  
  // 快速切换到上一天
  previousDay() {
    const today = new Date();
    today.setHours(0, 0, 0, 0);
    
    const currentDate = new Date(this.data.selectedDate);
    currentDate.setHours(0, 0, 0, 0);
    
    // 不能选择今天之前的日期
    if (currentDate <= today) {
      wx.showToast({
        title: '不能选择过去的日期',
        icon: 'none'
      });
      return;
    }
    
    currentDate.setDate(currentDate.getDate() - 1);
    const year = currentDate.getFullYear();
    const month = (currentDate.getMonth() + 1).toString().padStart(2, '0');
    const day = currentDate.getDate().toString().padStart(2, '0');
    const newDate = `${year}-${month}-${day}`;
    
    // 保存到本地存储
    wx.setStorageSync('selectedDate', newDate);
    wx.setStorageSync('selectedTimeSlots', []);
    
    this.setData({
      selectedDate: newDate,
      selectedTimeSlots: []
    });
    this.generateTimeSlots();
  },

  // 快速切换到下一天
  nextDay() {
    const date = new Date(this.data.selectedDate);
    date.setDate(date.getDate() + 1);
    const year = date.getFullYear();
    const month = (date.getMonth() + 1).toString().padStart(2, '0');
    const day = date.getDate().toString().padStart(2, '0');
    const newDate = `${year}-${month}-${day}`;
    
    // 保存到本地存储
    wx.setStorageSync('selectedDate', newDate);
    wx.setStorageSync('selectedTimeSlots', []);
    
    this.setData({
      selectedDate: newDate,
      selectedTimeSlots: []
    });
    this.generateTimeSlots();
  },

  // 确认时间选择
  confirmTimeSelection() {
    if (this.data.selectedTimeSlots.length === 0) {
      wx.showToast({
        title: '请选择至少一个时间段',
        icon: 'none'
      });
      return;
    }
    
    // 清除定时器
    if (this.timeUpdateInterval) {
      clearInterval(this.timeUpdateInterval);
      this.timeUpdateInterval = null;
    }
    
    // 获取当前选择的时间段
    const currentSelectedSlots = [...this.data.selectedTimeSlots];
    console.log('确认前选择的时间段:', currentSelectedSlots);
    console.log('时间段类型:', typeof currentSelectedSlots[0]);
    
    // 保存选择的时间段到本地存储
    wx.setStorageSync('selectedTimeSlots', currentSelectedSlots);
    
    // 关闭弹窗并更新数据
    this.setData({
      timePickerVisible: false,
      selectedTimeSlots: currentSelectedSlots
    }, () => {
      console.log('确认时间选择，已选择的时间段:', this.data.selectedTimeSlots);
      console.log('更新后时间段类型:', typeof this.data.selectedTimeSlots[0]);
      console.log('更新后时间段长度:', this.data.selectedTimeSlots.length);
      // 显示成功提示
      wx.showToast({
        title: `已选择 ${currentSelectedSlots.length} 个时间段`,
        icon: 'none',
        duration: 1500
      });
    });
  },

  // 提交预约
  async submitReservation() {
    if (!this.data.selectedService) {
      wx.showToast({
        title: '请选择服务类型',
        icon: 'none'
      });
      return;
    }

    if (!this.data.selectedDate) {
      wx.showToast({
        title: '请选择预约日期',
        icon: 'none'
      });
      return;
    }

    if (this.data.selectedTimeSlots.length === 0) {
      wx.showToast({
        title: '请选择预约时间',
        icon: 'none'
      });
      return;
    }

    // 数据一致性校验
    if (!this.validateReservationData()) {
      return;
    }

    // 获取用户信息
    const userInfo = wx.getStorageSync('userInfo') || {};
    const userName = userInfo.nickname || '用户';
    const phone = userInfo.phone || '';

    this.setData({ loading: true });

    // 构建预约数据
    const serviceNames = {
      pingpong: '乒乓球场',
      badminton: '羽毛球场',
      barber: '理发店'
    };

    const venueConfig = this.data.venueConfigs[this.data.selectedService];
    const defaultDuration = venueConfig ? venueConfig.default_duration : 60;
    const serviceDuration = defaultDuration / 60;

    // 批量创建预约
    const reservations = this.data.selectedTimeSlots.map(slot => {
      const [startTime] = slot.split('-');
      return {
        user_name: userName,
        contact_phone: phone,
        service_type: this.data.selectedService,
        service_name: serviceNames[this.data.selectedService],
        reservation_date: this.data.selectedDate,
        reservation_time: startTime,
        service_duration: serviceDuration,
        special_request: ''
      };
    });

    const reservationData = {
      reservations: reservations
    };

    try {
      // 调用API提交预约
      const result = await reservationApi.batchCreate(reservationData);
      wx.showToast({
        title: '预约成功',
        icon: 'success'
      });
      // 清除本地存储的选择
      wx.removeStorageSync('selectedTimeSlots');
      wx.removeStorageSync('selectedService');
      wx.removeStorageSync('selectedDate');
      // 跳转到预约列表页面
      setTimeout(() => {
        wx.navigateBack();
      }, 1500);
    } catch (error) {
      console.error('预约失败:', error);
      // 处理时间冲突错误
      if (error.statusCode === 409) {
        wx.showToast({
          title: '预约失败：所选时间段已被占用',
          icon: 'none',
          duration: 2000
        });
        // 重新加载可预约时间段
        this.generateTimeSlots();
      } else if (error.statusCode === 400) {
        wx.showToast({
          title: '预约失败：数据验证错误',
          icon: 'none',
          duration: 2000
        });
      } else if (error.statusCode === 401) {
        wx.showToast({
          title: '预约失败：请先登录',
          icon: 'none',
          duration: 2000
        });
        // 跳转到登录页面
        setTimeout(() => {
          wx.navigateTo({ url: '/pages/login/login' });
        }, 1000);
      } else {
        wx.showToast({
          title: '预约失败，请重试',
          icon: 'none'
        });
      }
    } finally {
      this.setData({ loading: false });
    }
  },

  // 验证预约数据一致性
  validateReservationData() {
    const { selectedService, selectedDate, selectedTimeSlots, venueConfigs } = this.data;
    
    // 验证场馆配置是否存在
    if (!venueConfigs[selectedService]) {
      wx.showToast({
        title: '场馆配置信息不存在',
        icon: 'none'
      });
      return false;
    }
    
    // 验证日期格式
    if (!/^\d{4}-\d{2}-\d{2}$/.test(selectedDate)) {
      wx.showToast({
        title: '日期格式错误',
        icon: 'none'
      });
      return false;
    }
    
    // 验证时间段格式
    for (const slot of selectedTimeSlots) {
      if (!/^\d{2}:\d{2}-\d{2}:\d{2}$/.test(slot)) {
        wx.showToast({
          title: '时间段格式错误',
          icon: 'none'
        });
        return false;
      }
    }
    
    // 验证时间段数量
    if (selectedTimeSlots.length > 10) {
      wx.showToast({
        title: '一次最多只能预约10个时间段',
        icon: 'none'
      });
      return false;
    }
    
    // 验证预约日期是否在合理范围内
    const selectedDateObj = new Date(selectedDate);
    const today = new Date();
    today.setHours(0, 0, 0, 0);
    
    // 不能预约过去的日期
    if (selectedDateObj < today) {
      wx.showToast({
        title: '不能预约过去的日期',
        icon: 'none'
      });
      return false;
    }
    
    // 不能预约超过30天的日期
    const maxDate = new Date();
    maxDate.setDate(maxDate.getDate() + 30);
    maxDate.setHours(23, 59, 59, 999);
    
    if (selectedDateObj > maxDate) {
      wx.showToast({
        title: '不能预约超过30天的日期',
        icon: 'none'
      });
      return false;
    }
    
    return true;
  },

  // API调用封装
  callApi(method, url, data = null, needAuth = true) {
    return new Promise((resolve, reject) => {
      const token = wx.getStorageSync('access_token');
      
      // 构建URL参数
      const { API_URL } = require('../../env.js');
      let fullUrl = `${API_URL}${url}`;
      if (data && method.toLowerCase() === 'get') {
        const params = [];
        Object.keys(data).forEach(key => {
          if (data[key] !== undefined && data[key] !== null) {
            params.push(`${encodeURIComponent(key)}=${encodeURIComponent(data[key])}`);
          }
        });
        if (params.length > 0) {
          fullUrl += `?${params.join('&')}`;
        }
      }
      
      // 构建请求头部
      const header = {
        'Content-Type': 'application/json'
      };
      
      // 只有在需要认证且有token时才添加Authorization头部
      if (needAuth && token) {
        header['Authorization'] = `Bearer ${token}`;
      }
      
      wx.request({
        url: fullUrl,
        method: method.toUpperCase(),
        data: method.toLowerCase() !== 'get' ? data : null,
        header: header,
        success: (res) => {
          if (res.statusCode >= 200 && res.statusCode < 300) {
            resolve(res.data);
          } else {
            let errorMessage = '请求失败';
            if (res.data?.detail) {
              errorMessage = res.data.detail;
            } else if (res.data?.message) {
              errorMessage = res.data.message;
            } else if (res.data?.error) {
              errorMessage = res.data.error;
            }
            
            // 记录错误日志
            console.error(`API错误 (${res.statusCode}): ${errorMessage}`, res);
            
            const error = new Error(errorMessage);
            error.statusCode = res.statusCode;
            error.response = res;
            reject(error);
          }
        },
        fail: (err) => {
          // 网络错误处理
          let errorMessage = '网络请求失败';
          if (err.errMsg) {
            errorMessage = err.errMsg;
          }
          
          // 记录错误日志
          console.error('网络错误:', err);
          
          const error = new Error(errorMessage);
          error.networkError = true;
          error.originalError = err;
          reject(error);
        }
      });
    });
  }
});
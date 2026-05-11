const { venueApi } = require('../../../utils/api');

Page({
  data: {
    venueList: [],
    selectedVenueId: null,
    venueInfo: null,
    stats: null,
    isEditing: false,
    editForm: {
      name: '',
      address: '',
      phone: '',
      description: '',
      capacity: 0
    },
    weekDays: [
      { key: 'mon', label: '周一', is_off: false, open: '09:00', close: '21:00' },
      { key: 'tue', label: '周二', is_off: false, open: '09:00', close: '21:00' },
      { key: 'wed', label: '周三', is_off: false, open: '09:00', close: '21:00' },
      { key: 'thu', label: '周四', is_off: false, open: '09:00', close: '21:00' },
      { key: 'fri', label: '周五', is_off: false, open: '09:00', close: '21:00' },
      { key: 'sat', label: '周六', is_off: false, open: '09:00', close: '21:00' },
      { key: 'sun', label: '周日', is_off: false, open: '09:00', close: '21:00' }
    ],
    userInfo: null,
    loading: false,
    showTimeModal: false,
    timePickerIndex: 0,
    timePickerType: 'open',
    selectedHour: '',
    selectedMinute: '',
    hours: ['00', '01', '02', '03', '04', '05', '06', '07', '08', '09', '10', '11', '12', '13', '14', '15', '16', '17', '18', '19', '20', '21', '22', '23'],
    minutes: ['00', '30']
  },

  onLoad(options) {
    this.loadUserInfo();
    this.loadStaffVenues();
  },

  onShow() {
    // 检查场馆列表是否存在，如果不存在则重新加载
    if (!this.data.venueList || this.data.venueList.length === 0) {
      console.log('onShow: 场馆列表为空，重新加载');
      this.loadStaffVenues();
      return;
    }
    
    // 如果有选中的场馆，重新加载场馆信息
    if (this.data.selectedVenueId) {
      const venue = this.data.venueList.find(v => v.id === this.data.selectedVenueId);
      if (venue) {
        this.loadVenueInfo(venue);
        this.loadVenueStats(this.data.selectedVenueId);
      } else {
        // 选中的场馆不存在，重新加载列表
        console.log('onShow: 选中的场馆不存在，重新加载');
        this.loadStaffVenues();
      }
    }
  },

  async loadUserInfo() {
    const userInfo = wx.getStorageSync('userInfo');
    this.setData({ userInfo });
  },

  async loadStaffVenues() {
    console.log('loadStaffVenues called');
    try {
      const userInfo = wx.getStorageSync('userInfo');
      const token = wx.getStorageSync('access_token');
      
      console.log('userInfo:', userInfo);
      console.log('token exists:', !!token);
      console.log('token length:', token ? token.length : 0);
      
      // 检查用户信息，支持 id, employee_id, phone 作为用户标识
      if (!userInfo || (!userInfo.id && !userInfo.employee_id && !userInfo.phone)) {
        console.log('userInfo is invalid - missing user identifier');
        wx.showToast({ title: '请先登录', icon: 'none' });
        return;
      }

      this.setData({ loading: true });
      
      // 使用 id 优先，其次使用 employee_id 或 phone
      const userId = userInfo.id || userInfo.employee_id || userInfo.phone;
      console.log('Calling venueApi.getStaffVenues with user_id:', userId);
      const response = await venueApi.getStaffVenues(userId);
      console.log('Raw response:', response);
      console.log('Response type:', typeof response);
      console.log('Response is Array:', Array.isArray(response));
      console.log('Response length:', Array.isArray(response) ? response.length : 'Not array');
      
      if (response && Array.isArray(response) && response.length > 0) {
        console.log('Response[0]:', response[0]);
        console.log('Response[0] type:', typeof response[0]);
        console.log('Response[0] keys:', typeof response[0] === 'object' ? Object.keys(response[0]) : 'Not object');
        console.log('Response[0].name:', response[0].name);
        
        const venueList = response.map((item, index) => {
          const venueName = typeof item === 'object' && item !== null ? (item.name || item.venue_name || '未命名场馆') : '未命名场馆';
          const venueId = typeof item === 'object' && item !== null ? (item.id ? parseInt(item.id) : index + 1) : index + 1;
          console.log(`Venue ${index}: id=${venueId}, name=${venueName}`);
          return {
            id: venueId,
            name: venueName,
            venue_type: typeof item === 'object' ? item.venue_type : '',
            address: typeof item === 'object' ? item.address : '',
            phone: typeof item === 'object' ? item.phone : '',
            description: typeof item === 'object' ? item.description : '',
            capacity: typeof item === 'object' ? item.capacity : 0,
            open_time_mon: typeof item === 'object' ? item.open_time_mon : '',
            close_time_mon: typeof item === 'object' ? item.close_time_mon : '',
            open_time_tue: typeof item === 'object' ? item.open_time_tue : '',
            close_time_tue: typeof item === 'object' ? item.close_time_tue : '',
            open_time_wed: typeof item === 'object' ? item.open_time_wed : '',
            close_time_wed: typeof item === 'object' ? item.close_time_wed : '',
            open_time_thu: typeof item === 'object' ? item.open_time_thu : '',
            close_time_thu: typeof item === 'object' ? item.close_time_thu : '',
            open_time_fri: typeof item === 'object' ? item.open_time_fri : '',
            close_time_fri: typeof item === 'object' ? item.close_time_fri : '',
            open_time_sat: typeof item === 'object' ? item.open_time_sat : '',
            close_time_sat: typeof item === 'object' ? item.close_time_sat : '',
            open_time_sun: typeof item === 'object' ? item.open_time_sun : '',
            close_time_sun: typeof item === 'object' ? item.close_time_sun : ''
          };
        });
        
        console.log('Before setData venueList:', venueList);
        console.log('Before setData venueList[0].name:', venueList[0].name);
        
        this.setData({ 
          venueList: venueList,
          selectedVenueId: venueList[0].id 
        });
        
        setTimeout(() => {
          console.log('After setData venueList:', this.data.venueList);
          console.log('After setData venueList type:', typeof this.data.venueList);
          console.log('After setData venueList length:', this.data.venueList ? this.data.venueList.length : 0);
          if (this.data.venueList && this.data.venueList.length > 0) {
            console.log('First venue:', this.data.venueList[0]);
            console.log('First venue name:', this.data.venueList[0].name);
            console.log('First venue name type:', typeof this.data.venueList[0].name);
          }
        }, 50);
        
        this.loadVenueInfo(venueList[0]);
        this.loadVenueStats(venueList[0].id);
      } else {
        console.log('Response is empty or not array');
        this.setData({ venueList: [] });
        wx.showToast({ title: '暂无授权场馆', icon: 'none' });
      }
    } catch (error) {
      console.error('加载授权场馆失败:', error);
      console.error('Error message:', error.message);
      wx.showToast({ title: '加载失败', icon: 'none' });
    } finally {
      this.setData({ loading: false });
    }
  },

  selectVenue(e) {
    const venueId = parseInt(e.currentTarget.dataset.venueId);
    const venue = this.data.venueList.find(v => v.id === venueId);
    
    if (!venue) {
      return;
    }
    
    this.setData({ 
      selectedVenueId: venueId,
      isEditing: false 
    });
    
    this.loadVenueInfo(venue);
    this.loadVenueStats(venueId);
  },

  async loadVenueInfo(venueData = null) {
    let venue = venueData;
    
    if (!venue) {
      if (!this.data.selectedVenueId) return;
      venue = this.data.venueList.find(v => v.id === this.data.selectedVenueId);
    }
    
    if (!venue) return;
    
    const dayLabels = ['周一', '周二', '周三', '周四', '周五', '周六', '周日'];
    const days = ['mon', 'tue', 'wed', 'thu', 'fri', 'sat', 'sun'];
    
    const weekDays = days.map((day, index) => {
      const openTimeKey = `open_time_${day}`;
      const closeTimeKey = `close_time_${day}`;
      const openTime = venue[openTimeKey] || '09:00:00';
      const closeTime = venue[closeTimeKey] || '21:00:00';
      const isOff = openTime === '00:00:00' || closeTime === '00:00:00';
      
      return {
        key: day,
        label: dayLabels[index],
        is_off: isOff,
        open: isOff ? '' : openTime.substring(0, 5),
        close: isOff ? '' : closeTime.substring(0, 5)
      };
    });
    
    this.setData({
      venueInfo: venue,
      editForm: {
        name: venue.name || '',
        address: venue.address || '',
        phone: venue.phone || '',
        description: venue.description || '',
        capacity: venue.capacity || 0
      },
      weekDays
    });
  },

  async loadVenueStats(venueId = null) {
    try {
      const userInfo = wx.getStorageSync('userInfo');
      if (!userInfo || !userInfo.id) {
        this.setDefaultStats();
        return;
      }
      
      const response = await venueApi.getStaffVenueStats(userInfo.id, venueId);
      console.log('场馆统计数据:', response);
      if (response) {
        this.setData({ 
          stats: {
            today: response.today || 0,
            week: response.week || 0,
            month: response.month || 0,
            total: response.total || 0,
            total_capacity: response.total_capacity || 0
          }
        });
      } else {
        this.setDefaultStats();
      }
    } catch (error) {
      console.error('加载场馆统计失败:', error);
      this.setDefaultStats();
    }
  },

  setDefaultStats() {
    this.setData({
      stats: {
        today: 0,
        week: 0,
        month: 0,
        total: 0,
        total_capacity: 0
      }
    });
  },

  toggleEdit() {
    const { isEditing, venueInfo } = this.data;
    
    if (isEditing) {
      this.setData({
        isEditing: false,
        editForm: {
          name: venueInfo.name || '',
          address: venueInfo.address || '',
          phone: venueInfo.phone || '',
          description: venueInfo.description || '',
          capacity: venueInfo.capacity || 0
        }
      });
    } else {
      this.setData({ isEditing: true });
    }
  },

  async saveVenueInfo() {
    try {
      const { editForm, selectedVenueId, userInfo } = this.data;
      
      if (!editForm.name.trim()) {
        wx.showToast({ title: '请输入场馆名称', icon: 'none' });
        return;
      }

      wx.showLoading({ title: '保存中...' });

      const saveData = {
        name: editForm.name,
        address: editForm.address,
        phone: editForm.phone,
        description: editForm.description,
        capacity: editForm.capacity
      };

      const response = await venueApi.updateStaffVenue(selectedVenueId, userInfo.id, saveData);

      if (response) {
        wx.showToast({ title: '保存成功', icon: 'success' });
        
        this.setData({
          isEditing: false,
          venueInfo: { ...this.data.venueInfo, ...saveData }
        });
        
        this.loadStaffVenues();
      }
    } catch (error) {
      console.error('保存场馆信息失败:', error);
      wx.showToast({ title: error.detail || '保存失败', icon: 'none' });
    } finally {
      wx.hideLoading();
    }
  },

  onInputChange(e) {
    const { field } = e.currentTarget.dataset;
    const { value } = e.detail;
    
    this.setData({
      [`editForm.${field}`]: value
    });
  },

  onNumberInput(e) {
    const { field } = e.currentTarget.dataset;
    const { value } = e.detail;
    
    this.setData({
      [`editForm.${field}`]: parseInt(value) || 0
    });
  },

  handleToggleDayOff(e) {
    if (!this.data.isEditing) {
      wx.showToast({ title: '请先点击编辑', icon: 'none' });
      return;
    }
    
    const index = parseInt(e.currentTarget.dataset.index);
    const weekDays = [...this.data.weekDays];
    const newIsOff = !weekDays[index].is_off;
    
    weekDays[index] = {
      ...weekDays[index],
      is_off: newIsOff,
      open: newIsOff ? '' : '09:00',
      close: newIsOff ? '' : '21:00'
    };
    
    this.setData({ weekDays });
  },

  handleShowTimePicker(e) {
    if (!this.data.isEditing) {
      wx.showToast({ title: '请先点击编辑', icon: 'none' });
      return;
    }
    
    const index = e.currentTarget.dataset.index;
    const type = e.currentTarget.dataset.type;
    
    this.setData({
      timePickerIndex: index,
      timePickerType: type,
      showTimeModal: true
    });
  },

  closeTimeModal() {
    this.setData({ showTimeModal: false });
  },

  stopPropagation() {
    // 阻止事件冒泡
  },

  selectHour(e) {
    const hour = e.currentTarget.dataset.hour;
    this.setData({ selectedHour: hour });
  },

  selectMinute(e) {
    const minute = e.currentTarget.dataset.minute;
    this.setData({ selectedMinute: minute });
  },

  confirmTime() {
    const { timePickerIndex, timePickerType, selectedHour, selectedMinute, weekDays } = this.data;
    
    if (!selectedHour || !selectedMinute) {
      wx.showToast({ title: '请选择时间', icon: 'none' });
      return;
    }
    
    const selectedTime = `${selectedHour}:${selectedMinute}`;
    const newWeekDays = [...weekDays];
    newWeekDays[timePickerIndex] = {
      ...newWeekDays[timePickerIndex],
      [timePickerType]: selectedTime,
      is_off: false
    };
    
    console.log('更新后的weekDays:', newWeekDays);
    
    this.setData({ 
      weekDays: newWeekDays,
      showTimeModal: false,
      selectedHour: '',
      selectedMinute: ''
    });
    
    wx.showToast({ title: '时间已更新', icon: 'success' });
  },

  async saveTimeConfig() {
    try {
      const { weekDays, selectedVenueId, userInfo, venueInfo } = this.data;
      
      console.log('saveTimeConfig - weekDays:', weekDays);
      console.log('saveTimeConfig - selectedVenueId:', selectedVenueId);
      console.log('saveTimeConfig - userInfo:', userInfo);
      
      if (!selectedVenueId) {
        wx.showToast({ title: '请选择场馆', icon: 'none' });
        return;
      }
      
      if (!userInfo || !userInfo.id) {
        wx.showToast({ title: '请先登录', icon: 'none' });
        return;
      }
      
      const timeData = {};
      const days = ['mon', 'tue', 'wed', 'thu', 'fri', 'sat', 'sun'];
      
      weekDays.forEach((dayData, index) => {
        const day = days[index];
        if (dayData.is_off) {
          timeData[`open_time_${day}`] = '00:00:00';
          timeData[`close_time_${day}`] = '00:00:00';
        } else {
          timeData[`open_time_${day}`] = `${dayData.open || '09:00'}:00`;
          timeData[`close_time_${day}`] = `${dayData.close || '21:00'}:00`;
        }
      });
      
      console.log('saveTimeConfig - timeData:', timeData);
      
      wx.showLoading({ title: '保存中...' });
      
      const response = await venueApi.updateStaffVenue(selectedVenueId, userInfo.id, timeData);
      
      if (response) {
        wx.showToast({ title: '保存成功', icon: 'success' });
        
        const updatedVenue = { ...venueInfo, ...timeData };
        this.setData({
          venueInfo: updatedVenue
        });
        
        const venueIndex = this.data.venueList.findIndex(v => v.id === selectedVenueId);
        if (venueIndex >= 0) {
          const updatedList = [...this.data.venueList];
          updatedList[venueIndex] = updatedVenue;
          this.setData({ venueList: updatedList });
        }
      }
    } catch (error) {
      console.error('保存时间配置失败:', error);
      wx.showToast({ title: error.detail || '保存失败', icon: 'none' });
    } finally {
      wx.hideLoading();
    }
  },

  goToReservation() {
    wx.navigateTo({
      url: '/pages/venue-staff/reservation/index'
    });
  },

  goToProfile() {
    wx.navigateTo({
      url: '/pages/venue-staff/profile/index'
    });
  },

  goBack() {
    wx.navigateBack();
  },

  getVenueTypeName(typeCode) {
    const venueTypes = {
      pingpong: '乒乓球场',
      badminton: '羽毛球场',
      barber: '理发店'
    };
    return venueTypes[typeCode] || typeCode || '未知';
  }
});

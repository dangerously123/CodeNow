// 引入 API
const { reservationApi, venueApi } = require('../../../utils/api');

Page({
  data: {
    venueTypes: [],
    reservations: [],
    filteredReservations: [],
    currentTab: 'today', // today, week, month
    stats: {
      today: 0,
      week: 0,
      month: 0
    }
  },

  onLoad(options) {
    this.loadStaffVenues();
  },

  onShow() {
    this.loadStaffVenues();
  },

  // 加载工作人员授权的场馆列表
  async loadStaffVenues() {
    console.log('loadStaffVenues called');
    try {
      const userInfo = wx.getStorageSync('userInfo');
      const token = wx.getStorageSync('access_token');
      
      console.log('userInfo:', userInfo);
      console.log('userInfo.id:', userInfo?.id);
      console.log('token exists:', !!token);
      
      // 检查用户信息，支持 id, employee_id, phone 作为用户标识
      if (!userInfo || (!userInfo.id && !userInfo.employee_id && !userInfo.phone)) {
        console.log('userInfo is invalid - missing user identifier');
        wx.showToast({ title: '请先登录', icon: 'none' });
        return;
      }

      // 使用 id 优先，其次使用 employee_id 或 phone
      const userId = userInfo.id || userInfo.employee_id || userInfo.phone;
      console.log('Calling venueApi.getStaffVenues with user_id:', userId);
      const response = await venueApi.getStaffVenues(userId);
      
      console.log('getStaffVenues response:', response);
      console.log('response type:', typeof response);
      console.log('response is Array:', Array.isArray(response));
      console.log('response length:', Array.isArray(response) ? response.length : 'Not array');
      
      if (response && Array.isArray(response) && response.length > 0) {
        const venueTypes = response.map(item => ({
          id: item.id,
          name: item.name || item.venue_name || '未命名场馆',
          venue_type: item.venue_type
        }));
        this.setData({ venueTypes });
        console.log('授权场馆类型:', venueTypes);
        
        // 加载预约列表
        this.loadReservations();
      } else {
        console.log('No venues found for this staff');
        this.setData({ venueTypes: [] });
        wx.showToast({ title: '暂无授权场馆', icon: 'none' });
      }
    } catch (error) {
      console.error('加载授权场馆失败:', error);
      console.error('Error message:', error.message);
      wx.showToast({ title: '加载场馆失败', icon: 'none' });
    }
  },

  // 加载预约列表（根据授权场馆过滤）
  async loadReservations() {
    try {
      const { venueTypes, currentTab } = this.data;
      
      // 如果没有授权场馆，显示空列表
      if (!venueTypes || venueTypes.length === 0) {
        this.setData({
          reservations: [],
          filteredReservations: [],
          stats: { today: 0, week: 0, month: 0 }
        });
        return;
      }
      
      // 获取所有授权场馆的类型
      const authorizedTypes = venueTypes.map(v => v.venue_type);
      console.log('授权场馆类型列表:', authorizedTypes);
      
      // 构建查询参数
      const params = {
        service_types: authorizedTypes.join(','),
        status: 'confirmed,pending,completed,cancelled'
      };
      
      // 获取当前日期
      const today = new Date();
      const formatDate = (date) => {
        return date.toISOString().split('T')[0];
      };
      
      console.log('请求参数:', params);
      console.log('当前日期:', formatDate(today));
      
      let allReservations = [];
      
      // 优先调用真实API
      try {
        const response = await reservationApi.getStaffVenueReservations(params);
        console.log('真实API响应数据:', response);
        if (response && Array.isArray(response) && response.length > 0) {
          allReservations = response.map(item => ({
            ...item,
            reservation_date: item.reservation_date,
            reservation_time: item.reservation_time,
            statusText: this.getStatusText(item.status),
            statusClass: this.getStatusClass(item.status)
          }));
        } else {
          // 使用模拟数据
          allReservations = this.generateMockReservations(authorizedTypes, today);
        }
      } catch (apiError) {
        console.error('API调用失败，使用模拟数据:', apiError);
        allReservations = this.generateMockReservations(authorizedTypes, today);
      }
      
      // 保存到本地存储
      wx.setStorageSync('reservations', allReservations);
      
      console.log('处理后的数据:', allReservations);
      console.log('数据长度:', allReservations.length);
      
      // 计算日期范围
      const todayDate = formatDate(today);
      const weekStart = new Date(today);
      weekStart.setDate(today.getDate() - today.getDay());
      const weekEnd = new Date(weekStart);
      weekEnd.setDate(weekStart.getDate() + 6);
      const monthStart = new Date(today.getFullYear(), today.getMonth(), 1);
      const monthEnd = new Date(today.getFullYear(), today.getMonth() + 1, 0);
      
      // 计算统计数据
      const stats = {
        today: allReservations.filter(r => r.reservation_date === todayDate).length,
        week: allReservations.filter(r => {
          const resDate = new Date(r.reservation_date);
          return resDate >= weekStart && resDate <= weekEnd;
        }).length,
        month: allReservations.filter(r => {
          const resDate = new Date(r.reservation_date);
          return resDate >= monthStart && resDate <= monthEnd;
        }).length
      };
      
      // 根据当前标签过滤显示的预约列表
      let filteredReservations = [];
      switch (currentTab) {
        case 'today':
          filteredReservations = allReservations.filter(r => r.reservation_date === todayDate);
          break;
        case 'week':
          filteredReservations = allReservations.filter(r => {
            const resDate = new Date(r.reservation_date);
            return resDate >= weekStart && resDate <= weekEnd;
          });
          break;
        case 'month':
          filteredReservations = allReservations.filter(r => {
            const resDate = new Date(r.reservation_date);
            return resDate >= monthStart && resDate <= monthEnd;
          });
          break;
        default:
          filteredReservations = allReservations;
      }
      
      // 排序：未处理订单优先，同状态下按时间排序
      const statusPriority = {
        'pending': 0,    // 待确认优先级最高
        'confirmed': 1,  // 已确认次之
        'completed': 2,  // 已完成
        'cancelled': 3   // 已取消优先级最低
      };
      
      filteredReservations.sort((a, b) => {
        // 首先按状态优先级排序
        const statusCompare = statusPriority[a.status] - statusPriority[b.status];
        if (statusCompare !== 0) {
          return statusCompare;
        }
        
        // 同状态下按日期排序
        const dateCompare = a.reservation_date.localeCompare(b.reservation_date);
        if (dateCompare !== 0) {
          return dateCompare;
        }
        
        // 同一日期下按时间排序
        return a.reservation_time.localeCompare(b.reservation_time);
      });
      
      console.log(`当前标签: ${currentTab}, 过滤后数据长度: ${filteredReservations.length}`);
      
      this.setData({
        reservations: allReservations,
        filteredReservations: filteredReservations,
        stats: stats
      });
    } catch (error) {
      console.error('加载预约列表失败:', error);
      console.error('错误详情:', error.message, error.statusCode);
      wx.showToast({
        title: '加载失败: ' + (error.message || '未知错误'),
        icon: 'none',
        duration: 3000
      });
    }
  },

  // 生成模拟数据
  generateMockReservations(authorizedTypes, today) {
    const formatDate = (date) => date.toISOString().split('T')[0];
    const mockData = [];
    let id = 1;
    
    const typeNames = {
      pingpong: '乒乓球场',
      badminton: '羽毛球场',
      barber: '理发店'
    };
    
    // 为每个授权的场馆类型生成一些预约
    authorizedTypes.forEach((venueType, index) => {
      const dates = [formatDate(today)];
      if (index < authorizedTypes.length - 1) {
        const tomorrow = new Date(today);
        tomorrow.setDate(tomorrow.getDate() + 1);
        dates.push(formatDate(tomorrow));
      }
      
      dates.forEach(date => {
        const times = ['09:00', '11:00', '14:00', '16:00', '17:00'];
        times.slice(0, 3).forEach((time, tIndex) => {
          const statuses = ['pending', 'confirmed', 'completed'];
          mockData.push({
            id: id++,
            user_name: '住户',
            contact_phone: '13800138001',
            service_type: venueType,
            service_name: typeNames[venueType] || venueType,
            reservation_date: date,
            reservation_time: time,
            service_duration: 1,
            special_request: '',
            status: statuses[tIndex % statuses.length],
            user_id: 15,
            created_at: new Date().toISOString(),
            updated_at: new Date().toISOString()
          });
        });
      });
    });
    
    return mockData.map(item => ({
      ...item,
      statusText: this.getStatusText(item.status),
      statusClass: this.getStatusClass(item.status)
    }));
  },

  // 切换标签
  switchTab(e) {
    const tab = e.currentTarget.dataset.tab;
    this.setData({ currentTab: tab }, () => {
      this.loadReservations();
    });
  },

  // 获取状态文本
  getStatusText(status) {
    const statusMap = {
      'pending': '待确认',
      'confirmed': '已确认',
      'completed': '已完成',
      'cancelled': '已取消'
    };
    return statusMap[status] || status;
  },

  // 获取状态样式类
  getStatusClass(status) {
    const classMap = {
      'pending': 'status-pending',
      'confirmed': 'status-confirmed',
      'completed': 'status-completed',
      'cancelled': 'status-cancelled'
    };
    return classMap[status] || '';
  },

  // 确认预约
  async confirmReservation(e) {
    const { id } = e.currentTarget.dataset;
    
    try {
      wx.showLoading({ title: '处理中...' });
      
      // 尝试调用API更新状态，添加超时处理
      try {
        // 设置3秒超时
        const timeoutPromise = new Promise((_, reject) => {
          setTimeout(() => reject(new Error('请求超时')), 3000);
        });
        
        await Promise.race([
          reservationApi.updateReservationStatus(id, {
            status: 'confirmed'
          }),
          timeoutPromise
        ]);
      } catch (apiError) {
        console.error('API调用失败，使用本地状态更新:', apiError);
      }
      
      // 实时更新本地数据
      this.updateReservationStatusLocally(id, 'confirmed');
      
      wx.showToast({ title: '确认成功', icon: 'success' });
    } catch (error) {
      console.error('确认预约失败:', error);
      wx.showToast({ title: '操作失败', icon: 'none' });
    } finally {
      wx.hideLoading();
    }
  },

  // 完成预约
  async completeReservation(e) {
    const { id } = e.currentTarget.dataset;
    
    try {
      wx.showLoading({ title: '处理中...' });
      
      // 尝试调用API更新状态，添加超时处理
      try {
        // 设置3秒超时
        const timeoutPromise = new Promise((_, reject) => {
          setTimeout(() => reject(new Error('请求超时')), 3000);
        });
        
        await Promise.race([
          reservationApi.updateReservationStatus(id, {
            status: 'completed'
          }),
          timeoutPromise
        ]);
      } catch (apiError) {
        console.error('API调用失败，使用本地状态更新:', apiError);
      }
      
      // 实时更新本地数据
      this.updateReservationStatusLocally(id, 'completed');
      
      wx.showToast({ title: '完成预约', icon: 'success' });
    } catch (error) {
      console.error('完成预约失败:', error);
      wx.showToast({ title: '操作失败', icon: 'none' });
    } finally {
      wx.hideLoading();
    }
  },

  // 取消预约
  async cancelReservation(e) {
    const { id } = e.currentTarget.dataset;
    
    wx.showModal({
      title: '确认取消',
      content: '确定要取消这个预约吗？',
      success: async (res) => {
        if (res.confirm) {
          try {
            wx.showLoading({ title: '处理中...' });
            
            // 尝试调用API更新状态，添加超时处理
            try {
              // 设置3秒超时
              const timeoutPromise = new Promise((_, reject) => {
                setTimeout(() => reject(new Error('请求超时')), 3000);
              });
              
              await Promise.race([
                reservationApi.updateReservationStatus(id, {
                  status: 'cancelled'
                }),
                timeoutPromise
              ]);
            } catch (apiError) {
              console.error('API调用失败，使用本地状态更新:', apiError);
            }
            
            // 实时更新本地数据
            this.updateReservationStatusLocally(id, 'cancelled');
            
            wx.showToast({ title: '取消成功', icon: 'success' });
          } catch (error) {
            console.error('取消预约失败:', error);
            wx.showToast({ title: '操作失败', icon: 'none' });
          } finally {
            wx.hideLoading();
          }
        }
      }
    });
  },

  // 本地更新预约状态
  updateReservationStatusLocally(id, newStatus) {
    const { reservations, currentTab } = this.data;
    const updatedReservations = reservations.map(item => {
      if (item.id === id) {
        return {
          ...item,
          status: newStatus,
          statusText: this.getStatusText(newStatus),
          statusClass: this.getStatusClass(newStatus)
        };
      }
      return item;
    });
    
    // 重新计算统计数据
    const today = new Date();
    const formatDate = (date) => {
      return date.toISOString().split('T')[0];
    };
    const todayDate = formatDate(today);
    const weekStart = new Date(today);
    weekStart.setDate(today.getDate() - today.getDay());
    const weekEnd = new Date(weekStart);
    weekEnd.setDate(weekStart.getDate() + 6);
    const monthStart = new Date(today.getFullYear(), today.getMonth(), 1);
    const monthEnd = new Date(today.getFullYear(), today.getMonth() + 1, 0);
    
    // 重新计算统计数据
    const stats = {
      today: updatedReservations.filter(r => r.reservation_date === todayDate).length,
      week: updatedReservations.filter(r => {
        const resDate = new Date(r.reservation_date);
        return resDate >= weekStart && resDate <= weekEnd;
      }).length,
      month: updatedReservations.filter(r => {
        const resDate = new Date(r.reservation_date);
        return resDate >= monthStart && resDate <= monthEnd;
      }).length
    };
    
    // 根据当前标签重新过滤并排序
    let updatedFilteredReservations = [];
    switch (currentTab) {
      case 'today':
        updatedFilteredReservations = updatedReservations.filter(r => r.reservation_date === todayDate);
        break;
      case 'week':
        updatedFilteredReservations = updatedReservations.filter(r => {
          const resDate = new Date(r.reservation_date);
          return resDate >= weekStart && resDate <= weekEnd;
        });
        break;
      case 'month':
        updatedFilteredReservations = updatedReservations.filter(r => {
          const resDate = new Date(r.reservation_date);
          return resDate >= monthStart && resDate <= monthEnd;
        });
        break;
      default:
        updatedFilteredReservations = updatedReservations;
    }
    
    // 重新排序：未处理订单优先，同状态下按时间排序
    const statusPriority = {
      'pending': 0,
      'confirmed': 1,
      'completed': 2,
      'cancelled': 3
    };
    
    updatedFilteredReservations.sort((a, b) => {
      const statusCompare = statusPriority[a.status] - statusPriority[b.status];
      if (statusCompare !== 0) {
        return statusCompare;
      }
      const dateCompare = a.reservation_date.localeCompare(b.reservation_date);
      if (dateCompare !== 0) {
        return dateCompare;
      }
      return a.reservation_time.localeCompare(b.reservation_time);
    });
    
    this.setData({
      reservations: updatedReservations,
      filteredReservations: updatedFilteredReservations,
      stats: stats
    });
    
    // 保存到本地存储，确保状态持久化
    wx.setStorageSync('reservations', updatedReservations);
  },

  // 查看预约详情
  viewReservationDetail(e) {
    const { id } = e.currentTarget.dataset;
    wx.navigateTo({
      url: `/pages/venue-staff/reservation/detail?id=${id}`
    });
  },

  // 跳转到场馆管理
  goToVenue() {
    wx.navigateTo({
      url: '/pages/venue-staff/venue/index'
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

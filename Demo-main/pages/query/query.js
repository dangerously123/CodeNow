// 引入 API
const { feedbackApi } = require('../../utils/api');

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

// 事件分类映射（英文 -> 中文）
const categoryMap = {
  'repair': '水电维修',
  'sanitation': '公共卫生',
  'safety': '安全隐患',
  'road_safety': '道路安全',
  'greening': '绿化养护',
  'equipment': '设备故障',
  'noise': '噪音扰民',
  'other': '其他',
  'suggestion': '建议反馈',
  'electric': '电路维修',
  'water': '水管维修',
  'appliance': '家电维修',
  'comprehensive': '综合维修'
};

// 状态映射（英文 -> 中文）
const statusMap = {
  'submitted': { text: '已提交', color: '#007aff' },
  'pending': { text: '待派单', color: '#999' },
  'dispatched': { text: '已派单', color: '#007aff' },
  'assigned': { text: '已派单', color: '#007aff' },
  'processing': { text: '维修中', color: '#ff9500' },
  'awaiting_review': { text: '待验收', color: '#5856d6' },
  'completed': { text: '已完成', color: '#52c41a' },
  'rejected': { text: '已驳回', color: '#ff4d4f' },
  'rework': { text: '重新返修', color: '#fa8c16' }
};

// 获取中文分类名称
function getCategoryName(type) {
  return categoryMap[type] || type || '未分类';
}

// 分类图标映射
const categoryIconMap = {
  'repair': '🔧',
  'sanitation': '🧹',
  'safety': '⚠️',
  'road_safety': '🛣️',
  'greening': '🌿',
  'equipment': '🔨',
  'noise': '🔊',
  'other': '📋',
  'suggestion': '📝',
  'electric': '⚡',
  'water': '💧',
  'appliance': '📺',
  'comprehensive': '🔧'
};

// 获取分类图标
function getCategoryIcon(type) {
  return categoryIconMap[type] || '📋';
}

// 获取状态信息
function getStatusInfo(status) {
  return statusMap[status] || { text: status || '未知', color: '#999' };
}

// 获取状态操作按钮
function getStatusActions(status) {
  const actions = {
    'awaiting_review': [
      { action: 'confirm_complete', text: '确认完成', type: 'primary' },
      { action: 'request_rework', text: '重新返修', type: 'warning' }
    ],
    'completed': [
      { action: 'view_detail', text: '查看详情', type: 'default' }
    ],
    'rejected': [
      { action: 'view_reason', text: '查看原因', type: 'default' }
    ],
    'rework': [
      { action: 'view_progress', text: '查看进度', type: 'default' }
    ]
  };
  return actions[status] || [];
}

// 格式化时间函数（转换为北京时间）
function formatTime(timeString) {
  if (!timeString) return '';
  
  try {
    let date = new Date(timeString);
    if (isNaN(date.getTime())) {
      return timeString.replace('T', ' ').replace(/\.\d+Z?$/, '');
    }
    
    // 如果时间字符串不带时区标记（没有Z或+08:00等），假设是UTC时间
    // 手动添加8小时转换为北京时间
    let hours = date.getUTCHours() + 8;
    let day = date.getUTCDate();
    let month = date.getUTCMonth() + 1;
    let year = date.getUTCFullYear();
    
    // 处理跨天情况
    if (hours >= 24) {
      hours -= 24;
      day += 1;
      // 处理跨月情况（简化处理）
      const daysInMonth = [31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31];
      if (day > daysInMonth[month - 1]) {
        day = 1;
        month += 1;
        if (month > 12) {
          month = 1;
          year += 1;
        }
      }
    }
    
    const minutes = date.getUTCMinutes();
    const seconds = date.getUTCSeconds();
    
    return `${year}-${String(month).padStart(2, '0')}-${String(day).padStart(2, '0')} ${String(hours).padStart(2, '0')}:${String(minutes).padStart(2, '0')}:${String(seconds).padStart(2, '0')}`;
  } catch {
    return timeString.replace('T', ' ').replace(/\.\d+Z?$/, '');
  }
}

Page({
  data: {
    searchText: '',
    searchType: 'all', // all, number, date
    dateRange: {
      start: '',
      end: ''
    },
    statusFilter: 'all',
    records: [],
    filteredRecords: [],
    selectedRecordId: null,
    replies: {},
    loading: false,
    hasMore: true,
    skip: 0,
    limit: 20,
    // 缓存
    cache: {
      records: null,
      lastUpdateTime: 0
    }
  },

  async onLoad() {
    console.log('查询页面加载');
    this.checkLoginStatus();
    await this.loadFeedbacks();
  },

  async onShow() {
    console.log('查询页面显示');
    const now = Date.now();
    if (now - this.data.cache.lastUpdateTime > 60 * 1000) {
      this.setData({ skip: 0 });
      await this.loadFeedbacks();
    }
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

  // 加载反馈列表
  async loadFeedbacks(isLoadMore = false) {
    if (this.data.loading) return;
    
    this.setData({ loading: true });
    
    try {
      const params = {
        skip: isLoadMore ? this.data.skip : 0,
        limit: this.data.limit
      };
      
      const response = await feedbackApi.getFeedbacks(params);
      console.log('反馈列表响应:', response);
      
      // 从响应中提取items字段
      const feedbacks = response.items || [];
      
      // 转换后端数据格式为前端格式
      const formattedRecords = feedbacks.map(item => {
        // 使用前端映射来显示状态，确保所有状态都显示为中文
        const statusInfo = getStatusInfo(item.status);
        const statusDisplay = statusInfo.text;
        const statusStyle = {
          bg_color: statusInfo.color + '20',
          text_color: statusInfo.color
        };

        // 获取分类图标
        const categoryIcon = getCategoryIcon(item.type);

        // 使用后端返回的优化字段
        // created_at_display: 友好格式时间，如"2026-03-23 17:11"
        // location_display: 格式化位置，优先显示地址，其次显示楼栋单元房间，或公共区域
        const timeDisplay = item.created_at_display || item.created_at;
        const formattedTime = formatTime(timeDisplay);
        const locationDisplay = item.location_display || (item.location?.address || item.address || '未指定位置');

        return {
          id: item.id,
          feedbackNo: item.feedback_no,
          category: getCategoryName(item.type),
          categoryIcon: categoryIcon,
          type: item.type,
          title: item.title,
          content: item.description,
          time: formattedTime,  // 使用格式化后的时间
          status: item.status,
          statusDisplay: statusDisplay,
          statusStyle: statusStyle,
          actions: getStatusActions(item.status),
          priority: item.priority,
          locationDisplay: locationDisplay,  // 使用后端返回的格式化位置
          householdNumber: item.location?.room || item.room,
          phone: item.contact?.contact_phone || item.contact_phone,
          mediaFiles: item.media_files || [],
          comments: item.comments || [],
          replies: []
        };
      });
      
      const newRecords = isLoadMore 
        ? [...this.data.records, ...formattedRecords]
        : formattedRecords;
      
      this.setData({
        records: newRecords,
        filteredRecords: newRecords,
        loading: false,
        hasMore: formattedRecords.length === this.data.limit,
        skip: isLoadMore ? this.data.skip + this.data.limit : this.data.limit,
        'cache.records': newRecords,
        'cache.lastUpdateTime': Date.now()
      });
    } catch (error) {
      console.error('加载反馈列表失败:', error);
      this.setData({ loading: false });
      
      // 如果加载失败，使用本地数据
      if (!isLoadMore) {
        this.loadLocalRecords();
      }
    }
  },

  // 加载本地记录（备用）
  loadLocalRecords() {
    const records = wx.getStorageSync('reportRecords') || [];
    this.setData({
      records,
      filteredRecords: records
    });
  },

  // 处理记录点击
  async handleRecordTap(e) {
    const recordId = Number(e.currentTarget.dataset.id);
    
    if (this.data.selectedRecordId === recordId) {
      this.setData({ selectedRecordId: null });
    } else {
      this.setData({ selectedRecordId: recordId });
      
      // 加载反馈详情和时间轴
      try {
        await this.loadFeedbackDetail(recordId);
      } catch (error) {
        console.error('加载详情失败:', error);
      }
    }
  },

  // 加载反馈详情
  async loadFeedbackDetail(id) {
    try {
      const [detail, timeline] = await Promise.all([
        feedbackApi.getFeedbackDetail(id),
        feedbackApi.getFeedbackTimeline(id)
      ]);
      
      console.log('反馈详情:', detail);
      console.log('时间轴:', timeline);
      
      // 更新记录详情
      const records = this.data.records.map(record => {
        if (record.id === id) {
          return {
            ...record,
            content: detail.description,
            mediaFiles: detail.media_files || [],
            comments: detail.comments || [],
            timeline: timeline.timeline || []
          };
        }
        return record;
      });
      
      this.setData({
        records,
        filteredRecords: this.data.searchText ? this.filterRecords(records) : records
      });
    } catch (error) {
      console.error('加载反馈详情失败:', error);
    }
  },

  // 搜索输入
  bindSearchInput: debounce(function(e) {
    const searchText = e.detail.value;
    this.setData({ searchText });
    this.filterRecords();
  }, 300),

  // 切换搜索类型
  changeSearchType(e) {
    const searchType = e.currentTarget.dataset.type;
    this.setData({ searchType });
    this.filterRecords();
  },

  // 选择开始日期
  bindStartDateChange(e) {
    this.setData({ 'dateRange.start': e.detail.value });
    this.filterRecords();
  },

  // 选择结束日期
  bindEndDateChange(e) {
    this.setData({ 'dateRange.end': e.detail.value });
    this.filterRecords();
  },

  // 切换状态筛选
  changeStatusFilter(e) {
    const statusFilter = e.currentTarget.dataset.status;
    this.setData({ statusFilter });
    this.filterRecords();
  },

  // 过滤记录
  filterRecords(records = this.data.records) {
    const { searchText, searchType, dateRange, statusFilter } = this.data;
    let filteredRecords = records;
    
    // 状态筛选
    if (statusFilter !== 'all') {
      filteredRecords = filteredRecords.filter(record => record.status === statusFilter);
    }
    
    // 搜索文本
    if (searchText) {
      if (searchType === 'number') {
        // 按工单编号搜索
        filteredRecords = filteredRecords.filter(record => 
          record.feedbackNo && record.feedbackNo.includes(searchText)
        );
      } else if (searchType === 'date') {
        // 按日期搜索（已在日期选择器中处理）
      } else {
        // 全量搜索
        filteredRecords = filteredRecords.filter(record => 
          (record.content && record.content.includes(searchText)) || 
          (record.title && record.title.includes(searchText)) ||
          (record.category && record.category.includes(searchText)) ||
          (record.feedbackNo && record.feedbackNo.includes(searchText))
        );
      }
    }
    
    // 日期范围筛选
    if (dateRange.start || dateRange.end) {
      filteredRecords = filteredRecords.filter(record => {
        const recordDate = new Date(record.time);
        const startDate = dateRange.start ? new Date(dateRange.start) : null;
        const endDate = dateRange.end ? new Date(dateRange.end) : null;
        
        if (startDate && endDate) {
          return recordDate >= startDate && recordDate <= endDate;
        } else if (startDate) {
          return recordDate >= startDate;
        } else if (endDate) {
          return recordDate <= endDate;
        }
        return true;
      });
    }
    
    this.setData({ filteredRecords });
    return filteredRecords;
  },

  // 返回首页
  goBack() {
    wx.redirectTo({ url: '/pages/index/index' });
  },

  goHome() {
    wx.redirectTo({ url: '/pages/index/index' });
  },

  // 播放语音
  playVoice(e) {
    const url = e.currentTarget.dataset.url;
    const innerAudioContext = wx.createInnerAudioContext();
    innerAudioContext.src = url;
    innerAudioContext.play();
    
    innerAudioContext.onEnded(() => {
      innerAudioContext.destroy();
    });
    
    innerAudioContext.onError((res) => {
      console.log('播放失败', res);
      wx.showToast({
        title: '播放失败，请重试',
        icon: 'none'
      });
      innerAudioContext.destroy();
    });
  },

  // 保存语音
  saveVoice(e) {
    const url = e.currentTarget.dataset.url;
    wx.showLoading({ title: '保存中...' });
    
    wx.downloadFile({
      url: url,
      success: (res) => {
        if (res.statusCode === 200) {
          wx.saveFile({
            tempFilePath: res.tempFilePath,
            success: (res) => {
              wx.hideLoading();
              wx.showToast({
                title: '保存成功',
                icon: 'success'
              });
            },
            fail: () => {
              wx.hideLoading();
              wx.showToast({
                title: '保存失败，请重试',
                icon: 'none'
              });
            }
          });
        } else {
          wx.hideLoading();
          wx.showToast({
            title: '下载失败，请重试',
            icon: 'none'
          });
        }
      },
      fail: () => {
        wx.hideLoading();
        wx.showToast({
          title: '下载失败，请重试',
          icon: 'none'
        });
      }
    });
  },

  // 处理回复输入
  bindReplyInput(e) {
    const id = e.currentTarget.dataset.id;
    const value = e.detail.value;
    const replies = { ...this.data.replies };
    replies[id] = value;
    this.setData({ replies });
  },

  // 开始回复语音输入
  startReplyVoiceInput(e) {
    const id = e.currentTarget.dataset.id;
    const recorderManager = wx.getRecorderManager();
    
    recorderManager.onStart(() => {
      wx.showToast({ title: '开始录音', icon: 'none' });
    });
    
    recorderManager.onStop((res) => {
      wx.showLoading({ title: '正在识别...' });
      
      setTimeout(() => {
        wx.hideLoading();
        const recognizedText = '这是一段语音识别的文本内容，用于测试语音输入功能。';
        const replies = { ...this.data.replies };
        replies[id] = (replies[id] || '') + recognizedText;
        this.setData({ replies });
      }, 1000);
    });
    
    recorderManager.onError(() => {
      wx.showToast({ title: '录音失败，请重试', icon: 'none' });
    });
    
    recorderManager.start({
      duration: 60000,
      sampleRate: 44100,
      numberOfChannels: 1,
      encodeBitRate: 192000,
      format: 'mp3'
    });
    
    setTimeout(() => {
      recorderManager.stop();
    }, 30000);
  },

  // 发送回复
  async sendReply(e) {
    const id = e.currentTarget.dataset.id;
    const content = this.data.replies[id];
    
    if (!content || !content.trim()) {
      wx.showToast({ title: '请输入回复内容', icon: 'none' });
      return;
    }
    
    wx.showLoading({ title: '发送中...' });
    
    try {
      // 调用后端添加评论接口
      await feedbackApi.addComment(id, content);
      
      // 更新本地记录
      const records = this.data.records.map(record => {
        if (record.id === id) {
          if (!record.replies) record.replies = [];
          record.replies.push(content);
        }
        return record;
      });
      
      this.setData({
        records,
        filteredRecords: this.data.searchText ? this.filterRecords(records) : records
      });
      
      wx.hideLoading();
      wx.showToast({ title: '回复成功', icon: 'success' });
      
      // 清空回复输入 - 使用 setData 强制更新视图
      this.setData({
        [`replies.${id}`]: ''
      });
    } catch (error) {
      wx.hideLoading();
      console.error('回复失败:', error);
      wx.showToast({ title: error.message || '回复失败，请重试', icon: 'none' });
    }
  },

  // 删除回复
  deleteReply(e) {
    const id = e.currentTarget.dataset.id;
    const index = e.currentTarget.dataset.index;
    
    wx.showModal({
      title: '删除回复',
      content: '确定要删除这条回复吗？',
      success: (res) => {
        if (res.confirm) {
          const records = this.data.records.map(record => {
            if (record.id === Number(id) && record.replies) {
              record.replies.splice(index, 1);
            }
            return record;
          });
          
          this.setData({
            records,
            filteredRecords: this.data.searchText ? this.filterRecords(records) : records
          });
          
          wx.showToast({ title: '删除成功', icon: 'success' });
        }
      }
    });
  },

  // 处理状态操作按钮点击
  async handleStatusAction(e) {
    const id = e.currentTarget.dataset.id;
    const action = e.currentTarget.dataset.action;
    
    switch (action) {
      case 'confirm_complete':
        await this.confirmComplete(id);
        break;
      case 'request_rework':
        await this.requestRework(id);
        break;
      case 'view_detail':
        this.viewDetail(id);
        break;
      case 'view_reason':
        this.viewRejectReason(id);
        break;
      case 'view_progress':
        this.viewProgress(id);
        break;
      default:
        console.log('未知操作:', action);
    }
  },
  
  // 确认完成
  async confirmComplete(id) {
    wx.showModal({
      title: '确认完成',
      content: '确认该报修已完成吗？',
      success: async (res) => {
        if (res.confirm) {
          wx.showLoading({ title: '处理中...' });
          
          try {
            // 调用后端接口更新状态
            await feedbackApi.updateStatus(id, 'completed');
            
            wx.hideLoading();
            wx.showToast({ title: '已确认完成', icon: 'success' });
            
            // 刷新列表
            this.loadFeedbacks();
          } catch (error) {
            wx.hideLoading();
            console.error('确认完成失败:', error);
            wx.showToast({ title: '操作失败，请重试', icon: 'none' });
          }
        }
      }
    });
  },
  
  // 请求重新返修
  async requestRework(id) {
    wx.showModal({
      title: '重新返修',
      content: '确认需要重新返修吗？',
      success: async (res) => {
        if (res.confirm) {
          wx.showLoading({ title: '处理中...' });
          
          try {
            // 调用后端接口更新状态
            await feedbackApi.updateStatus(id, 'rework');
            
            wx.hideLoading();
            wx.showToast({ title: '已提交返修请求', icon: 'success' });
            
            // 刷新列表
            this.loadFeedbacks();
          } catch (error) {
            wx.hideLoading();
            console.error('返修请求失败:', error);
            wx.showToast({ title: '操作失败，请重试', icon: 'none' });
          }
        }
      }
    });
  },
  
  // 查看详情
  viewDetail(id) {
    // 详情已在展开区域显示，这里可以添加更多操作
    console.log('查看详情:', id);
  },
  
  // 查看驳回原因
  viewRejectReason(id) {
    const record = this.data.records.find(r => r.id === id);
    if (record && record.rejectReason) {
      wx.showModal({
        title: '驳回原因',
        content: record.rejectReason,
        showCancel: false
      });
    } else {
      wx.showToast({ title: '暂无驳回原因', icon: 'none' });
    }
  },
  
  // 查看进度
  viewProgress(id) {
    // 可以跳转到进度详情页或显示时间轴
    console.log('查看进度:', id);
    wx.showToast({ title: '进度详情功能开发中', icon: 'none' });
  },

  // 跳转到详情页
  goToDetail(e) {
    const id = e.currentTarget.dataset.id;
    console.log('跳转到详情页:', id);
    wx.navigateTo({
      url: `/pages/ticket-detail/ticket-detail?id=${id}`
    });
  },

  // 下拉刷新
  async onPullDownRefresh() {
    this.setData({ skip: 0 });
    await this.loadFeedbacks();
    wx.stopPullDownRefresh();
  },

  // 上拉加载更多
  async onReachBottom() {
    if (this.data.hasMore && !this.data.loading) {
      await this.loadFeedbacks(true);
    }
  }
});

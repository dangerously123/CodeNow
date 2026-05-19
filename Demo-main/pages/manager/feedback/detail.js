// 引入 API
const { feedbackApi, managerApi } = require('../../../utils/api');
const { validatePermission } = require('../../../utils/permission');

// 反馈类型映射
const typeMap = {
  'feature': { text: '功能建议', icon: '💡' },
  'content': { text: '内容错误', icon: '📝' },
  'experience': { text: '使用体验', icon: '😊' },
  'other': { text: '其他问题', icon: '📋' }
};

// 状态映射
const statusMap = {
  'pending': { text: '待处理', color: '#999' },
  'submitted': { text: '待派单', color: '#999' },
  'processing': { text: '处理中', color: '#ff9500' },
  'resolved': { text: '已解决', color: '#52c41a' },
  'closed': { text: '已关闭', color: '#007aff' },
  'completed': { text: '已完成', color: '#52c41a' },
  'assigned': { text: '已派单', color: '#52c41a' },
  'waiting': { text: '待接单', color: '#ff9500' },
  'reviewing': { text: '待验收', color: '#007aff' }
};

// 优先级映射
const priorityMap = {
  'low': { text: '低', color: '#52c41a' },
  'medium': { text: '中', color: '#ff9500' },
  'high': { text: '高', color: '#ff4d4f' }
};

Page({
  data: {
    feedback: null,
    loading: true,
    comments: [],
    showSelectModal: false,
    staffList: [],
    originalStaffList: [],
    selectedStaff: null,
    modalTitle: '',
    searchKeyword: '',
    currentPage: 1,
    pageSize: 10,
    sortBy: 'name',
    sortOrder: 'asc'
  },

  onLoad(options) {
    // 隐藏首页按钮（小房子）
    wx.hideHomeButton();
    // 权限检查
    if (!validatePermission('/pages/manager/feedback/detail')) {
      return;
    }
    
    console.log('反馈详情页面加载', options);
    const feedbackId = options.id;
    if (feedbackId) {
      this.setData({ currentFeedbackId: feedbackId });
      this.loadFeedbackDetail(feedbackId);
      this.loadStaffList();
    }
  },

  // 加载反馈详情
  async loadFeedbackDetail(feedbackId) {
    this.setData({ loading: true });
    
    try {
      const response = await feedbackApi.getProblemFeedbackDetail(feedbackId);
      console.log('反馈详情响应:', response);
      
      const feedback = response;
      const typeInfo = typeMap[feedback.type] || { text: feedback.type, icon: '📋' };
      const statusInfo = statusMap[feedback.status] || { text: feedback.status, color: '#999' };
      const priorityInfo = priorityMap[feedback.priority] || { text: feedback.priority, color: '#999' };
      
      // 转换媒体文件URL为完整URL
      const { BASE_URL } = require('../../../env.js');
      const normalizeMediaUrl = (url) => {
        if (!url) return url;
        if (url.startsWith('/')) return BASE_URL + url;
        if (BASE_URL.startsWith('https://') && url.startsWith('http://')) {
          return url.replace(/^http:\/\//, 'https://');
        }
        return url;
      };
      const mediaFiles = feedback.media_files?.map(file => ({
        ...file,
        file_url: normalizeMediaUrl(file.file_url),
        thumbnail_url: normalizeMediaUrl(file.thumbnail_url)
      })) || [];
      
      const formattedFeedback = {
        id: feedback.id,
        feedbackNo: feedback.feedback_no,
        type: feedback.type,
        typeText: typeInfo.text,
        typeIcon: typeInfo.icon,
        title: feedback.title,
        description: feedback.description,
        contactInfo: feedback.contact_info,
        status: feedback.status,
        statusText: statusInfo.text,
        statusColor: statusInfo.color,
        priority: feedback.priority,
        priorityText: priorityInfo.text,
        priorityColor: priorityInfo.color,
        createdAt: feedback.created_at,
        updatedAt: feedback.updated_at,
        assigneeId: feedback.assignee_id,
        assignedAt: feedback.assigned_at,
        solution: feedback.solution,
        completedAt: feedback.completed_at,
        mediaFiles: mediaFiles,
        comments: feedback.comments || []
      };
      
      this.setData({
        feedback: formattedFeedback,
        loading: false
      });
    } catch (error) {
      console.error('加载反馈详情失败:', error);
      this.setData({ loading: false });
      wx.showToast({ title: '加载失败，请重试', icon: 'none' });
    }
  },

  // 预览图片
  previewImage(e) {
    const current = e.currentTarget.dataset.url;
    const mediaFiles = this.data.feedback.mediaFiles || [];
    const imageUrls = mediaFiles
      .filter(item => item.media_type === 'image' || !item.media_type)
      .map(item => item.file_url);
    
    wx.previewImage({
      current: current,
      urls: imageUrls
    });
  },

  // 播放视频
  playVideo(e) {
    const url = e.currentTarget.dataset.url;
    console.log('播放视频:', url);
    
    if (!url) {
      wx.showToast({ title: '视频URL为空', icon: 'none' });
      return;
    }
    
    // 直接跳转到视频播放页面
    wx.navigateTo({
      url: `/pages/video-player/video-player?url=${encodeURIComponent(url)}`
    });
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

  // 返回反馈管理列表页面
  goBack() {
    wx.redirectTo({
      url: '/pages/manager/feedback/index'
    });
  },

  // 加载人员列表（用于指派/改派）
  async loadStaffList() {
    try {
      const res = await managerApi.getManageData();
      const staffList = res.staff_list || [];
      this.setData({ 
        originalStaffList: staffList
      });
      // 执行搜索和排序
      this.filterAndSortStaffList();
    } catch (error) {
      console.error('加载人员列表失败:', error);
    }
  },

  // 搜索和排序人员列表
  filterAndSortStaffList() {
    let filteredList = [...this.data.originalStaffList];
    
    // 标准化人员数据格式
    filteredList = filteredList.map(staff => {
      return {
        id: staff.id || staff.value,
        name: staff.name || staff.nickname || staff.label,
        department: staff.department || '',
        phone: staff.phone || staff.mobile || staff.contact_phone || ''
      };
    });
    
    // 搜索过滤
    if (this.data.searchKeyword) {
      const keyword = this.data.searchKeyword.toLowerCase();
      filteredList = filteredList.filter(staff => {
        return (staff.name && staff.name.toLowerCase().includes(keyword)) ||
               (staff.phone && staff.phone.toLowerCase().includes(keyword)) ||
               (staff.department && staff.department.toLowerCase().includes(keyword));
      });
    }
    
    // 排序
    filteredList.sort((a, b) => {
      let aValue = a[this.data.sortBy] || '';
      let bValue = b[this.data.sortBy] || '';
      
      if (typeof aValue === 'string') {
        aValue = aValue.toLowerCase();
        bValue = bValue.toLowerCase();
      }
      
      if (aValue < bValue) {
        return this.data.sortOrder === 'asc' ? -1 : 1;
      }
      if (aValue > bValue) {
        return this.data.sortOrder === 'asc' ? 1 : -1;
      }
      return 0;
    });
    
    // 分页处理
    const startIndex = (this.data.currentPage - 1) * this.data.pageSize;
    const endIndex = startIndex + this.data.pageSize;
    const paginatedList = filteredList.slice(startIndex, endIndex);
    
    this.setData({
      staffList: paginatedList,
      totalStaff: filteredList.length
    });
  },

  // 处理搜索输入
  handleSearchInput(e) {
    const keyword = e.detail.value;
    this.setData({
      searchKeyword: keyword,
      currentPage: 1
    });
    this.filterAndSortStaffList();
  },

  // 处理排序
  handleSort(e) {
    const sortBy = e.currentTarget.dataset.sortBy;
    let sortOrder = this.data.sortOrder;
    
    if (sortBy === this.data.sortBy) {
      // 切换排序顺序
      sortOrder = sortOrder === 'asc' ? 'desc' : 'asc';
    } else {
      // 新的排序字段，默认升序
      sortOrder = 'asc';
    }
    
    this.setData({
      sortBy,
      sortOrder,
      currentPage: 1
    });
    this.filterAndSortStaffList();
  },

  // 处理分页
  handlePageChange(e) {
    const currentPage = e.currentTarget ? e.currentTarget.dataset.current : e.detail.current;
    this.setData({
      currentPage: parseInt(currentPage)
    });
    this.filterAndSortStaffList();
  },

  // 处理指派操作
  handleAssign() {
    wx.showModal({
      title: '确认指派',
      content: '确定要指派此反馈问题吗？',
      success: (res) => {
        if (res.confirm) {
          this.setData({
            showSelectModal: true,
            selectedStaff: null,
            modalTitle: '指派',
            currentAction: { id: 'assign' }
          });
        }
      }
    });
  },

  // 处理催办操作
  async handleUrge() {
    try {
      wx.showLoading({ title: '发送催办...' });
      // 催办操作：将状态更新为处理中
      await feedbackApi.updateProblemFeedbackStatus(this.data.currentFeedbackId, 'processing');
      wx.hideLoading();
      wx.showToast({ title: '已催办', icon: 'success' });
      this.loadFeedbackDetail(this.data.currentFeedbackId);
    } catch (error) {
      wx.hideLoading();
      wx.showToast({ title: '催办失败', icon: 'none' });
    }
  },

  // 处理改派操作
  handleReassign() {
    wx.showModal({
      title: '确认改派',
      content: '确定要改派此反馈问题吗？',
      success: (res) => {
        if (res.confirm) {
          this.setData({
            showSelectModal: true,
            selectedStaff: null,
            modalTitle: '改派',
            currentAction: { id: 'reassign' }
          });
        }
      }
    });
  },

  // 关闭选择弹窗
  closeSelectModal() {
    this.setData({
      showSelectModal: false,
      currentAction: null,
      selectedStaff: null
    });
  },

  // 选择人员
  selectStaff(e) {
    const staffId = e.currentTarget.dataset.id;
    const staffName = e.currentTarget.dataset.name || '';
    
    // 显示确认选择的弹窗
    wx.showModal({
      title: '确认选择',
      content: `确定要选择 ${staffName} 吗？`,
      success: (res) => {
        if (res.confirm) {
          this.setData({ selectedStaff: staffId });
          console.log('选择人员:', staffId, staffName);
        }
      }
    });
  },

  // 确认选择（指派/改派）
  async confirmSelect() {
    if (!this.data.selectedStaff) {
      wx.showToast({ title: '请选择人员', icon: 'none' });
      return;
    }

    try {
      wx.showLoading({ title: '处理中...' });
      
      // 找到选中的人员信息
      const selectedStaffInfo = this.data.originalStaffList.find(staff => 
        staff.id === this.data.selectedStaff || staff.value === this.data.selectedStaff
      );
      const staffName = selectedStaffInfo?.name || selectedStaffInfo?.nickname || selectedStaffInfo?.label || '工作人员';
      
      // 无论是指派还是改派，都使用分配接口
      await feedbackApi.assignProblemFeedback(this.data.currentFeedbackId, this.data.selectedStaff);
      
      wx.hideLoading();
      wx.showToast({ 
        title: `已成功${this.data.currentAction.id === 'assign' ? '指派' : '改派'}给${staffName}`, 
        icon: 'success',
        duration: 2000
      });
      this.closeSelectModal();
      this.loadFeedbackDetail(this.data.currentFeedbackId);
    } catch (error) {
      wx.hideLoading();
      console.error('分配操作失败:', error);
      wx.showToast({ 
        title: '操作失败，请重试', 
        icon: 'none',
        duration: 2000
      });
    }
  }
});

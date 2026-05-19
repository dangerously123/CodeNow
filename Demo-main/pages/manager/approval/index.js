// 引入 API
const { managerApi, feedbackApi } = require('../../../utils/api');
const { post } = require('../../../utils/request');

Page({
  data: {
    // 当前选中的标签
    currentTab: 'all',
    // 状态标签（带统计数字）
    statusTabs: [
      { key: 'all', label: '全部', count: 0 },
      { key: 'pending', label: '待审批', count: 0 },
      { key: 'processing', label: '进行中', count: 0 },
      { key: 'completed', label: '已完成', count: 0 }
    ],
    // 问题列表
    feedbackList: [],
    // 加载状态
    loading: false,
    // 当前展开的问题详情
    currentFeedbackDetail: null,
    // 操作弹窗显示状态
    showActionModal: false,
    // 当前操作配置
    currentAction: null,
    // 驳回原因
    rejectReason: '',
    // 当前操作的问题ID
    currentFeedbackId: null,
    // 转交/指派弹窗显示状态
    showSelectModal: false,
    // 人员列表
    staffList: [],
    // 原始人员列表（用于搜索和排序）
    originalStaffList: [],
    // 选中的人员（支持多选）
    selectedStaff: [],
    // 弹窗标题
    modalTitle: '',
    // 搜索关键词
    searchKeyword: '',
    // 当前页码
    currentPage: 1,
    // 每页显示数量
    pageSize: 10,
    // 排序方式
    sortBy: 'name',
    // 排序顺序
    sortOrder: 'asc'
  },

  onLoad() {
    // 隐藏首页按钮（小房子）
    wx.hideHomeButton();
    // 权限检查
    this.checkPermission();
  },

  // 权限检查
  checkPermission() {
    const userInfo = wx.getStorageSync('userInfo') || {};
    let role = userInfo.role || '';
    
    // 将admin角色统一修改为manager
    if (role === 'admin') {
      role = 'manager';
    }
    
    // 只有管理员角色可以访问此页面
    const adminRoles = ['manager', 'director', 'section_chief'];
    if (!adminRoles.includes(role)) {
      wx.showToast({
        title: '权限不足，无法访问此页面',
        icon: 'none',
        duration: 2000
      });
      
      // 延迟跳转，确保用户看到提示
      setTimeout(() => {
        // 根据用户角色跳转到对应页面
        const roleRoutes = {
          'resident': '/pages/index/index',
          'staff': '/pages/worker/task/index'
        };
        
        const targetUrl = roleRoutes[role] || '/pages/index/index';
        wx.redirectTo({ url: targetUrl });
      }, 1000);
      return;
    }
    
    // 权限验证通过，加载数据
    this.loadApprovalList();
    this.loadStaffList();
  },

  onShow() {
    this.loadApprovalList();
  },

  // 切换标签
  switchTab(e) {
    const key = e.currentTarget.dataset.key;
    this.setData({ currentTab: key });
    this.loadApprovalList();
  },

  // 格式化时间，去除字母T
  formatDateTime(dateString) {
    if (!dateString) return '';
    return dateString.replace('T', ' ').replace(/\.\d+Z?$/, '');
  },

  // 加载审批列表 - 使用 managerApi 获取所有用户提交的问题
  async loadApprovalList() {
    this.setData({ loading: true });

    try {
      // 调用后端接口获取审批列表和统计信息
      const res = await managerApi.getApprovalList(this.data.currentTab);
      console.log('审批列表接口返回:', res);
      
      // 更新统计数字
      if (res.stats) {
        console.log('统计数据:', res.stats);
        const statusTabs = this.data.statusTabs.map(tab => {
          // 后端返回的字段名: all, pending, processing, completed
          const count = res.stats[tab.key] || 0;
          return { ...tab, count };
        });
        this.setData({ statusTabs });
      }
      
      // 处理问题数据 - 后端返回格式: { list: [...], stats: {...} }
      let rawData = res.list || res.data || [];
      
      console.log('处理后的数据:', rawData);
      
      const feedbackList = rawData.map(item => {
        // 处理 status_style 对象（后端使用驼峰命名）
        const statusStyle = item.statusStyle || item.status_style || {};
        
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
        const media_files = item.media_files?.map(file => ({
          ...file,
          file_url: normalizeMediaUrl(file.file_url),
          thumbnail_url: normalizeMediaUrl(file.thumbnail_url),
          // 统一duration字段，支持多种后端返回格式
          duration: file.duration || file.length || file.audio_duration || 0
        })) || [];
        
        // 构建位置显示文本（优先使用 room 字段）
          let locationDisplay = '';
          if (item.room) {
            // 如果有房间号，使用房间号作为位置
            locationDisplay = item.room;
          } else if (item.location_display) {
            locationDisplay = item.location_display;
          } else if (item.location) {
            locationDisplay = item.location;
          } else if (item.public_area_name) {
            // 如果是公共区域，显示公共区域名称
            locationDisplay = item.public_area_name;
          }
          
          // 获取后端返回的操作列表
          const existingActions = item.actions || [];
          const existingDetailActions = item.detail_actions || item.actions || [];
          
          // 查看详情按钮（所有状态都显示）
          const viewAction = {
            id: 'view',
            label: '查看详情',
            description: '查看完整工单信息',
            icon: 'eye',
            type: 'primary'
          };
          
          // 回复按钮（所有状态都显示）
          const replyAction = {
            id: 'reply',
            label: '回复',
            description: '回复用户反馈',
            icon: 'message',
            type: 'primary'
          };
          
          // 确保查看详情和回复按钮始终存在
          const hasViewAction = existingDetailActions.some(a => a.id === 'view');
          const hasReplyAction = existingDetailActions.some(a => a.id === 'reply');
          
          let updatedDetailActions = [...existingDetailActions];
          if (!hasViewAction) {
            updatedDetailActions.push(viewAction);
          }
          if (!hasReplyAction) {
            updatedDetailActions.push(replyAction);
          }
          
          return {
            ...item,
            // 使用转换后的媒体文件列表
            media_files: media_files,
            // 使用后端提供的状态显示文本
            statusDisplay: item.status_display || item.statusDisplay || this.getStatusDisplay(item.status),
            // 使用后端提供的状态样式 - 展开为单独字段供 WXML 使用（驼峰命名）
            statusStyleBgColor: statusStyle.bgColor || statusStyle.bg_color || '#f0f0f0',
            statusStyleColor: statusStyle.color || '#666',
            statusStyleTextColor: statusStyle.textColor || statusStyle.text_color || '#666',
            statusStyleTagStyle: statusStyle.tagStyle || statusStyle.tag_style || 'default',
            // 使用后端提供的类型显示文本
            typeDisplay: item.type_display || item.type,
            // 使用 room 字段优先的位置显示文本
            locationDisplay: locationDisplay || '未填写位置',
            // 确保 actions 和 detail_actions 存在
            actions: existingActions,
            detailActions: updatedDetailActions,
            // 格式化时间字段，去除字母T
            created_at: this.formatDateTime(item.created_at),
            completed_at: this.formatDateTime(item.completed_at),
            updated_at: this.formatDateTime(item.updated_at)
          };
      });

      // 排序：待分派和审核的订单在上，已完成的订单在下
      feedbackList.sort((a, b) => {
        // 定义状态优先级
        const statusPriority = {
          'submitted': 1,
          'pending': 1,
          'assigned': 1,
          'processing': 2,
          'pending_review': 2,
          'rejected': 3,
          'completed': 4
        };
        
        // 获取两个订单的优先级
        const priorityA = statusPriority[a.status] || 999;
        const priorityB = statusPriority[b.status] || 999;
        
        // 按优先级排序
        if (priorityA !== priorityB) {
          return priorityA - priorityB;
        }
        
        // 优先级相同时，按创建时间倒序排序
        const timeA = new Date(a.created_at || a.createdAt).getTime();
        const timeB = new Date(b.created_at || b.createdAt).getTime();
        return timeB - timeA;
      });

      this.setData({
        feedbackList: feedbackList,
        loading: false
      });
    } catch (error) {
      console.error('加载审批列表失败:', error);
      this.setData({ loading: false });
      wx.showToast({ title: '加载失败', icon: 'none' });
    }
  },

  // 获取状态显示文本
  getStatusDisplay(status) {
    const statusMap = {
      'submitted': '待派单',
      'pending': '待审批',
      'assigned': '已派单',
      'processing': '处理中',
      'pending_review': '待审核',
      'completed': '已完成',
      'rejected': '已驳回',
      'waiting': '待接单',
      'reviewing': '待验收',
      'resolved': '已解决',
      'closed': '已关闭'
    };
    return statusMap[status] || status;
  },

  // 获取状态样式类名
  getStatusClass(status) {
    const classMap = {
      'submitted': 'submitted',
      'pending': 'pending',
      'assigned': 'assigned',
      'processing': 'processing',
      'pending_review': 'pending-review',
      'completed': 'completed',
      'rejected': 'rejected'
    };
    return classMap[status] || 'submitted';
  },

  // 加载人员列表（用于转交/指派）
  async loadStaffList() {
    try {
      const res = await managerApi.getManageData();
      const staffList = res.staff_list || [];
      this.setData({ 
        staffList: staffList,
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
        phone: staff.phone || staff.mobile || staff.contact_phone || '',
        role: staff.role || ''
      };
    });
    
    // 过滤角色：只保留维修工作人员角色
    filteredList = filteredList.filter(staff => {
      return staff.role === 'staff_maintenance';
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

  // 展开/收起卡片 - 同时加载详情
  async toggleExpand(e) {
    const feedbackId = e.currentTarget.dataset.id;
    const feedbackList = this.data.feedbackList.map(item => {
      if (item.id === feedbackId) {
        // 如果正在展开，加载详情
        if (!item.expanded) {
          this.loadFeedbackDetail(feedbackId);
        }
        return { ...item, expanded: !item.expanded };
      }
      // 关闭其他展开的卡片
      return { ...item, expanded: false };
    });
    this.setData({ feedbackList });
  },

  // 加载工单详情
  async loadFeedbackDetail(feedbackId) {
    try {
      const res = await managerApi.getApprovalDetail(feedbackId);
      console.log('工单详情:', res);
      
      // 加载评论数据
      let comments = [];
      try {
        comments = await feedbackApi.getFeedbackComments(feedbackId);
        console.log('工单评论:', comments);
      } catch (error) {
        console.error('加载评论失败:', error);
      }
      
      // 更新当前问题的详情数据
      const feedbackList = this.data.feedbackList.map(item => {
        if (item.id === feedbackId) {
          // 保留原有的 actions（从列表接口获取的）
          const existingActions = item.actions || [];
          return { 
            ...item, 
            // 合并详情数据
            ...res,
            // 添加评论数据
            comments: comments,
            // 优先使用列表接口返回的 actions，如果没有则使用详情接口的
            actions: existingActions.length > 0 ? existingActions : (res.actions || res.availableActions || [])
          };
        }
        return item;
      });
      this.setData({ 
        feedbackList,
        currentFeedbackDetail: res,
        currentFeedbackId: feedbackId
      });
    } catch (error) {
      console.error('加载工单详情失败:', error);
    }
  },

  // 拨打电话
  makeCall(e) {
    const phone = e.currentTarget.dataset.phone;
    wx.makePhoneCall({
      phoneNumber: phone
    });
  },

  // 预览图片
  previewImage(e) {
    const currentUrl = e.currentTarget.dataset.url;
    const feedbackId = e.currentTarget.dataset.feedbackId;
    const feedback = this.data.feedbackList.find(item => item.id === feedbackId);
    
    const mediaFiles = feedback && feedback.media_files || [];
    const imageUrls = mediaFiles
      .filter(m => m.media_type === 'image' || !m.media_type)
      .map(m => m.file_url);
    
    wx.previewImage({
      current: currentUrl,
      urls: imageUrls.length > 0 ? imageUrls : [currentUrl]
    });
  },

  // 视频播放错误处理
  onVideoError(e) {
    const index = e.currentTarget.dataset.index;
    console.error('视频播放失败:', e.detail);
    
    wx.showModal({
      title: '视频播放失败',
      content: '该视频无法播放，请尝试重新加载或检查网络',
      showCancel: false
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

  // 处理操作按钮点击 - 根据后端返回的 action 配置处理
  handleAction(e) {
    const action = e.currentTarget.dataset.action;
    const feedbackId = e.currentTarget.dataset.id;
    
    this.setData({ currentFeedbackId: feedbackId });
    
    switch (action.id) {
      case 'approve':
        this.handleApprove();
        break;
      case 'reject':
        this.handleReject(action);
        break;
      case 'transfer':
        this.handleTransfer(action);
        break;
      case 'assign':
        this.handleAssign(action);
        break;
      case 'urge':
        this.handleUrge();
        break;
      case 'reassign':
        this.handleReassign(action);
        break;
      case 'reply':
        this.handleReply(action);
        break;
      case 'view':
      case 'eye':
        // 处理查看操作，跳转到工单详情页面
        wx.navigateTo({
          url: `/pages/feedback-detail/feedback-detail?id=${feedbackId}`,
          success: () => {
            console.log('成功跳转到工单详情页面');
          },
          fail: (err) => {
            console.error('跳转工单详情页面失败:', err);
            wx.showToast({
              title: '跳转失败',
              icon: 'none'
            });
          }
        });
        break;
      default:
        wx.showToast({ title: '未知操作', icon: 'none' });
    }
  },

  // 处理回复操作
  handleReply(action) {
    this.setData({
      showActionModal: true,
      currentAction: action,
      rejectReason: '',
      modalTitle: action.label || '回复'
    });
  },

  // 确认回复
  async confirmReply() {
    if (!this.data.rejectReason.trim()) {
      wx.showToast({ title: '请输入回复内容', icon: 'none' });
      return;
    }

    try {
      wx.showLoading({ title: '发送中...' });
      await feedbackApi.addComment(this.data.currentFeedbackId, this.data.rejectReason);
      wx.hideLoading();
      wx.showToast({ title: '回复成功', icon: 'success' });
      this.closeActionModal();
      this.loadApprovalList();
    } catch (error) {
      console.error('回复操作失败:', error);
      wx.hideLoading();
      wx.showToast({ title: '操作失败', icon: 'none' });
    }
  },

  // 处理通过操作
  handleApprove() {
    wx.showModal({
      title: '确认通过',
      content: '确定要通过此申请吗？',
      success: async (res) => {
        if (res.confirm) {
          try {
            wx.showLoading({ title: '处理中...' });
            await managerApi.approvalAction(this.data.currentFeedbackId, 'approve');
            wx.hideLoading();
            wx.showToast({ title: '已通过', icon: 'success' });
            this.loadApprovalList();
          } catch (error) {
            wx.hideLoading();
            wx.showToast({ title: '操作失败', icon: 'none' });
          }
        }
      }
    });
  },

  // 处理驳回操作
  handleReject(action) {
    this.setData({
      showActionModal: true,
      currentAction: action,
      rejectReason: '',
      modalTitle: action.label || '驳回'
    });
  },

  // 处理转交操作
  handleTransfer(action) {
    this.setData({
      showSelectModal: true,
      currentAction: action,
      selectedStaff: null,
      modalTitle: action.label || '转交',
      staffList: action.select_options || this.data.staffList
    });
  },

  // 处理指派操作
  handleAssign(action) {
    this.setData({
      showSelectModal: true,
      currentAction: action,
      selectedStaff: null,
      modalTitle: action.label || '指派',
      staffList: action.select_options || this.data.staffList
    });
  },

  // 处理催办操作
  async handleUrge() {
    try {
      wx.showLoading({ title: '发送催办...' });
      await managerApi.approvalAction(this.data.currentFeedbackId, 'urge');
      wx.hideLoading();
      wx.showToast({ title: '已催办', icon: 'success' });
    } catch (error) {
      wx.hideLoading();
      wx.showToast({ title: '催办失败', icon: 'none' });
    }
  },

  // 处理转派操作
  handleReassign(action) {
    this.setData({
      showSelectModal: true,
      currentAction: action,
      selectedStaff: null,
      modalTitle: action.label || '转派',
      staffList: action.select_options || this.data.staffList
    });
  },

  // 关闭操作弹窗
  closeActionModal() {
    this.setData({
      showActionModal: false,
      currentAction: null,
      rejectReason: ''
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

  // 输入驳回原因
  onRejectReasonInput(e) {
    this.setData({ rejectReason: e.detail.value });
  },

  // 确认操作（驳回或回复）
  async confirmReject() {
    const action = this.data.currentAction;
    const actionId = action.id;
    
    if (!this.data.rejectReason.trim()) {
      const placeholder = actionId === 'reply' ? '请输入回复内容' : '请输入驳回原因';
      wx.showToast({ title: placeholder, icon: 'none' });
      return;
    }

    try {
      wx.showLoading({ title: '处理中...' });
      
      if (actionId === 'reply') {
        // 回复操作：只添加评论，不更新状态（避免自动派单）
        await feedbackApi.addComment(this.data.currentFeedbackId, this.data.rejectReason);
        wx.hideLoading();
        wx.showToast({ title: '回复成功', icon: 'success' });
      } else {
        // 驳回操作使用审批接口
        await managerApi.approvalAction(
          this.data.currentFeedbackId,
          'reject',
          { reason: this.data.rejectReason }
        );
        wx.hideLoading();
        wx.showToast({ title: '已驳回', icon: 'success' });
      }
      
      this.closeActionModal();
      this.loadApprovalList();
    } catch (error) {
      console.error('操作失败:', error);
      wx.hideLoading();
      wx.showToast({ title: '操作失败', icon: 'none' });
    }
  },

  // 选择人员
  selectStaff(e) {
    const staffId = e.currentTarget.dataset.id;
    this.setData({ selectedStaff: staffId });
  },

  // 确认选择（转交/指派/转派）
  async confirmSelect() {
    if (!this.data.selectedStaff) {
      wx.showToast({ title: '请选择人员', icon: 'none' });
      return;
    }

    const action = this.data.currentAction;
    const actionType = action.id; // transfer, assign, reassign
    
    try {
      wx.showLoading({ title: '处理中...' });
      
      // 构建请求参数
      let params = {};
      if (actionType === 'transfer') {
        params.transfer_to = this.data.selectedStaff;
      } else if (actionType === 'assign') {
        params.assign_to = this.data.selectedStaff;
      } else if (actionType === 'reassign') {
        params.reassign_to = this.data.selectedStaff;
      }
      
      await managerApi.approvalAction(
        this.data.currentFeedbackId, 
        actionType,
        params
      );
      wx.hideLoading();
      wx.showToast({ title: '操作成功', icon: 'success' });
      this.closeSelectModal();
      this.loadApprovalList();
    } catch (error) {
      wx.hideLoading();
      wx.showToast({ title: '操作失败', icon: 'none' });
    }
  },

  // 跳转到看板页面
  goToDashboard() {
    wx.redirectTo({
      url: '/pages/manager/dashboard/index'
    });
  },

  // 跳转到管理页面
  goToAdmin() {
    wx.redirectTo({
      url: '/pages/manager/manage/index'
    });
  },

});

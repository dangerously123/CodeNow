// 工作人员首页 - 任务列表
const { staffApi } = require('../../../utils/api');
const { validatePermission } = require('../../../utils/permission');
const { getSocketInstance } = require('../../../utils/socket');

// 状态筛选选项
const statusTabs = [
  { key: 'all', label: '全部', tab: 'all' },
  { key: 'pending', label: '待接单', tab: 'pending' },
  { key: 'processing', label: '进行中', tab: 'processing' },
  { key: 'completed', label: '已完成', tab: 'completed' },
  { key: 'rejected', label: '已驳回', tab: 'rejected' }
];

Page({
  data: {
    // 当前选中的标签
    currentTab: 'all',
    statusTabs: statusTabs,
    // 标签数量统计
    tabCounts: {
      all: 0,
      pending: 0,
      processing: 0,
      completed: 0,
      rejected: 0
    },
    // 今日统计
    todayStats: {
      pendingCount: 0,
      processingCount: 0,
      completedCount: 0
    },
    // 工单列表
    orderList: [],
    // 加载状态
    loading: false,
    // 快捷入口
    quickActions: [
      { icon: '📋', label: '待接单', action: 'pending' },
      { icon: '🔧', label: '进行中', action: 'processing' },
      { icon: '✅', label: '已完成', action: 'completed' }
    ],
    // 排序方式
    sortBy: 'created_at', // created_at, priority
    sortOrder: 'desc', // asc, desc
    // 新任务通知
    newTaskNotification: false,
    // WebSocket连接
    socket: null,
    // 用户角色
    userRole: ''
  },

  onLoad() {
    console.log('工作人员首页加载');
    // 权限检查
    if (!validatePermission('/pages/worker/task/index')) {
      return;
    }
    
    // 获取用户角色
    const userInfo = wx.getStorageSync('userInfo');
    if (userInfo && userInfo.role) {
      this.setData({ userRole: userInfo.role });
    }
    
    // 权限验证通过，加载数据
    this.loadHomeData();
    // 设置WebSocket连接
    this.setupSocket();
  },

  onShow() {
    // 页面显示时刷新数据
    this.loadHomeData();
  },

  // 设置WebSocket连接
  setupSocket() {
    const socket = getSocketInstance();
    
    // 连接WebSocket
    socket.connect()
      .then(() => {
        console.log('WebSocket连接成功');
        
        // 加入工作人员房间
        socket.send('join_staff_room', {
          staff_id: wx.getStorageSync('userInfo')?.id
        });

        // 监听新任务
        socket.on('new_task_assigned', (data) => {
          console.log('收到新任务:', data);
          // 显示新任务通知
          this.setData({ newTaskNotification: true });
          // 播放提示音
          this.playNotificationSound();
          // 刷新任务列表
          this.loadHomeData();
        });

        // 监听任务状态变化
        socket.on('task_status_change', (data) => {
          console.log('任务状态变化:', data);
          // 刷新任务列表
          this.loadHomeData();
        });

        // 监听工单被驳回
        socket.on('task_rejected', (data) => {
          console.log('工单被驳回:', data);
          // 显示驳回通知
          wx.showToast({
            title: `工单 ${data.feedback_no} 被驳回`,
            icon: 'none',
            duration: 3000
          });
          // 刷新任务列表
          this.loadHomeData();
        });
      })
      .catch(error => {
        console.error('WebSocket连接失败:', error);
      });

    this.setData({ socket });
  },

  // 播放通知音
  playNotificationSound() {
    // 播放系统提示音
    wx.playVoice({
      filePath: 'https://res.wx.qq.com/voice/getvoice?mediaid=MzAwMTAxMDk2Ml8yNjQ5NTMyNTM1'
    });
  },

  // 关闭新任务通知
  closeNotification() {
    this.setData({ newTaskNotification: false });
  },

  // 加载首页数据
  async loadHomeData() {
    this.setData({ loading: true });
    try {
      // 并行请求数据 - 与loadOrders保持一致的数据源
      const [homeData, problemFeedbacksResponse, allOrdersResult] = await Promise.all([
        staffApi.getHomeData(),
        staffApi.getAssignedProblemFeedbacks(),
        staffApi.getOrders('all')
      ]);
      
      console.log('首页数据:', homeData);
      console.log('问题反馈数据:', problemFeedbacksResponse);
      console.log('所有工单数据:', allOrdersResult);
      
      // 从响应中提取问题反馈列表
      const problemFeedbacks = problemFeedbacksResponse.items || [];
      
      // 格式化工单数据
      const formattedOrders = this.formatOrders(allOrdersResult.list || []);
      
      // 格式化问题反馈数据
      const formattedProblemFeedbacks = this.formatProblemFeedbacks(problemFeedbacks);
      
      // 合并所有工单
      const allOrders = [...formattedOrders, ...formattedProblemFeedbacks];
      
      // 计算各标签的数量
      const tabCounts = {
        // 全部：当前登录账号有权限查看的历史所有"维修工单"与"反馈问题"两类任务的总和
        all: allOrders.length,
        // 待接单：新工单 + 待处理的问题反馈
        pending: formattedOrders.filter(f => f.status === 'pending').length + formattedProblemFeedbacks.filter(f => f.status === 'pending').length,
        // 进行中：已派单或处理中的工单 + 处理中的问题反馈
        processing: formattedOrders.filter(f => f.status === 'assigned' || f.status === 'processing').length + formattedProblemFeedbacks.filter(f => f.status === 'processing').length,
        // 已完成：已完成或待验收的工单 + 已解决或已关闭的问题反馈
        completed: formattedOrders.filter(f => f.status === 'completed' || f.status === 'pending_review').length + formattedProblemFeedbacks.filter(f => f.status === 'resolved' || f.status === 'closed').length,
        // 已驳回：被驳回的工单
        rejected: formattedOrders.filter(f => f.status === 'rejected').length
      };
      
      // 根据当前标签筛选工单
      let filteredOrders = allOrders;
      if (this.data.currentTab !== 'all') {
        filteredOrders = allOrders.filter(order => {
          if (order.isProblemFeedback) {
            const statusMap = {
              pending: ['pending'],
              processing: ['processing'],
              completed: ['resolved', 'closed'],
              rejected: []
            };
            return statusMap[this.data.currentTab]?.includes(order.status) || false;
          } else {
            const statusMap = {
              pending: ['pending'],
              processing: ['assigned', 'processing'],
              completed: ['completed', 'pending_review'],
              rejected: ['rejected']
            };
            return statusMap[this.data.currentTab]?.includes(order.status) || false;
          }
        });
      }
      
      // 排序工单
      const sortedOrders = this.sortOrders(filteredOrders);
      
      this.setData({
        todayStats: {
          pendingCount: homeData.today_stats?.pending_accept || 0,
          processingCount: homeData.today_stats?.processing || 0,
          rejectedCount: homeData.today_stats?.rejected || 0,
          completedCount: homeData.today_stats?.completed_today || 0
        },
        tabCounts: tabCounts,
        orderList: sortedOrders,
        loading: false
      });
    } catch (error) {
      console.error('加载首页数据失败:', error);
      this.setData({ loading: false });
      wx.showToast({ title: '加载失败', icon: 'none' });
    }
  },

  // 切换状态标签
  async switchTab(e) {
    const tabKey = e.currentTarget.dataset.key;
    this.setData({ currentTab: tabKey });
    await this.loadOrders(tabKey);
  },

  // 加载工单列表
  async loadOrders(tabKey) {
    this.setData({ loading: true });
    try {
      const currentTab = this.data.statusTabs.find(tab => tab.key === tabKey);
      
      // 并行请求所有工单（使用'all'标签）、问题反馈和首页数据（包含今日统计）
      const [allOrdersResult, problemFeedbacksResponse, homeData] = await Promise.all([
        staffApi.getOrders('all'), // 始终获取所有工单，用于计算tabCounts
        staffApi.getAssignedProblemFeedbacks(),
        staffApi.getHomeData()
      ]);
      
      console.log('所有工单列表:', allOrdersResult);
      console.log('问题反馈数据:', problemFeedbacksResponse);
      console.log('首页数据:', homeData);
      
      // 从响应中提取问题反馈列表
      const problemFeedbacks = problemFeedbacksResponse.items || [];
      
      // 打印问题反馈数据的详细信息
      console.log('问题反馈原始数据:', problemFeedbacks);
      
      // 格式化工单数据
      const formattedOrders = this.formatOrders(allOrdersResult.list || []);
      
      // 格式化问题反馈数据
      const formattedProblemFeedbacks = this.formatProblemFeedbacks(problemFeedbacks);
      
      // 打印格式化后的问题反馈数据
      console.log('格式化后的问题反馈数据:', formattedProblemFeedbacks);
      
      // 合并所有工单
      const allOrders = [...formattedOrders, ...formattedProblemFeedbacks];
      
      // 计算各标签的数量
      const tabCounts = {
        // 全部：当前登录账号有权限查看的历史所有"维修工单"与"反馈问题"两类任务的总和
        all: allOrders.length,
        // 待接单：新工单 + 待处理的问题反馈
        pending: formattedOrders.filter(f => f.status === 'pending').length + formattedProblemFeedbacks.filter(f => f.status === 'pending').length,
        // 进行中：已派单或处理中的工单 + 处理中的问题反馈
        processing: formattedOrders.filter(f => f.status === 'assigned' || f.status === 'processing').length + formattedProblemFeedbacks.filter(f => f.status === 'processing').length,
        // 已完成：已完成或待验收的工单 + 已解决或已关闭的问题反馈
        completed: formattedOrders.filter(f => f.status === 'completed' || f.status === 'pending_review').length + formattedProblemFeedbacks.filter(f => f.status === 'resolved' || f.status === 'closed').length,
        // 已驳回：被驳回的工单
        rejected: formattedOrders.filter(f => f.status === 'rejected').length
      };
      
      // 根据标签筛选工单
      let filteredOrders = allOrders;
      if (currentTab.key !== 'all') {
        filteredOrders = allOrders.filter(order => {
          if (order.isProblemFeedback) {
            // 问题反馈状态映射
            const statusMap = {
              pending: ['pending'],
              processing: ['processing'],
              completed: ['resolved', 'closed'],
              rejected: []
            };
            return statusMap[currentTab.key]?.includes(order.status) || false;
          } else {
            // 普通工单状态映射
            const statusMap = {
              pending: ['pending'],
              processing: ['assigned', 'processing'],
              completed: ['completed', 'pending_review'],
              rejected: ['rejected']
            };
            return statusMap[currentTab.key]?.includes(order.status) || false;
          }
        });
      }
      
      // 排序工单
      const sortedOrders = this.sortOrders(filteredOrders);
      
      this.setData({
        orderList: sortedOrders,
        tabCounts: tabCounts,
        todayStats: {
          pendingCount: homeData.today_stats?.pending_accept || 0,
          processingCount: homeData.today_stats?.processing || 0,
          rejectedCount: homeData.today_stats?.rejected || 0,
          completedCount: homeData.today_stats?.completed_today || 0
        },
        loading: false
      });
    } catch (error) {
      console.error('加载工单列表失败:', error);
      this.setData({ loading: false });
      wx.showToast({ title: '加载失败', icon: 'none' });
    }
  },

  // 格式化工单数据
  formatOrders(orders) {
    return orders.map(item => ({
      id: item.id,
      feedbackNo: item.feedback_no || item.id,
      title: item.title || '无标题',
      description: item.description,
      status: item.status,
      statusDisplay: item.status_display || this.getStatusText(item.status),
      category: item.type,
      categoryDisplay: this.getCategoryText(item.type),
      location: item.location?.address || item.location?.location_text || '未知位置',
      createdAt: item.updated_at || item.created_at_display || item.created_at,
      priority: item.priority,
      contactName: item.contact?.contact_name || item.contact_name || '未知',
      contactPhone: item.contact?.contact_phone || item.contact_phone || '',
      mediaFiles: item.media_files || []
    }));
  },

  // 格式化时间（转换为北京时间）
  formatTime(timeString) {
    if (!timeString) return '';
    
    try {
      const date = new Date(timeString);
      if (isNaN(date.getTime())) {
        return timeString.replace('T', ' ').replace(/\.\d+Z?$/, '');
      }
      
      const year = date.getFullYear();
      const month = String(date.getMonth() + 1).padStart(2, '0');
      const day = String(date.getDate()).padStart(2, '0');
      const hours = String(date.getHours()).padStart(2, '0');
      const minutes = String(date.getMinutes()).padStart(2, '0');
      const seconds = String(date.getSeconds()).padStart(2, '0');
      
      return `${year}-${month}-${day} ${hours}:${minutes}:${seconds}`;
    } catch {
      return timeString.replace('T', ' ').replace(/\.\d+Z?$/, '');
    }
  },

  // 格式化工单数据
  formatOrders(orders) {
    return orders.map(item => ({
      id: item.id,
      feedbackNo: item.feedback_no || item.id,
      title: item.title || '无标题',
      description: item.description,
      status: item.status,
      statusDisplay: item.status_display || this.getStatusText(item.status),
      category: item.type,
      categoryDisplay: this.getCategoryText(item.type),
      location: item.location?.address || item.location?.location_text || '未知位置',
      createdAt: this.formatTime(item.updated_at || item.created_at_display || item.created_at),
      priority: item.priority,
      contactName: item.contact?.contact_name || item.contact_name || '未知',
      contactPhone: item.contact?.contact_phone || item.contact_phone || '',
      mediaFiles: item.media_files || []
    }));
  },

  // 格式化问题反馈数据
  formatProblemFeedbacks(feedbacks) {
    // 确保feedbacks是数组
    const feedbackList = Array.isArray(feedbacks) ? feedbacks : [];
    
    return feedbackList.map(item => {
      console.log('问题反馈item:', item);
      return {
        id: item.id,
        feedbackNo: item.feedback_no || item.id,
        title: item.title || '无标题',
        description: item.description,
        status: item.status,
        statusDisplay: this.getProblemFeedbackStatusText(item.status),
        category: item.type,
        categoryDisplay: this.getProblemFeedbackTypeText(item.type),
        location: '未知位置', // 问题反馈可能没有位置信息
        createdAt: this.formatTime(item.updated_at || item.created_at),
        priority: item.priority,
        contactName: '未知', // 问题反馈可能没有联系人信息
        contactPhone: item.contact_info || '',
        mediaFiles: item.media_files || [],
        isProblemFeedback: true // 标记为问题反馈
      };
    });
  },

  // 获取问题反馈状态文本
  getProblemFeedbackStatusText(status) {
    const statusMap = {
      'pending': '待处理',
      'processing': '处理中',
      'resolved': '已解决',
      'closed': '已关闭'
    };
    return statusMap[status] || status;
  },

  // 获取问题反馈类型文本
  getProblemFeedbackTypeText(type) {
    const typeMap = {
      'feature': '功能建议',
      'content': '内容错误',
      'experience': '使用体验',
      'other': '其他问题'
    };
    return typeMap[type] || type;
  },

  // 排序工单
  sortOrders(orders) {
    return orders.sort((a, b) => {
      // 对于已派单任务，首先按优先级排序
      if (a.status === 'assigned' && b.status === 'assigned') {
        // 按优先级排序
        const priorityMap = { 'low': 1, 'medium': 2, 'high': 3, 'urgent': 4 };
        const priorityA = priorityMap[a.priority] || 1;
        const priorityB = priorityMap[b.priority] || 1;
        
        if (priorityA !== priorityB) {
          return priorityB - priorityA; // 优先级高的在前
        } else {
          // 相同优先级下按派单时间正序排列
          const dateA = new Date(a.assignedAt || a.createdAt);
          const dateB = new Date(b.assignedAt || b.createdAt);
          return dateA - dateB; // 派单时间早的在前
        }
      }
      
      // 默认按创建时间倒序排序
      const dateA = new Date(a.createdAt);
      const dateB = new Date(b.createdAt);
      return dateB - dateA; // 最新的在前
    });
  },

  // 切换排序方式
  toggleSort() {
    const sortOptions = [
      { value: 'created_at', label: '按时间', order: 'desc' },
      { value: 'priority', label: '按优先级', order: 'desc' }
    ];
    
    wx.showActionSheet({
      itemList: sortOptions.map(option => 
        `${option.label} (${this.data.sortBy === option.value ? (this.data.sortOrder === 'desc' ? '降序' : '升序') : '默认'})`
      ),
      success: (res) => {
        const selectedOption = sortOptions[res.tapIndex];
        let sortOrder = selectedOption.order;
        
        // 如果点击的是当前排序方式，则切换顺序
        if (this.data.sortBy === selectedOption.value) {
          sortOrder = this.data.sortOrder === 'asc' ? 'desc' : 'asc';
        }
        
        this.setData({
          sortBy: selectedOption.value,
          sortOrder: sortOrder
        });
        
        // 重新加载并排序工单
        this.loadOrders(this.data.currentTab);
      }
    });
  },

  // 获取状态文本
  getStatusText(status) {
    const statusMap = {
      'submitted': '已提交',
      'pending': '待接单',
      'assigned': '已派单',
      'processing': '进行中',
      'pending_review': '待验收',
      'completed': '已完成',
      'rejected': '已驳回'
    };
    return statusMap[status] || status;
  },

  // 获取分类文本
  getCategoryText(type) {
    const categoryMap = {
      'repair': '水电维修',
      'sanitation': '公共卫生',
      'safety': '安全隐患',
      'road_safety': '道路安全',
      'greening': '绿化养护',
      'equipment': '设备故障',
      'noise': '噪音扰民',
      'other': '其他'
    };
    return categoryMap[type] || type;
  },

  // 点击快捷入口
  onQuickAction(e) {
    const action = e.currentTarget.dataset.action;
    if (action === 'stats') {
      wx.redirectTo({ url: '/pages/worker/stats/index' });
    } else {
      this.setData({ currentTab: action });
      this.loadOrders(action);
    }
  },

  // 点击工单卡片
  onOrderTap(e) {
    const orderId = e.currentTarget.dataset.id;
    const order = this.data.orderList.find(item => item.id === orderId);
    
    if (order && order.isProblemFeedback) {
      // 跳转到问题反馈详情页面
      wx.navigateTo({
        url: `/pages/feedback-detail/feedback-detail?id=${orderId}`
      });
    } else {
      // 跳转到普通工单详情页面
      wx.navigateTo({
        url: `/pages/ticket-detail/ticket-detail?id=${orderId}`
      });
    }
  },

  // 接单操作
  async acceptOrder(e) {
    const orderId = e.currentTarget.dataset.id;
    wx.showModal({
      title: '确认接单',
      content: '是否确认接收此工单？',
      success: async (res) => {
        if (res.confirm) {
          try {
            wx.showLoading({ title: '处理中...' });
            await staffApi.acceptOrder(orderId);
            wx.hideLoading();
            wx.showToast({ title: '接单成功', icon: 'success' });
            // 刷新列表
            this.loadOrders(this.data.currentTab);
          } catch (error) {
            wx.hideLoading();
            wx.showToast({ title: '接单失败', icon: 'none' });
          }
        }
      }
    });
  },

  // 开始处理
  async startProcessing(e) {
    const orderId = e.currentTarget.dataset.id;
    try {
      // 显示加载动画
      wx.showLoading({ title: '处理中...', mask: true });
      // 执行开始处理操作
      await staffApi.startOrder(orderId);
      // 隐藏加载动画
      wx.hideLoading();
      // 显示成功提示
      wx.showToast({ title: '开始处理', icon: 'success', duration: 1500 });
      // 延迟刷新，确保操作完全完成
      setTimeout(() => {
        // 自动刷新页面数据
        this.loadOrders(this.data.currentTab);
      }, 500);
    } catch (error) {
      // 隐藏加载动画
      wx.hideLoading();
      // 显示错误提示
      wx.showToast({ title: '操作失败', icon: 'none' });
      console.error('开始处理失败:', error);
    }
  },

  // 编辑工单
  editOrder(e) {
    const orderId = e.currentTarget.dataset.id;
    wx.navigateTo({
      url: `/pages/report/report?edit=true&id=${orderId}`
    });
  },

  // 拨打电话
  makeCall(e) {
    const phone = e.currentTarget.dataset.phone;
    if (phone) {
      wx.makePhoneCall({ phoneNumber: phone });
    }
  },

  // 下拉刷新
  async onPullDownRefresh() {
    await this.loadHomeData();
    wx.stopPullDownRefresh();
  },

  // 跳转到统计页面
  goToStats() {
    const userInfo = wx.getStorageSync('userInfo');
    if (userInfo && userInfo.role === 'staff_restaurant') {
      wx.showToast({ title: '无权限访问', icon: 'none' });
      return;
    }
    wx.navigateTo({ url: '/pages/worker/stats/index' });
  },

  // 跳转到我的页面
  goToProfile() {
    wx.navigateTo({ url: '/pages/worker/profile/index' });
  },

  // 跳转到服务页面
  goToService() {
    wx.navigateTo({ url: '/pages/service/service' });
  },

  // 跳转到餐厅管理页面 - 仅对餐厅工作人员显示
  goToRestaurant() {
    const userInfo = wx.getStorageSync('userInfo');
    if (userInfo && userInfo.role === 'staff_restaurant') {
      wx.navigateTo({ url: '/pages/worker/restaurant/index' });
    } else {
      wx.showToast({ title: '无权限访问', icon: 'none' });
    }
  }
});

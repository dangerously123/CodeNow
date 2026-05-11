Page({
  data: {
    // 订单状态筛选
    statusFilters: [
      { id: 'all', name: '全部', count: 0 },
      { id: 'pending', name: '待接单', count: 0 },
      { id: 'accepted', name: '已接单', count: 0 },
      { id: 'preparing', name: '备餐中', count: 0 },
      { id: 'delivering', name: '配送中', count: 0 },
      { id: 'completed', name: '已完成', count: 0 }
    ],
    // 当前选中的状态
    activeStatus: 'all',
    // 订单列表
    orders: [],
    // 加载状态
    loading: false,
    // 分页
    page: 1,
    hasMore: true
  },

  onLoad() {
    console.log('订单处理页面加载');
    const userInfo = wx.getStorageSync('userInfo');
    if (!userInfo || !userInfo.role || (userInfo.role !== 'staff' && userInfo.role !== 'staff_restaurant')) {
      wx.showToast({ title: '无权限访问', icon: 'none' });
      setTimeout(() => {
        wx.navigateBack();
      }, 1000);
      return;
    }
    this.loadOrders();
  },

  // 加载订单列表
  loadOrders(forceRefresh = false) {
    if (!forceRefresh && !this.data.hasMore) return;
    
    if (forceRefresh) {
      this.setData({ page: 1, hasMore: true });
    }
    
    this.setData({ loading: true });
    
    // 构建请求参数
    const params = {
      page: this.data.page,
      page_size: 10
    };
    
    if (this.data.activeStatus !== 'all') {
      params.status = this.data.activeStatus;
    }
    
    // 调用API获取数据
    const { restaurantApi } = require('../../../../utils/api');
    restaurantApi.getOrders(params).then(res => {
      console.log('获取订单数据:', res);
      
      let orders = [];
      if (forceRefresh) {
        orders = res.items || [];
      } else {
        orders = [...this.data.orders, ...(res.items || [])];
      }
      
      // 计算各状态的订单数量
      const statusCounts = {
        all: res.total || 0,
        pending: 0,
        accepted: 0,
        preparing: 0,
        delivering: 0,
        completed: 0
      };
      
      orders.forEach(order => {
        if (statusCounts.hasOwnProperty(order.status)) {
          statusCounts[order.status]++;
        }
      });
      
      // 更新状态筛选的数量
      const updatedFilters = this.data.statusFilters.map(filter => ({
        ...filter,
        count: statusCounts[filter.id] || 0
      }));
      
      this.setData({
        orders: orders,
        statusFilters: updatedFilters,
        loading: false,
        hasMore: orders.length < (res.total || 0),
        page: this.data.page + 1
      });
    }).catch(err => {
      console.error('获取订单失败:', err);
      wx.showToast({
        title: '加载失败，请重试',
        icon: 'none'
      });
      this.setData({ loading: false });
    });
  },

  // 返回上一页
  goBack() {
    wx.navigateBack();
  },

  // 选择状态筛选
  selectStatus(e) {
    const statusId = e.currentTarget.dataset.id;
    this.setData({ activeStatus: statusId });
    // 重新加载订单
    this.loadOrders(true);
  },

  // 接单
  acceptOrder(e) {
    const orderId = e.currentTarget.dataset.id;
    this.updateOrderStatus(orderId, 'accepted', '已接单');
  },

  // 开始备餐
  startPreparing(e) {
    const orderId = e.currentTarget.dataset.id;
    this.updateOrderStatus(orderId, 'preparing', '备餐中');
  },

  // 开始配送
  startDelivery(e) {
    const orderId = e.currentTarget.dataset.id;
    this.updateOrderStatus(orderId, 'delivering', '配送中');
  },

  // 完成订单
  completeOrder(e) {
    const orderId = e.currentTarget.dataset.id;
    this.updateOrderStatus(orderId, 'completed', '已完成');
  },

  // 取消订单
  cancelOrder(e) {
    const orderId = e.currentTarget.dataset.id;
    wx.showModal({
      title: '取消订单',
      content: '确定要取消这个订单吗？',
      success: (res) => {
        if (res.confirm) {
          this.updateOrderStatus(orderId, 'cancelled', '已取消');
        }
      }
    });
  },

  // 更新订单状态
  updateOrderStatus(orderId, newStatus, newStatusText) {
    wx.showLoading({ title: '更新中...' });
    
    // 先本地更新，提供即时反馈
    const updatedOrders = this.data.orders.map(order => {
      if (order.id === orderId) {
        return { ...order, status: newStatus, statusText: newStatusText };
      }
      return order;
    });
    
    // 调用API更新状态
    const { restaurantApi } = require('../../../../utils/api');
    restaurantApi.updateOrderStatus(orderId, newStatus).then(() => {
      this.setData({ orders: updatedOrders });
      wx.hideLoading();
      wx.showToast({
        title: '状态更新成功',
        icon: 'success',
        duration: 1500
      });
      // 重新加载数据，确保状态数量更新
      this.loadOrders(true);
    }).catch(err => {
      console.error('更新订单状态失败:', err);
      wx.hideLoading();
      wx.showToast({
        title: '更新失败，请重试',
        icon: 'none'
      });
    });
  },

  // 查看订单详情
  viewOrderDetail(e) {
    const orderId = e.currentTarget.dataset.id;
    wx.navigateTo({
      url: `/pages/worker/restaurant/orders/detail?id=${orderId}`
    });
  },

  // 下拉刷新
  onPullDownRefresh() {
    this.loadOrders(true);
    wx.stopPullDownRefresh();
  },

  // 上拉加载更多
  onReachBottom() {
    if (!this.data.loading && this.data.hasMore) {
      this.loadOrders();
    }
  }
});
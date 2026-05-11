// 引入 API
const { restaurantApi } = require('../../utils/api');

// 订单状态映射
const statusMap = {
  'pending': { text: '待处理', color: '#007aff' },
  'accepted': { text: '已接单', color: '#5856d6' },
  'preparing': { text: '准备中', color: '#ff9500' },
  'delivering': { text: '配送中', color: '#ff9500' },
  'completed': { text: '已完成', color: '#52c41a' },
  'cancelled': { text: '已取消', color: '#999' }
};

// 订单类型映射
const orderTypeMap = {
  'dine_in': { text: '堂食', icon: '🍽️' },
  'takeaway': { text: '外卖', icon: '📦' },
  'delivery': { text: '配送', icon: '🚚' }
};

Page({
  data: {
    // 订单列表
    orders: [],
    // 加载状态
    loading: false,
    // 是否有更多数据
    hasMore: true,
    // 分页参数
    skip: 0,
    limit: 20,
    // 状态筛选
    statusFilter: 'all'
  },

  onLoad() {
    console.log('我的订单页面加载');
    this.loadOrders();
  },

  onShow() {
    console.log('我的订单页面显示');
    // 每次显示页面时刷新数据
    this.setData({ skip: 0 });
    this.loadOrders();
  },

  // 返回上一页
  goBack() {
    wx.navigateBack();
  },

  // 加载订单列表
  async loadOrders(isLoadMore = false) {
    if (this.data.loading) return;
    
    this.setData({ loading: true });
    
    try {
      const params = {
        skip: isLoadMore ? this.data.skip : 0,
        limit: this.data.limit
      };
      
      // 如果有状态筛选，添加状态参数
      if (this.data.statusFilter !== 'all') {
        params.status = this.data.statusFilter;
      }
      
      const response = await restaurantApi.getOrders(params);
      console.log('订单列表响应:', response);
      
      const orders = response.items || [];
      
      // 格式化订单数据
      const formattedOrders = orders.map(item => {
        const statusInfo = statusMap[item.status] || { text: item.status, color: '#999' };
        const orderTypeInfo = orderTypeMap[item.order_type] || { text: item.order_type, icon: '🍽️' };
        
        // 计算订单总价
        let totalPrice = 0;
        if (item.items) {
          totalPrice = item.items.reduce((sum, item) => sum + (item.price * item.quantity), 0);
        }
        
        return {
          id: item.id,
          orderNo: item.id,
          orderType: item.order_type,
          orderTypeText: orderTypeInfo.text,
          orderTypeIcon: orderTypeInfo.icon,
          status: item.status,
          statusText: statusInfo.text,
          statusColor: statusInfo.color,
          totalPrice: totalPrice,
          totalItems: item.items ? item.items.length : 0,
          createdAt: item.created_at,
          updatedAt: item.updated_at,
          items: item.items || [],
          address: item.delivery_address || null
        };
      });
      
      const newOrders = isLoadMore 
        ? [...this.data.orders, ...formattedOrders]
        : formattedOrders;
      
      this.setData({
        orders: newOrders,
        loading: false,
        hasMore: formattedOrders.length === this.data.limit,
        skip: isLoadMore ? this.data.skip + this.data.limit : this.data.limit
      });
    } catch (error) {
      console.error('加载订单列表失败:', error);
      this.setData({ loading: false });
      
      // 加载失败时显示空状态
      if (!isLoadMore) {
        this.setData({ orders: [] });
      }
      
      wx.showToast({
        title: '加载失败，请重试',
        icon: 'none'
      });
    }
  },

  // 切换状态筛选
  changeStatusFilter(e) {
    const statusFilter = e.currentTarget.dataset.status;
    this.setData({ 
      statusFilter,
      skip: 0
    });
    this.loadOrders();
  },

  // 查看订单详情
  viewOrderDetail(e) {
    const orderId = e.currentTarget.dataset.id;
    wx.navigateTo({
      url: `/pages/restaurant/checkout?id=${orderId}`
    });
  },

  // 取消订单
  async cancelOrder(e) {
    const orderId = e.currentTarget.dataset.id;
    
    wx.showModal({
      title: '取消订单',
      content: '确定要取消这个订单吗？',
      success: async (res) => {
        if (res.confirm) {
          try {
            await restaurantApi.updateOrderStatus(orderId, 'cancelled');
            wx.showToast({
              title: '订单已取消',
              icon: 'success'
            });
            // 重新加载订单列表
            this.loadOrders();
          } catch (error) {
            console.error('取消订单失败:', error);
            wx.showToast({
              title: '取消失败，请重试',
              icon: 'none'
            });
          }
        }
      }
    });
  },

  // 支付订单
  payOrder(e) {
    const orderId = e.currentTarget.dataset.id;
    
    wx.showModal({
      title: '支付订单',
      content: '确定要支付这个订单吗？',
      success: async (res) => {
        if (res.confirm) {
          try {
            // 这里可以实现支付逻辑
            wx.showToast({
              title: '支付成功',
              icon: 'success'
            });
            // 重新加载订单列表
            this.loadOrders();
          } catch (error) {
            console.error('支付失败:', error);
            wx.showToast({
              title: '支付失败，请重试',
              icon: 'none'
            });
          }
        }
      }
    });
  },

  // 取消支付
  cancelPay(e) {
    const orderId = e.currentTarget.dataset.id;
    
    wx.showModal({
      title: '取消支付',
      content: '确定要取消支付吗？',
      success: async (res) => {
        if (res.confirm) {
          try {
            // 这里可以实现取消支付逻辑
            wx.showToast({
              title: '支付已取消',
              icon: 'success'
            });
            // 重新加载订单列表
            this.loadOrders();
          } catch (error) {
            console.error('取消支付失败:', error);
            wx.showToast({
              title: '取消支付失败，请重试',
              icon: 'none'
            });
          }
        }
      }
    });
  },

  // 删除订单
  deleteOrder(e) {
    const orderNo = e.currentTarget.dataset.orderNo;
    
    wx.showModal({
      title: '删除订单',
      content: '确定要删除这个订单吗？',
      success: async (res) => {
        if (res.confirm) {
          try {
            // 调用API删除订单
            await restaurantApi.deleteOrder(orderNo);
            wx.showToast({
              title: '订单已删除',
              icon: 'success'
            });
            // 重新加载订单列表
            this.loadOrders();
          } catch (error) {
            console.error('删除订单失败:', error);
            wx.showToast({
              title: '删除失败，请重试',
              icon: 'none'
            });
          }
        }
      }
    });
  },

  // 下拉刷新
  async onPullDownRefresh() {
    this.setData({ skip: 0 });
    await this.loadOrders();
    wx.stopPullDownRefresh();
  },

  // 上拉加载更多
  async onReachBottom() {
    if (this.data.hasMore && !this.data.loading) {
      await this.loadOrders(true);
    }
  }
});

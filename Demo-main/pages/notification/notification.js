// 引入 API
const { notificationApi, announcementApi } = require('../../utils/api');

Page({
  data: {
    // 通知列表
    notifications: [],
    // 公告列表
    announcements: [],
    // 合并后的列表
    combinedList: [],
    // 未读数量
    unreadCount: 0,
    // 加载状态
    loading: false,
    // 分页参数
    skip: 0,
    limit: 20,
    hasMore: true
  },

  async onLoad() {
    console.log('通知页面加载');
    this.checkLoginStatus();
    await this.loadData();
  },

  async onShow() {
    console.log('通知页面显示');
    // 刷新未读数量
    await this.loadUnreadCount();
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

  // 加载数据
  async loadData() {
    this.setData({ loading: true });
    
    try {
      await Promise.all([
        this.loadNotifications(),
        this.loadAnnouncements(),
        this.loadUnreadCount()
      ]);
      
      // 合并通知和公告列表
      this.combineLists();
    } catch (error) {
      console.error('加载数据失败:', error);
    } finally {
      this.setData({ loading: false });
    }
  },
  
  // 合并通知和公告列表
  combineLists() {
    // 转换通知数据
    const formattedNotifications = this.data.notifications.map(item => ({
      id: `notification_${item.id}`,
      originalId: item.id,
      type: 'notification',
      title: item.title,
      content: item.content,
      time: item.createdAt,
      formattedTime: this.formatTime(item.createdAt),
      status: item.status
    }));
    
    // 转换公告数据
    const formattedAnnouncements = this.data.announcements.map(item => ({
      id: `announcement_${item.id}`,
      originalId: item.id,
      type: 'announcement',
      title: item.title,
      content: item.content || item.summary,
      time: item.publishedAt,
      formattedTime: this.formatTime(item.publishedAt),
      authorName: item.authorName,
      isTop: item.isTop
    }));
    
    // 合并并按时间排序（最新的在前）
    const combinedList = [...formattedNotifications, ...formattedAnnouncements]
      .sort((a, b) => new Date(b.time) - new Date(a.time));
    
    this.setData({ combinedList });
  },

  // 加载通知列表
  async loadNotifications(isLoadMore = false) {
    try {
      const params = {
        skip: isLoadMore ? this.data.skip : 0,
        limit: this.data.limit,
        unread_only: false
      };
      
      const notifications = await notificationApi.getNotifications(params);
      console.log('通知列表:', notifications);
      
      // 格式化通知数据
      const formattedNotifications = notifications.map(item => ({
        id: item.id,
        type: item.type,
        title: item.title,
        status: item.status,
        createdAt: item.created_at,
        content: item.content || ''
      }));
      
      const newNotifications = isLoadMore
        ? [...this.data.notifications, ...formattedNotifications]
        : formattedNotifications;
      
      this.setData({
        notifications: newNotifications,
        hasMore: formattedNotifications.length === this.data.limit,
        skip: isLoadMore ? this.data.skip + this.data.limit : this.data.limit
      });
    } catch (error) {
      console.error('加载通知列表失败:', error);
      // 不使用模拟数据，显示空列表
      if (!isLoadMore) {
        this.setData({
          notifications: []
        });
      }
    }
  },

  // 加载公告列表
  async loadAnnouncements() {
    try {
      const announcements = await announcementApi.getAnnouncements({
        page: 1,
        limit: 10
      });
      console.log('公告列表:', announcements);
      
      // 格式化公告数据
      const formattedAnnouncements = (announcements.items || []).map(item => ({
        id: item.id,
        title: item.title,
        summary: item.summary,
        content: item.content,
        isTop: item.is_top,
        publishedAt: item.published_at,
        authorName: item.author_name
      }));
      
      this.setData({
        announcements: formattedAnnouncements
      });
    } catch (error) {
      console.error('加载公告列表失败:', error);
      // 不使用模拟数据，显示空列表
      this.setData({
        announcements: []
      });
    }
  },

  // 加载未读数量
  async loadUnreadCount() {
    try {
      const result = await notificationApi.getUnreadCount();
      console.log('未读数量:', result);
      this.setData({
        unreadCount: result.total
      });
    } catch (error) {
      console.error('加载未读数量失败:', error);
    }
  },







  // 点击项目（通知或公告）
  async onItemTap(e) {
    const id = e.currentTarget.dataset.id;
    const itemType = e.currentTarget.dataset.itemType;
    const item = this.data.combinedList.find(i => i.id === id);
    
    if (!item) return;
    
    // 如果是通知且未读，标记为已读
    if (itemType === 'notification' && item.status === 'unread') {
      try {
        // 标记为已读
        await notificationApi.markAsRead([item.originalId]);
        
        // 更新本地状态
        const notifications = this.data.notifications.map(n => {
          if (n.id === item.originalId) {
            n.status = 'read';
          }
          return n;
        });
        
        this.setData({
          notifications,
          unreadCount: Math.max(0, this.data.unreadCount - 1)
        });
        
        // 重新合并列表
        this.combineLists();
      } catch (error) {
        console.error('标记已读失败:', error);
      }
    }
    
    // 如果是公告，跳转到详情页面
    if (itemType === 'announcement') {
      wx.navigateTo({
        url: `/pages/notification/detail?id=${item.originalId}`
      });
    } else {
      // 通知显示弹窗
      wx.showModal({
        title: item.title,
        content: item.content || '暂无详情',
        showCancel: false
      });
    }
  },

  // 全部标记为已读
  async markAllAsRead() {
    if (this.data.unreadCount === 0) {
      wx.showToast({ title: '没有未读通知', icon: 'none' });
      return;
    }
    
    try {
      const unreadIds = this.data.notifications
        .filter(n => n.status === 'unread')
        .map(n => n.id);
      
      if (unreadIds.length > 0) {
        await notificationApi.markAsRead(unreadIds);
        
        // 更新本地状态
        const notifications = this.data.notifications.map(n => {
          n.status = 'read';
          return n;
        });
        
        this.setData({
          notifications,
          unreadCount: 0
        });
        
        wx.showToast({ title: '已全部标记为已读', icon: 'success' });
      }
    } catch (error) {
      console.error('标记已读失败:', error);
      wx.showToast({ title: '操作失败，请重试', icon: 'none' });
    }
  },

  // 返回首页
  goBack() {
    wx.redirectTo({ url: '/pages/index/index' });
  },

  goHome() {
    wx.redirectTo({ url: '/pages/index/index' });
  },

  // 下拉刷新
  async onPullDownRefresh() {
    this.setData({ skip: 0 });
    await this.loadData();
    wx.stopPullDownRefresh();
  },

  // 上拉加载更多
  async onReachBottom() {
    if (this.data.activeTab === 'notification' && this.data.hasMore && !this.data.loading) {
      await this.loadNotifications(true);
    }
  },

  // 格式化时间（处理UTC时间，转换为北京时间）
  formatTime(time) {
    if (!time) return '';
    
    try {
      let timeStr = time;
      
      if (typeof timeStr === 'string') {
        timeStr = timeStr.replace('T', ' ');
      }
      
      const date = new Date(timeStr);
      
      if (isNaN(date.getTime())) {
        return time;
      }
      
      const year = date.getFullYear();
      const month = String(date.getMonth() + 1).padStart(2, '0');
      const day = String(date.getDate()).padStart(2, '0');
      const hours = String(date.getHours()).padStart(2, '0');
      const minutes = String(date.getMinutes()).padStart(2, '0');
      const seconds = String(date.getSeconds()).padStart(2, '0');
      
      return `${year}-${month}-${day} ${hours}:${minutes}:${seconds}`;
    } catch (error) {
      return time;
    }
  }
});

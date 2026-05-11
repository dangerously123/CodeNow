const { announcementApi } = require('../../utils/api');

Page({
  data: {
    announcement: null,
    loading: false,
    error: ''
  },

  async onLoad(options) {
    console.log('公告详情页面加载', options);
    if (options.id) {
      await this.loadDetail(options.id);
    } else {
      this.setData({ error: '缺少公告ID' });
    }
  },

  // 加载公告详情
  async loadDetail(id) {
    this.setData({ loading: true, error: '' });
    
    try {
      const announcement = await announcementApi.getAnnouncementDetail(id);
      console.log('公告详情:', announcement);
      
      this.setData({
        announcement: announcement,
        loading: false
      });
    } catch (error) {
      console.error('加载公告详情失败:', error);
      this.setData({
        error: '加载失败，请重试',
        loading: false
      });
    }
  },

  // 格式化时间（处理UTC时间，转换为北京时间）
  formatTime(time) {
    if (!time) return '';
    
    try {
      let dateStr = time;
      
      if (typeof dateStr === 'string') {
        dateStr = dateStr.replace('T', ' ');
      }
      
      const date = new Date(dateStr);
      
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
  },

  // 预览图片
  previewImage(e) {
    const src = e.currentTarget.dataset.src;
    const images = this.data.announcement.images || [];
    
    wx.previewImage({
      current: src,
      urls: images
    });
  },

  // 返回上一页
  goBack() {
    wx.navigateBack({
      delta: 1,
      fail: () => {
        wx.redirectTo({ url: '/pages/index/index' });
      }
    });
  }
});
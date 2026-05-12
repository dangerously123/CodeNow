const { announcementApi } = require('../../../../utils/api');
const { getAnnouncementSocketInstance } = require('../../../../utils/socket');

Page({
  data: {
    announcements: [],
    total: 0,
    page: 1,
    limit: 10,
    searchKeyword: '',
    showModal: false,
    showDetailModal: false,
    showDeleteModal: false,
    isEdit: false,
    currentAnnouncementId: null,
    formData: {
      title: '',
      content: '',
      summary: '',
      tag: '',
      images: [],
      is_top: false,
      status: 'published'
    },
    detailData: {},
    statusOptions: ['已发布', '草稿', '已归档'],
    statusIndex: 0,
    tagOptions: ['停水通知', '停电通知', '消杀通知', '活动通知', '电影通知', '其他']
  },

  onLoad() {
    // 隐藏首页按钮（小房子）
    wx.hideHomeButton();
    this.loadAnnouncements();
    this.connectAnnouncementSocket();
  },

  onUnload() {
    this.disconnectAnnouncementSocket();
  },

  connectAnnouncementSocket() {
    try {
      const socket = getAnnouncementSocketInstance();
      
      socket.on('announcement_update', (data) => {
        console.log('公告列表页收到更新:', data);
        this.handleAnnouncementUpdate(data);
      });

      socket.connect().then(() => {
        console.log('公告列表页WebSocket连接成功');
      }).catch((error) => {
        console.error('公告列表页WebSocket连接失败:', error);
      });
    } catch (error) {
      console.error('初始化公告WebSocket失败:', error);
    }
  },

  disconnectAnnouncementSocket() {
    try {
      const socket = getAnnouncementSocketInstance();
      socket.close();
    } catch (error) {
      console.error('关闭公告WebSocket失败:', error);
    }
  },

  handleAnnouncementUpdate(message) {
    console.log('处理公告更新:', message);
    this.loadAnnouncements();
  },

  async loadAnnouncements() {
    wx.showLoading({ title: '加载中...' });
    try {
      const response = await announcementApi.getAllAnnouncements({
        skip: (this.data.page - 1) * this.data.limit,
        limit: this.data.limit
      });
      
      const items = response.items || response;
      const formattedAnnouncements = items.map(item => {
        const text = item.summary || item.content || '';
        const summaryText = text.length > 80 ? text.substring(0, 80) + '...' : text;
        return {
          ...item,
          summaryText: summaryText
        };
      });
      
      this.setData({
        announcements: formattedAnnouncements,
        total: response.total || formattedAnnouncements.length
      });
    } catch (error) {
      console.error('加载公告失败:', error);
      wx.showToast({ title: '加载失败', icon: 'none' });
    } finally {
      wx.hideLoading();
    }
  },

  onSearchInput(e) {
    this.setData({ searchKeyword: e.detail.value });
  },

  clearSearch() {
    this.setData({ searchKeyword: '' });
    this.loadAnnouncements();
  },

  onSearch() {
    this.loadAnnouncements();
  },

  prevPage() {
    if (this.data.page > 1) {
      this.setData({ page: this.data.page - 1 });
      this.loadAnnouncements();
    }
  },

  nextPage() {
    if (this.data.page * this.data.limit < this.data.total) {
      this.setData({ page: this.data.page + 1 });
      this.loadAnnouncements();
    }
  },

  showCreateModal() {
    this.setData({
      showModal: true,
      isEdit: false,
      currentAnnouncementId: null,
      formData: {
        title: '',
        content: '',
        summary: '',
        tag: '',
        images: [],
        is_top: false,
        status: 'published'
      },
      statusIndex: 0
    });
  },

  showEditModal(e) {
    const id = e.currentTarget.dataset.id;
    const announcement = this.data.announcements.find(item => item.id === id);
    
    if (announcement) {
      let statusIndex = 0;
      switch (announcement.status) {
        case 'published':
          statusIndex = 0;
          break;
        case 'draft':
          statusIndex = 1;
          break;
        case 'archived':
          statusIndex = 2;
          break;
      }
      
      this.setData({
        showModal: true,
        isEdit: true,
        currentAnnouncementId: id,
        formData: {
          title: announcement.title,
          content: announcement.content,
          summary: announcement.summary,
          tag: announcement.tag,
          images: announcement.images || [],
          is_top: announcement.is_top || false,
          status: announcement.status
        },
        statusIndex: statusIndex
      });
    }
  },

  viewAnnouncementDetail(e) {
    const id = e.currentTarget.dataset.id;
    const announcement = this.data.announcements.find(item => item.id === id);
    
    if (announcement) {
      this.setData({
        showDetailModal: true,
        detailData: announcement
      });
    }
  },

  closeModal() {
    this.setData({ showModal: false });
  },

  closeDetailModal() {
    this.setData({ showDetailModal: false });
  },

  onFormInput(e) {
    const field = e.currentTarget.dataset.field;
    const value = e.detail.value;
    
    this.setData({
      [`formData.${field}`]: value
    });
  },

  selectTag(e) {
    const tag = e.currentTarget.dataset.tag;
    this.setData({
      'formData.tag': this.data.formData.tag === tag ? '' : tag
    });
  },

  onTopChange(e) {
    this.setData({
      'formData.is_top': e.detail.value
    });
  },

  onStatusChange(e) {
    const index = e.detail.value;
    let status = 'published';
    switch (index) {
      case '0':
        status = 'published';
        break;
      case '1':
        status = 'draft';
        break;
      case '2':
        status = 'archived';
        break;
    }
    this.setData({
      statusIndex: index,
      [`formData.status`]: status
    });
  },

  chooseImage() {
    wx.chooseImage({
      count: 9,
      sizeType: ['compressed'],
      sourceType: ['album', 'camera'],
      success: (res) => {
        const tempFilePaths = res.tempFilePaths;
        this.setData({
          'formData.images': [...this.data.formData.images, ...tempFilePaths]
        });
      },
      fail: (err) => {
        console.error('选择图片失败:', err);
      }
    });
  },

  previewImage(e) {
    const src = e.currentTarget.dataset.src;
    const images = this.data.formData.images || this.data.detailData.images || [];
    
    wx.previewImage({
      current: src,
      urls: images
    });
  },

  deleteImage(e) {
    const index = e.currentTarget.dataset.index;
    const images = [...this.data.formData.images];
    images.splice(index, 1);
    this.setData({
      'formData.images': images
    });
    wx.showToast({ title: '已删除', icon: 'success' });
  },

  async uploadImages(images) {
    if (!images || images.length === 0) {
      return [];
    }
    
    const uploadedUrls = [];
    for (let i = 0; i < images.length; i++) {
      const imagePath = images[i];
      // 判断是否是已上传的URL还是临时文件路径
      if (imagePath.startsWith('http')) {
        uploadedUrls.push(imagePath);
      } else {
        try {
          const result = await announcementApi.uploadImage(imagePath);
          if (result.success && result.data?.url) {
            uploadedUrls.push(result.data.url);
          }
        } catch (error) {
          console.error('上传图片失败:', error);
          wx.showToast({ title: '图片上传失败', icon: 'none' });
          throw error;
        }
      }
    }
    return uploadedUrls;
  },

  async saveAnnouncement() {
    const { title, content } = this.data.formData;
    
    if (!title || !content) {
      wx.showToast({ title: '标题和内容不能为空', icon: 'none' });
      return;
    }
    
    wx.showLoading({ title: '保存中...' });
    try {
      const images = this.data.formData.images || [];
      const uploadedUrls = await this.uploadImages(images);
      
      const postData = {
        title: this.data.formData.title,
        content: this.data.formData.content,
        summary: this.data.formData.summary,
        images: uploadedUrls,
        is_top: this.data.formData.is_top,
        status: this.data.formData.status
      };
      
      if (this.data.isEdit) {
        await announcementApi.updateAnnouncement(this.data.currentAnnouncementId, postData);
        wx.showToast({ title: '更新成功' });
      } else {
        await announcementApi.createAnnouncement(postData);
        wx.showToast({ title: '发布成功' });
      }
      this.closeModal();
      this.loadAnnouncements();
    } catch (error) {
      console.error('保存公告失败:', error);
      wx.showToast({ title: '保存失败', icon: 'none' });
    } finally {
      wx.hideLoading();
    }
  },

  confirmDelete(e) {
    this.setData({
      showDeleteModal: true,
      currentAnnouncementId: e.currentTarget.dataset.id
    });
  },

  closeDeleteModal() {
    this.setData({ showDeleteModal: false });
  },

  async deleteAnnouncement() {
    wx.showLoading({ title: '删除中...' });
    try {
      await announcementApi.deleteAnnouncement(this.data.currentAnnouncementId);
      wx.showToast({ title: '删除成功' });
      this.closeDeleteModal();
      this.loadAnnouncements();
    } catch (error) {
      console.error('删除公告失败:', error);
      wx.showToast({ title: '删除失败', icon: 'none' });
    } finally {
      wx.hideLoading();
    }
  },

  async toggleStatus(e) {
    const id = e.currentTarget.dataset.id;
    const currentStatus = e.currentTarget.dataset.status;
    const newStatus = currentStatus === 'published' ? 'archived' : 'published';
    
    wx.showLoading({ title: currentStatus === 'published' ? '下架中...' : '发布中...' });
    try {
      await announcementApi.updateAnnouncement(id, { status: newStatus });
      wx.showToast({ title: currentStatus === 'published' ? '下架成功' : '发布成功' });
      this.loadAnnouncements();
    } catch (error) {
      console.error('修改状态失败:', error);
      wx.showToast({ title: '操作失败', icon: 'none' });
    } finally {
      wx.hideLoading();
    }
  },

  getStatusText(status) {
    switch (status) {
      case 'published':
        return '已发布';
      case 'draft':
        return '草稿';
      case 'archived':
        return '已归档';
      default:
        return status;
    }
  },

  getStatusColor(status) {
    switch (status) {
      case 'published':
        return 'linear-gradient(135deg, #66bb6a 0%, #43a047 100%)';
      case 'draft':
        return 'linear-gradient(135deg, #42a5f5 0%, #1e88e5 100%)';
      case 'archived':
        return 'linear-gradient(135deg, #a0aec0 0%, #718096 100%)';
      default:
        return '#ccc';
    }
  },

  formatTime(time) {
    if (!time) return '';
    
    try {
      const date = new Date(time);
      if (isNaN(date.getTime())) {
        return time.replace('T', ' ').replace(/\.\d+Z?$/, '');
      }
      
      const year = date.getFullYear();
      const month = String(date.getMonth() + 1).padStart(2, '0');
      const day = String(date.getDate()).padStart(2, '0');
      const hours = String(date.getHours()).padStart(2, '0');
      const minutes = String(date.getMinutes()).padStart(2, '0');
      const seconds = String(date.getSeconds()).padStart(2, '0');
      
      return `${year}-${month}-${day} ${hours}:${minutes}:${seconds}`;
    } catch {
      return time.replace('T', ' ').replace(/\.\d+Z?$/, '');
    }
  },
  
  goBack() {
    wx.navigateBack({
      delta: 1,
      fail: () => {
        wx.redirectTo({
          url: '/pages/manager/manage/index'
        });
      }
    });
  }
});
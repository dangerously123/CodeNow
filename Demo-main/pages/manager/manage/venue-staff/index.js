const { managerApi } = require('../../../../utils/api');

Page({
  data: {
    staffList: [],
    loading: false,
    showAddModal: false,
    showEditModal: false,
    currentItem: null,
    formData: {
      username: '',
      password: '',
      nickname: '',
      phone: ''
    }
  },

  onLoad() {
    // 隐藏首页按钮（小房子）
    wx.hideHomeButton();
    this.loadStaffList();
  },

  async loadStaffList() {
    this.setData({ loading: true });
    try {
      const res = await managerApi.getVenueStaff();
      this.setData({ staffList: res || [] });
    } catch (error) {
      console.error('加载场馆工作人员失败:', error);
    } finally {
      this.setData({ loading: false });
    }
  },

  openAddModal() {
    this.setData({
      showAddModal: true,
      currentItem: null,
      formData: {
        username: '',
        password: '',
        nickname: '',
        phone: ''
      }
    });
  },

  openEditModal(e) {
    const item = e.currentTarget.dataset.item;
    this.setData({
      showEditModal: true,
      currentItem: item,
      formData: {
        username: item.username || '',
        password: '',
        nickname: item.name || '',
        phone: item.phone || ''
      }
    });
  },

  closeModal() {
    this.setData({
      showAddModal: false,
      showEditModal: false,
      currentItem: null
    });
  },

  handleInput(e) {
    const field = e.currentTarget.dataset.field;
    this.setData({
      [`formData.${field}`]: e.detail.value
    });
  },

  async submitForm() {
    const { formData, currentItem } = this.data;
    
    if (!formData.nickname) {
      wx.showToast({ title: '请填写姓名', icon: 'none' });
      return;
    }

    try {
      wx.showLoading({ title: '保存中...' });
      
      if (currentItem) {
        await managerApi.updateVenueStaff(currentItem.id, {
          nickname: formData.nickname,
          phone: formData.phone
        });
        wx.showToast({ title: '更新成功', icon: 'success' });
      } else {
        if (!formData.username || !formData.password) {
          wx.hideLoading();
          wx.showToast({ title: '请填写用户名和密码', icon: 'none' });
          return;
        }
        
        await managerApi.createVenueStaff(formData);
        wx.showToast({ title: '创建成功', icon: 'success' });
      }
      
      this.closeModal();
      this.loadStaffList();
    } catch (error) {
      console.error('保存失败:', error);
      wx.showToast({ title: error.detail || '保存失败', icon: 'none' });
    } finally {
      wx.hideLoading();
    }
  },

  async deleteItem(e) {
    const item = e.currentTarget.dataset.item;
    
    wx.showModal({
      title: '确认删除',
      content: `确定要删除「${item.name}」吗？`,
      success: async (res) => {
        if (res.confirm) {
          try {
            wx.showLoading({ title: '删除中...' });
            await managerApi.deleteVenueStaff(item.id);
            wx.showToast({ title: '删除成功', icon: 'success' });
            this.loadStaffList();
          } catch (error) {
            wx.showToast({ title: '删除失败', icon: 'none' });
          } finally {
            wx.hideLoading();
          }
        }
      }
    });
  },

  goBack() {
    wx.navigateBack();
  }
});
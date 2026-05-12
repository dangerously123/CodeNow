const { managerApi } = require('../../../../utils/api');

Page({
  data: {
    venueTypes: [],
    loading: false,
    showAddModal: false,
    showEditModal: false,
    currentItem: null,
    formData: {
      type_code: '',
      name: '',
      icon: '🏠',
      description: '',
      time_interval: 60,
      start_hour: 9.0,
      end_hour: 21.0,
      capacity: 1
    },
    iconOptions: ['🏠', '🏓', '🏸', '💈', '⚽', '🏀', '🎾', '🎱', '🎮', '📚', '🎨', '🎵', '🏥', '🍽️', '🛒']
  },

  onLoad() {
    // 隐藏首页按钮（小房子）
    wx.hideHomeButton();
    this.loadVenueTypes();
  },

  async loadVenueTypes() {
    this.setData({ loading: true });
    try {
      const res = await managerApi.getVenueTypes();
      this.setData({ venueTypes: res || [] });
    } catch (error) {
      console.error('加载场景类型失败:', error);
    } finally {
      this.setData({ loading: false });
    }
  },

  openAddModal() {
    this.setData({
      showAddModal: true,
      currentItem: null,
      formData: {
        type_code: '',
        name: '',
        icon: '🏠',
        description: '',
        time_interval: 60,
        start_hour: 9.0,
        end_hour: 21.0,
        capacity: 1
      }
    });
  },

  openEditModal(e) {
    const item = e.currentTarget.dataset.item;
    this.setData({
      showEditModal: true,
      currentItem: item,
      formData: {
        type_code: item.type_code,
        name: item.name,
        icon: item.icon,
        description: item.description || '',
        time_interval: item.time_interval,
        start_hour: item.start_hour,
        end_hour: item.end_hour,
        capacity: item.capacity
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
    const value = e.detail.value;
    this.setData({
      [`formData.${field}`]: field === 'type_code' ? value.toLowerCase() : value
    });
  },

  handleNumberInput(e) {
    const field = e.currentTarget.dataset.field;
    const value = parseFloat(e.detail.value) || 0;
    this.setData({
      [`formData.${field}`]: value
    });
  },

  selectIcon(e) {
    const icon = e.currentTarget.dataset.icon;
    this.setData({
      'formData.icon': icon
    });
  },

  async submitForm() {
    const { formData, currentItem } = this.data;
    
    if (!formData.type_code || !formData.name) {
      wx.showToast({ title: '请填写必填项', icon: 'none' });
      return;
    }

    try {
      wx.showLoading({ title: '保存中...' });
      
      if (currentItem) {
        await managerApi.updateVenueType(currentItem.id, formData);
        wx.showToast({ title: '更新成功', icon: 'success' });
      } else {
        await managerApi.createVenueType(formData);
        wx.showToast({ title: '创建成功', icon: 'success' });
      }
      
      this.closeModal();
      this.loadVenueTypes();
    } catch (error) {
      console.error('保存失败:', error);
      wx.showToast({ title: error.detail || '保存失败', icon: 'none' });
    } finally {
      wx.hideLoading();
    }
  },

  async toggleStatus(e) {
    const item = e.currentTarget.dataset.item;
    const newStatus = !item.is_active;
    
    try {
      wx.showLoading({ title: '更新中...' });
      await managerApi.updateVenueType(item.id, { is_active: newStatus });
      wx.showToast({ title: newStatus ? '已启用' : '已禁用', icon: 'success' });
      this.loadVenueTypes();
    } catch (error) {
      wx.showToast({ title: '操作失败', icon: 'none' });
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
            await managerApi.deleteVenueType(item.id);
            wx.showToast({ title: '删除成功', icon: 'success' });
            this.loadVenueTypes();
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
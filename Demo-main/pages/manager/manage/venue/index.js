const { managerApi } = require('../../../../utils/api');

Page({
  data: {
    venueList: [],
    staffList: [],
    loading: false,
    showAddModal: false,
    showEditModal: false,
    showStaffModal: false,
    currentItem: null,
    formData: {
      name: '',
      venue_type: '',
      address: '',
      phone: '',
      description: '',
      capacity: 1
    },
    venueTypes: [],
    venueTypeNames: [],
    venueTypeIndex: 0,
    selectedIds: []
  },

  onLoad() {
    // 隐藏首页按钮（小房子）
    wx.hideHomeButton();
    this.loadVenueList();
    this.loadStaffList();
    this.loadVenueTypes();
  },

  async loadVenueList() {
    this.setData({ loading: true });
    try {
      const res = await managerApi.getVenues();
      this.setData({ venueList: res || [] });
    } catch (error) {
      console.error('加载场馆列表失败:', error);
    } finally {
      this.setData({ loading: false });
    }
  },

  async loadStaffList() {
    try {
      const res = await managerApi.getVenueStaff();
      this.setData({ staffList: res || [] });
    } catch (error) {
      console.error('加载工作人员列表失败:', error);
    }
  },

  async loadVenueTypes() {
    try {
      const res = await managerApi.getVenueTypes();
      const venueTypes = res || [];
      
      let types = [];
      if (venueTypes.length === 0) {
        types = [
          { type_code: '', name: '请选择场馆类型' },
          { type_code: 'pingpong', name: '乒乓球场' },
          { type_code: 'badminton', name: '羽毛球场' },
          { type_code: 'barber', name: '理发店' },
          { type_code: 'basketball', name: '篮球场' },
          { type_code: 'football', name: '足球场' },
          { type_code: 'swimming', name: '游泳馆' },
          { type_code: 'gym', name: '健身房' },
          { type_code: 'tennis', name: '网球场' }
        ];
      } else {
        types = [{ type_code: '', name: '请选择场馆类型' }, ...venueTypes];
      }
      this.setData({ venueTypes: types, venueTypeNames: types.map(v => v.name) });
    } catch (error) {
      console.error('加载场馆类型失败:', error);
      const types = [
        { type_code: '', name: '请选择场馆类型' },
        { type_code: 'pingpong', name: '乒乓球场' },
        { type_code: 'badminton', name: '羽毛球场' },
        { type_code: 'barber', name: '理发店' },
        { type_code: 'basketball', name: '篮球场' }
      ];
      this.setData({ venueTypes: types, venueTypeNames: types.map(v => v.name) });
    }
  },

  openAddModal() {
    this.setData({
      showAddModal: true,
      currentItem: null,
      venueTypeIndex: 0,
      formData: {
        name: '',
        venue_type: '',
        address: '',
        phone: '',
        description: '',
        capacity: 1
      }
    });
  },

  openEditModal(e) {
    const item = e.currentTarget.dataset.item;
    const venueTypeIndex = this.data.venueTypes.findIndex(v => v.type_code === item.venue_type);
    const validIndex = venueTypeIndex >= 0 ? venueTypeIndex : 0;
    
    this.setData({
      showEditModal: true,
      currentItem: item,
      venueTypeIndex: validIndex,
      formData: {
        name: item.name,
        venue_type: item.venue_type || '',
        address: item.address || '',
        phone: item.phone || '',
        description: item.description || '',
        capacity: item.capacity || 1
      }
    });
  },

  openStaffModal(e) {
    const item = e.currentTarget.dataset.item;
    console.log('openStaffModal called, item:', item);
    const currentStaffIds = (item.staff_list || []).map(s => parseInt(s.id));
    console.log('currentStaffIds:', currentStaffIds);
    
    const staffListWithSelected = this.data.staffList.map(staff => ({
      ...staff,
      selected: currentStaffIds.includes(parseInt(staff.id))
    }));
    
    this.setData({
      showStaffModal: true,
      currentItem: item,
      staffList: staffListWithSelected
    });
  },

  closeModal() {
    const staffList = this.data.staffList.map(staff => ({
      ...staff,
      selected: false
    }));
    
    this.setData({
      showAddModal: false,
      showEditModal: false,
      showStaffModal: false,
      currentItem: null,
      staffList: staffList
    });
  },

  handleInput(e) {
    const field = e.currentTarget.dataset.field;
    this.setData({
      [`formData.${field}`]: e.detail.value
    });
  },

  handleNumberInput(e) {
    const field = e.currentTarget.dataset.field;
    const value = parseInt(e.detail.value) || 1;
    this.setData({
      [`formData.${field}`]: value
    });
  },

  onVenueTypeChange(e) {
    const index = parseInt(e.detail.value);
    const venue_type = this.data.venueTypes[index]?.type_code || '';
    this.setData({
      venueTypeIndex: index,
      'formData.venue_type': venue_type
    });
  },

  toggleSelect(e) {
    const id = e.currentTarget.dataset.id;
    const staffId = parseInt(id);
    
    if (isNaN(staffId)) {
      console.error('ID无效:', id);
      return;
    }
    
    const staffList = this.data.staffList.map(staff => {
      if (parseInt(staff.id) === staffId) {
        return { ...staff, selected: !staff.selected };
      }
      return staff;
    });
    
    const selectedCount = staffList.filter(s => s.selected).length;
    
    this.setData({ staffList: staffList });
    wx.showToast({ title: '已选' + selectedCount + '人', icon: 'none', duration: 500 });
  },



  async submitForm() {
    const { formData, currentItem } = this.data;
    
    if (!formData.name || !formData.venue_type) {
      wx.showToast({ title: '请填写必填项', icon: 'none' });
      return;
    }

    try {
      wx.showLoading({ title: '保存中...' });
      
      if (currentItem) {
        await managerApi.updateVenue(currentItem.id, formData);
        wx.showToast({ title: '更新成功', icon: 'success' });
      } else {
        await managerApi.createVenue(formData);
        wx.showToast({ title: '创建成功', icon: 'success' });
      }
      
      this.closeModal();
      this.loadVenueList();
    } catch (error) {
      console.error('保存失败:', error);
      wx.showToast({ title: error.detail || '保存失败', icon: 'none' });
    } finally {
      wx.hideLoading();
    }
  },

  async saveStaffAssign() {
    const { currentItem, staffList } = this.data;
    
    if (!currentItem) return;

    const selectedIds = staffList.filter(s => s.selected).map(s => parseInt(s.id));
    console.log('saveStaffAssign selectedIds:', selectedIds);

    try {
      wx.showLoading({ title: '保存中...' });
      
      await managerApi.assignVenueStaff(currentItem.id, { staff_ids: selectedIds });
      wx.showToast({ title: '授权成功', icon: 'success' });
      
      this.closeModal();
      this.loadVenueList();
    } catch (error) {
      console.error('保存失败:', error);
      wx.showToast({ title: '保存失败', icon: 'none' });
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
            await managerApi.deleteVenue(item.id);
            wx.showToast({ title: '删除成功', icon: 'success' });
            this.loadVenueList();
          } catch (error) {
            wx.showToast({ title: '删除失败', icon: 'none' });
          } finally {
            wx.hideLoading();
          }
        }
      }
    });
  },

  getVenueTypeName(typeCode) {
    if (!typeCode) {
      return '未分类';
    }
    const venue = this.data.venueTypes.find(v => v.type_code === typeCode);
    if (venue) {
      return venue.name;
    }
    const typeMap = {
      'pingpong': '乒乓球场',
      'badminton': '羽毛球场',
      'barber': '理发店',
      'basketball': '篮球场',
      'football': '足球场',
      'swimming': '游泳馆',
      'gym': '健身房',
      'tennis': '网球场',
      'table_tennis': '台球室',
      'beauty': '美容室',
      'massage': '按摩室',
      'laundry': '洗衣房',
      'reading': '阅览室',
      'meeting': '会议室',
      'activity': '活动室',
      'classroom': '教室',
      'music': '音乐室',
      'dance': '舞蹈室'
    };
    return typeMap[typeCode] || typeCode || '未分类';
  },

  goBack() {
    wx.navigateBack();
  }
});
const { managerApi } = require('../../../../utils/api');

Page({
  data: {
    // 入口列表
    entrances: [],
    // 搜索关键词
    searchKeyword: '',
    // 分页参数
    currentPage: 1,
    pageSize: 10,
    total: 0,
    totalPages: 0,
    // 类型选项
    typeOptions: [
      { value: 'gate', label: '大门' },
      { value: 'unit', label: '单元门' },
      { value: 'other', label: '其他' }
    ],
    // 添加弹窗
    showAddModal: false,
    addForm: {
      name: '',
      code: '',
      type: 'gate',
      typeIndex: 0,
      sort_order: 0,
      description: ''
    },
    // 编辑弹窗
    showEditModal: false,
    editForm: {
      id: '',
      name: '',
      code: '',
      type: 'gate',
      typeIndex: 0,
      sort_order: 0,
      description: ''
    },
    // 删除弹窗
    showDeleteModal: false,
    deleteId: ''
  },

  onLoad() {
    // 隐藏首页按钮（小房子）
    wx.hideHomeButton();
    this.loadEntrances();
  },

  // 加载入口列表
  async loadEntrances(page = 1, keyword = '') {
    try {
      wx.showLoading({ title: '加载中...' });
      const res = await managerApi.getEntrances(page, this.data.pageSize, keyword);
      const entrances = res.items || [];
      
      this.setData({
        entrances: entrances,
        currentPage: res.current_page || page,
        total: res.total || 0,
        totalPages: Math.ceil((res.total || 0) / this.data.pageSize)
      });
    } catch (error) {
      console.error('加载入口列表失败:', error);
      wx.showToast({ title: '加载失败', icon: 'none' });
    } finally {
      wx.hideLoading();
    }
  },

  // 搜索
  search() {
    this.loadEntrances(1, this.data.searchKeyword);
  },

  // 搜索输入
  onSearchInput(e) {
    this.setData({ searchKeyword: e.detail.value });
  },

  // 上一页
  prevPage() {
    if (this.data.currentPage > 1) {
      this.loadEntrances(this.data.currentPage - 1, this.data.searchKeyword);
    }
  },

  // 下一页
  nextPage() {
    if (this.data.currentPage < this.data.totalPages) {
      this.loadEntrances(this.data.currentPage + 1, this.data.searchKeyword);
    }
  },

  // 添加入口弹窗
  openAddModal() {
    this.setData({
      showAddModal: true,
      addForm: {
        name: '',
        code: '',
        type: 'gate',
        typeIndex: 0,
        sort_order: 0,
        description: ''
      }
    });
  },

  // 关闭添加弹窗
  closeAddModal() {
    this.setData({ showAddModal: false });
  },

  // 添加表单输入
  onAddFormInput(e) {
    const field = e.currentTarget.dataset.field;
    this.setData({
      [`addForm.${field}`]: e.detail.value
    });
  },

  // 类型选择
  onTypeChange(e) {
    const index = e.detail.value;
    this.setData({
      'addForm.typeIndex': index,
      'addForm.type': this.data.typeOptions[index].value
    });
  },

  // 添加入口
  async createEntrance() {
    const { name, code } = this.data.addForm;
    
    if (!name.trim()) {
      wx.showToast({ title: '请输入入口名称', icon: 'none' });
      return;
    }
    
    if (!code.trim()) {
      wx.showToast({ title: '请输入入口编码', icon: 'none' });
      return;
    }

    try {
      wx.showLoading({ title: '添加中...' });
      await managerApi.createEntrance({
        name: name.trim(),
        code: code.trim(),
        type: this.data.addForm.type,
        sort_order: Number(this.data.addForm.sort_order) || 0,
        description: this.data.addForm.description.trim()
      });
      
      wx.hideLoading();
      wx.showToast({ title: '添加成功', icon: 'success' });
      this.closeAddModal();
      this.loadEntrances(1, this.data.searchKeyword);
    } catch (error) {
      wx.hideLoading();
      console.error('添加入口失败:', error);
      wx.showToast({ title: '添加失败', icon: 'none' });
    }
  },

  // 编辑入口弹窗
  async openEditModal(e) {
    const id = e.currentTarget.dataset.id;
    try {
      wx.showLoading({ title: '加载中...' });
      const res = await managerApi.getEntrance(id);
      
      const typeIndex = this.data.typeOptions.findIndex(opt => opt.value === res.type);
      
      this.setData({
        showEditModal: true,
        editForm: {
          id: res.id,
          name: res.name,
          code: res.code,
          type: res.type,
          typeIndex: typeIndex >= 0 ? typeIndex : 0,
          sort_order: res.sort_order || 0,
          description: res.description || ''
        }
      });
    } catch (error) {
      console.error('获取入口详情失败:', error);
      wx.showToast({ title: '加载失败', icon: 'none' });
    } finally {
      wx.hideLoading();
    }
  },

  // 关闭编辑弹窗
  closeEditModal() {
    this.setData({ showEditModal: false });
  },

  // 编辑表单输入
  onEditFormInput(e) {
    const field = e.currentTarget.dataset.field;
    this.setData({
      [`editForm.${field}`]: e.detail.value
    });
  },

  // 编辑类型选择
  onEditTypeChange(e) {
    const index = e.detail.value;
    this.setData({
      'editForm.typeIndex': index,
      'editForm.type': this.data.typeOptions[index].value
    });
  },

  // 更新入口
  async updateEntrance() {
    const { id, name, code } = this.data.editForm;
    
    if (!name.trim()) {
      wx.showToast({ title: '请输入入口名称', icon: 'none' });
      return;
    }
    
    if (!code.trim()) {
      wx.showToast({ title: '请输入入口编码', icon: 'none' });
      return;
    }

    try {
      wx.showLoading({ title: '更新中...' });
      await managerApi.updateEntrance(id, {
        name: name.trim(),
        code: code.trim(),
        type: this.data.editForm.type,
        sort_order: Number(this.data.editForm.sort_order) || 0,
        description: this.data.editForm.description.trim()
      });
      
      wx.hideLoading();
      wx.showToast({ title: '更新成功', icon: 'success' });
      this.closeEditModal();
      this.loadEntrances(this.data.currentPage, this.data.searchKeyword);
    } catch (error) {
      wx.hideLoading();
      console.error('更新入口失败:', error);
      wx.showToast({ title: '更新失败', icon: 'none' });
    }
  },

  // 删除弹窗
  openDeleteModal(e) {
    this.setData({
      showDeleteModal: true,
      deleteId: e.currentTarget.dataset.id
    });
  },

  // 关闭删除弹窗
  closeDeleteModal() {
    this.setData({ showDeleteModal: false });
  },

  // 删除入口
  async deleteEntrance() {
    try {
      wx.showLoading({ title: '删除中...' });
      await managerApi.deleteEntrance(this.data.deleteId);
      
      wx.hideLoading();
      wx.showToast({ title: '删除成功', icon: 'success' });
      this.closeDeleteModal();
      
      // 如果当前页没有数据了，返回上一页
      if (this.data.entrances.length === 1 && this.data.currentPage > 1) {
        this.loadEntrances(this.data.currentPage - 1, this.data.searchKeyword);
      } else {
        this.loadEntrances(this.data.currentPage, this.data.searchKeyword);
      }
    } catch (error) {
      wx.hideLoading();
      console.error('删除入口失败:', error);
      wx.showToast({ title: '删除失败', icon: 'none' });
    }
  },

  // 获取类型文本
  getTypeText(type) {
    const typeMap = {
      'gate': '大门',
      'unit': '单元门',
      'other': '其他'
    };
    return typeMap[type] || type;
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

  // 返回
  goBack() {
    wx.navigateBack();
  }
});

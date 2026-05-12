// 引入 API
const { feedbackApi } = require('../../../../utils/api');

Page({
  data: {
    // 分类列表
    categories: [],
    // 分页信息
    currentPage: 1,
    pageSize: 10,
    total: 0,
    totalPages: 0,
    // 搜索关键词
    searchKeyword: '',
    // 模态框状态
    showAddModal: false,
    showEditModal: false,
    showDeleteModal: false,
    // 表单数据
    addForm: {
      name: '',
      code: '',
      description: ''
    },
    editForm: {
      id: '',
      name: '',
      code: '',
      description: ''
    },
    // 当前删除的分类ID
    currentDeleteId: ''
  },

  onLoad() {
    // 隐藏首页按钮（小房子）
    wx.hideHomeButton();
    // 检查登录状态
    this.checkLoginStatus();
  },

  // 检查登录状态
  checkLoginStatus() {
    const isLoggedIn = wx.getStorageSync('isLoggedIn');
    const token = wx.getStorageSync('access_token');
    if (!isLoggedIn || !token) {
      // 未登录，跳转到登录页面
      wx.redirectTo({
        url: '/pages/login/login'
      });
      return false;
    }
    // 已登录，加载分类列表
    this.loadCategories();
    return true;
  },

  // 加载分类列表
  async loadCategories() {
    try {
      const { currentPage, pageSize, searchKeyword } = this.data;
      const response = await feedbackApi.getFeedbackCategories({
        page: currentPage,
        page_size: pageSize,
        keyword: searchKeyword
      });
      
      const { items, total } = response;
      const totalPages = Math.ceil(total / pageSize);
      
      this.setData({
        categories: items,
        total: total,
        totalPages: totalPages
      });
    } catch (error) {
      console.error('加载分类失败:', error);
      wx.showToast({ title: '加载失败', icon: 'none' });
    }
  },

  // 搜索输入
  onSearchInput(e) {
    this.setData({
      searchKeyword: e.detail.value
    });
  },

  // 搜索
  search() {
    this.setData({ currentPage: 1 });
    this.loadCategories();
  },

  // 上一页
  prevPage() {
    const { currentPage } = this.data;
    if (currentPage > 1) {
      this.setData({ currentPage: currentPage - 1 });
      this.loadCategories();
    }
  },

  // 下一页
  nextPage() {
    const { currentPage, totalPages } = this.data;
    if (currentPage < totalPages) {
      this.setData({ currentPage: currentPage + 1 });
      this.loadCategories();
    }
  },

  // 打开添加模态框
  openAddModal() {
    this.setData({
      addForm: {
        name: '',
        code: '',
        description: ''
      },
      showAddModal: true
    });
  },

  // 关闭添加模态框
  closeAddModal() {
    this.setData({ showAddModal: false });
  },

  // 添加表单输入
  onAddFormInput(e) {
    const { field } = e.currentTarget.dataset;
    const { value } = e.detail;
    this.setData({
      [`addForm.${field}`]: value
    });
  },

  // 创建分类
  async createCategory() {
    const { name, code, description } = this.data.addForm;
    
    // 验证表单
    if (!name.trim()) {
      wx.showToast({ title: '请输入分类名称', icon: 'none' });
      return;
    }
    
    if (!code.trim()) {
      wx.showToast({ title: '请输入分类编码', icon: 'none' });
      return;
    }
    
    try {
      wx.showLoading({ title: '创建中...' });
      await feedbackApi.createFeedbackCategory({
        name: name.trim(),
        code: code.trim(),
        description: description.trim()
      });
      wx.hideLoading();
      wx.showToast({ title: '创建成功', icon: 'success' });
      this.closeAddModal();
      this.loadCategories();
    } catch (error) {
      wx.hideLoading();
      console.error('创建分类失败:', error);
      wx.showToast({ title: '创建失败', icon: 'none' });
    }
  },

  // 打开编辑模态框
  async openEditModal(e) {
    const { id } = e.currentTarget.dataset;
    
    try {
      wx.showLoading({ title: '加载中...' });
      const category = await feedbackApi.getFeedbackCategory(id);
      wx.hideLoading();
      
      this.setData({
        editForm: {
          id: category.id,
          name: category.name,
          code: category.code,
          description: category.description || ''
        },
        showEditModal: true
      });
    } catch (error) {
      wx.hideLoading();
      console.error('加载分类详情失败:', error);
      wx.showToast({ title: '加载失败', icon: 'none' });
    }
  },

  // 关闭编辑模态框
  closeEditModal() {
    this.setData({ showEditModal: false });
  },

  // 编辑表单输入
  onEditFormInput(e) {
    const { field } = e.currentTarget.dataset;
    const { value } = e.detail;
    this.setData({
      [`editForm.${field}`]: value
    });
  },

  // 更新分类
  async updateCategory() {
    const { id, name, code, description } = this.data.editForm;
    
    // 验证表单
    if (!name.trim()) {
      wx.showToast({ title: '请输入分类名称', icon: 'none' });
      return;
    }
    
    if (!code.trim()) {
      wx.showToast({ title: '请输入分类编码', icon: 'none' });
      return;
    }
    
    try {
      wx.showLoading({ title: '更新中...' });
      await feedbackApi.updateFeedbackCategory(id, {
        name: name.trim(),
        code: code.trim(),
        description: description.trim()
      });
      wx.hideLoading();
      wx.showToast({ title: '更新成功', icon: 'success' });
      this.closeEditModal();
      this.loadCategories();
    } catch (error) {
      wx.hideLoading();
      console.error('更新分类失败:', error);
      wx.showToast({ title: '更新失败', icon: 'none' });
    }
  },

  // 打开删除模态框
  openDeleteModal(e) {
    const { id } = e.currentTarget.dataset;
    this.setData({
      currentDeleteId: id,
      showDeleteModal: true
    });
  },

  // 关闭删除模态框
  closeDeleteModal() {
    this.setData({ showDeleteModal: false });
  },

  // 删除分类
  async deleteCategory() {
    const { currentDeleteId } = this.data;
    
    try {
      wx.showLoading({ title: '删除中...' });
      await feedbackApi.deleteFeedbackCategory(currentDeleteId);
      wx.hideLoading();
      wx.showToast({ title: '删除成功', icon: 'success' });
      this.closeDeleteModal();
      this.loadCategories();
    } catch (error) {
      wx.hideLoading();
      console.error('删除分类失败:', error);
      wx.showToast({ title: '删除失败', icon: 'none' });
    }
  },

  // 获取分类图标
  getCategoryIcon(code) {
    const iconMap = {
      'repair': '🔧',
      'sanitation': '🧹',
      'safety': '⚠️',
      'road_safety': '🛣️',
      'greening': '🌿',
      'equipment': '⚙️',
      'noise': '🔊',
      'other': '📋'
    };
    return iconMap[code] || '🏷️';
  },

  // 格式化时间
  formatTime(timeString) {
    if (!timeString) return '';
    const date = new Date(timeString);
    return `${date.getFullYear()}-${(date.getMonth() + 1).toString().padStart(2, '0')}-${date.getDate().toString().padStart(2, '0')} ${date.getHours().toString().padStart(2, '0')}:${date.getMinutes().toString().padStart(2, '0')}`;
  },

  // 回退到上一页
  goBack() {
    // 尝试返回上一页
    wx.navigateBack({
      delta: 1,
      fail: function() {
        // 如果无法返回上一页（页面栈中没有上一页），则跳转到管理页面
        wx.redirectTo({
          url: '/pages/manager/manage/index'
        });
      }
    });
  }
});
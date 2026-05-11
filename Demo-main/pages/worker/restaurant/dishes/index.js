const { restaurantApi } = require('../../../../utils/api');

Page({
  data: {
    // 菜品分类
    categories: [
      { id: 'all', name: '全部' },
      { id: 'hot', name: '热菜' },
      { id: 'cold', name: '凉菜' },
      { id: 'staple', name: '主食' },
      { id: 'soup', name: '汤品' },
      { id: 'dessert', name: '甜品' }
    ],
    // 当前选中的分类
    activeCategoryId: 'all',
    // 搜索关键词
    searchKeyword: '',
    // 菜品列表
    dishes: [],
    // 选中的菜品
    selectedDishes: [],
    // 加载状态
    loading: false
  },

  onLoad() {
    console.log('菜品管理页面加载');
    const userInfo = wx.getStorageSync('userInfo');
    if (!userInfo || !userInfo.role || (userInfo.role !== 'staff' && userInfo.role !== 'staff_restaurant')) {
      wx.showToast({ title: '无权限访问', icon: 'none' });
      setTimeout(() => {
        wx.navigateBack();
      }, 1000);
      return;
    }
    this.loadDishes();
  },

  onShow() {
    console.log('菜品管理页面显示');
    // 每次显示页面时刷新菜品列表，确保编辑或添加菜品后数据是最新的
    this.loadDishes();
  },

  // 加载菜品列表
  loadDishes() {
    this.setData({ loading: true });
    restaurantApi.getDishes()
      .then(res => {
        console.log('菜品数据:', res);
        // 检查响应格式
        if (res.items) {
          // 直接使用 res.items，因为后端返回的格式是 { "items": [...], "total": ..., "page": ..., "page_size": ... }
          const dishes = res.items || [];
          // 转换菜品数据格式
          const formattedDishes = dishes.map(dish => ({
            id: dish.id,
            name: dish.name,
            description: dish.description,
            price: dish.price,
            image: dish.image,
            status: dish.status,
            category: dish.category_id
          }));
          this.setData({ dishes: formattedDishes });
        } else if (res.code === 200 && res.data && res.data.items) {
          // 兼容其他可能的响应格式
          const dishes = res.data.items || [];
          // 转换菜品数据格式
          const formattedDishes = dishes.map(dish => ({
            id: dish.id,
            name: dish.name,
            description: dish.description,
            price: dish.price,
            image: dish.image,
            status: dish.status,
            category: dish.category_id
          }));
          this.setData({ dishes: formattedDishes });
        }
      })
      .catch(err => {
        console.error('获取菜品列表失败:', err);
        wx.showToast({ title: '获取菜品失败', icon: 'none' });
      })
      .finally(() => {
        this.setData({ loading: false });
      });
  },

  // 返回上一页
  goBack() {
    wx.navigateBack();
  },

  // 添加菜品
  addDish() {
    wx.navigateTo({
      url: '/pages/worker/restaurant/dishes/edit'
    });
  },

  // 编辑菜品
  editDish(e) {
    const dishId = e.currentTarget.dataset.id;
    wx.navigateTo({
      url: `/pages/worker/restaurant/dishes/edit?id=${dishId}`
    });
  },

  // 切换菜品状态
  toggleStatus(e) {
    const dishId = e.currentTarget.dataset.id;
    const currentStatus = e.currentTarget.dataset.status;
    const newStatus = currentStatus === 'PUBLISHED' ? 'UNPUBLISHED' : 'PUBLISHED';
    
    wx.showLoading({ title: '更新中...' });
    
    // 调用API更新菜品状态
    restaurantApi.updateDish(dishId, { status: newStatus })
      .then(res => {
        console.log('更新菜品状态成功:', res);
        const updatedDishes = this.data.dishes.map(dish => {
          if (dish.id === dishId) {
            return { ...dish, status: newStatus };
          }
          return dish;
        });
        
        this.setData({ dishes: updatedDishes });
        wx.hideLoading();
        wx.showToast({
          title: newStatus === 'PUBLISHED' ? '已上架' : '已下架',
          icon: 'success',
          duration: 1500
        });
      })
      .catch(err => {
        console.error('更新菜品状态失败:', err);
        wx.hideLoading();
        wx.showToast({
          title: '更新失败，请重试',
          icon: 'none'
        });
      });
  },

  // 删除菜品
  deleteDish(e) {
    const dishId = e.currentTarget.dataset.id;
    
    wx.showModal({
      title: '删除菜品',
      content: '确定要删除这个菜品吗？此操作不可恢复。',
      success: (res) => {
        if (res.confirm) {
          wx.showLoading({ title: '删除中...' });
          
          // 调用API删除菜品
          restaurantApi.deleteDish(dishId)
            .then(res => {
              console.log('删除菜品成功:', res);
              const updatedDishes = this.data.dishes.filter(dish => dish.id !== dishId);
              
              // 更新选中的菜品列表，移除已删除的菜品
              const updatedSelectedDishes = this.data.selectedDishes.filter(id => id !== dishId);
              
              this.setData({ 
                dishes: updatedDishes,
                selectedDishes: updatedSelectedDishes
              });
              wx.hideLoading();
              wx.showToast({
                title: '删除成功',
                icon: 'success',
                duration: 1500
              });
            })
            .catch(err => {
              console.error('删除菜品失败:', err);
              wx.hideLoading();
              wx.showToast({
                title: '删除失败，请重试',
                icon: 'none'
              });
            });
        }
      }
    });
  },

  // 搜索输入
  onSearchInput(e) {
    const keyword = e.detail.value;
    this.setData({ searchKeyword: keyword });
    // 这里可以添加搜索逻辑
  },

  // 清除搜索
  clearSearch() {
    this.setData({ searchKeyword: '' });
  },

  // 显示筛选
  showFilter() {
    // 这里可以添加筛选逻辑
    wx.showToast({
      title: '筛选功能开发中',
      icon: 'none',
      duration: 1500
    });
  },

  // 选择分类
  selectCategory(e) {
    const categoryId = e.currentTarget.dataset.id;
    this.setData({ activeCategoryId: categoryId });
    // 这里可以添加分类筛选逻辑
  },

  // 切换选择菜品
  toggleSelectDish(e) {
    const dishId = e.currentTarget.dataset.id;
    let selectedDishes = [...this.data.selectedDishes];
    
    if (selectedDishes.includes(dishId)) {
      selectedDishes = selectedDishes.filter(id => id !== dishId);
    } else {
      selectedDishes.push(dishId);
    }
    
    this.setData({ selectedDishes });
  },

  // 批量上架
  batchPublish() {
    if (this.data.selectedDishes.length === 0) {
      wx.showToast({ title: '请选择菜品', icon: 'none' });
      return;
    }
    
    // 模拟API调用
    wx.showLoading({ title: '批量上架中...' });
    setTimeout(() => {
      const updatedDishes = this.data.dishes.map(dish => {
        if (this.data.selectedDishes.includes(dish.id)) {
          return { ...dish, status: 'PUBLISHED' };
        }
        return dish;
      });
      
      this.setData({ 
        dishes: updatedDishes,
        selectedDishes: []
      });
      wx.hideLoading();
      wx.showToast({
        title: '批量上架成功',
        icon: 'success',
        duration: 1500
      });
    }, 800);
  },

  // 批量下架
  batchUnpublish() {
    if (this.data.selectedDishes.length === 0) {
      wx.showToast({ title: '请选择菜品', icon: 'none' });
      return;
    }
    
    // 模拟API调用
    wx.showLoading({ title: '批量下架中...' });
    setTimeout(() => {
      const updatedDishes = this.data.dishes.map(dish => {
        if (this.data.selectedDishes.includes(dish.id)) {
          return { ...dish, status: 'UNPUBLISHED' };
        }
        return dish;
      });
      
      this.setData({ 
        dishes: updatedDishes,
        selectedDishes: []
      });
      wx.hideLoading();
      wx.showToast({
        title: '批量下架成功',
        icon: 'success',
        duration: 1500
      });
    }, 800);
  },

  // 取消选择
  cancelSelection() {
    this.setData({ selectedDishes: [] });
  },

  // 下拉刷新
  onPullDownRefresh() {
    this.loadDishes();
    wx.stopPullDownRefresh();
  }
});
// 引入 API
const { restaurantApi } = require('../../utils/api');

Page({
  data: {
    // 分类列表
    categories: [
      { id: 'all', name: '全部' },
      { id: 'hot', name: '热菜' },
      { id: 'cold', name: '凉菜' },
      { id: 'staple', name: '主食' },
      { id: 'soup', name: '汤品' },
      { id: 'dessert', name: '甜品' },
      { id: 'sichuan', name: '川菜' },
      { id: 'cantonese', name: '粤菜' },
      { id: 'spicy', name: '辣' },
      { id: 'non-spicy', name: '不辣' }
    ],
    // 当前选中的分类
    activeCategoryId: 'all',
    // 菜品列表
    dishes: [],
    // 购物车数据
    cart: [],
    // 购物车商品数量
    cartCount: 0,
    // 购物车总价
    totalPrice: 0,
    // 购物车面板显示状态
    cartPanelVisible: false,
    // 加载状态
    loading: false,
    // 图片预览
    previewVisible: false,
    previewImage: '',
    // 分页
    page: 1,
    pageSize: 10,
    // 是否还有更多数据
    hasMore: true,
    // 搜索关键词
    searchKeyword: '',
    // 当前用户ID
    userId: null
  },

  onLoad() {
    console.log('餐厅页面加载');
    // 获取当前用户ID
    const userInfo = wx.getStorageSync('userInfo');
    this.setData({
      userId: userInfo.id || userInfo.user_id || 1
    });
    // 加载购物车数据
    this.loadCart();
    this.loadDishes();
  },

  // 获取用户特定的购物车键
  getCartKey() {
    return `cart_${this.data.userId}`;
  },

  // 加载购物车数据
  loadCart() {
    const cart = wx.getStorageSync(this.getCartKey()) || [];
    const cartCount = cart.reduce((total, item) => total + item.quantity, 0);
    const totalPrice = this.calculateTotalPrice(cart);
    this.setData({
      cart,
      cartCount,
      totalPrice
    });
  },

  // 保存购物车数据
  saveCart() {
    wx.setStorageSync(this.getCartKey(), this.data.cart);
  },

  // 选择分类
  selectCategory(e) {
    const categoryId = e.currentTarget.dataset.id;
    this.setData({
      activeCategoryId: categoryId,
      page: 1,
      dishes: [],
      hasMore: true
    });
    this.loadDishes();
  },

  // 搜索输入
  onSearchInput(e) {
    const keyword = e.detail.value;
    this.setData({
      searchKeyword: keyword,
      page: 1,
      dishes: [],
      hasMore: true
    });
    this.loadDishes();
  },

  // 清除搜索
  clearSearch() {
    this.setData({
      searchKeyword: '',
      page: 1,
      dishes: [],
      hasMore: true
    });
    this.loadDishes();
  },

  // 加载菜品
  async loadDishes() {
    if (this.data.loading || !this.data.hasMore) return;

    this.setData({ loading: true });

    try {
      // 从后端API获取菜品数据
      const params = {
        page: this.data.page,
        page_size: this.data.pageSize,
        keyword: this.data.searchKeyword
      };
      
      // 处理分类ID，将前端的字符串分类转换为后端的数字分类
      if (this.data.activeCategoryId !== 'all') {
        // 映射前端分类ID到后端分类ID
        const categoryMap = {
          'hot': 1, // 热菜
          'cold': 2, // 凉菜
          'staple': 4, // 主食
          'soup': 3, // 汤品
          'dessert': 5, // 甜品
          'sichuan': 1, // 川菜 -> 热菜
          'cantonese': 1, // 粤菜 -> 热菜
          'spicy': 1, // 辣 -> 热菜
          'non-spicy': 2 // 不辣 -> 凉菜
        };
        const categoryId = categoryMap[this.data.activeCategoryId];
        if (categoryId) {
          params.category_id = categoryId;
        }
      }
      
      const response = await restaurantApi.getDishes(params);
      
      // 处理后端返回的数据格式
      let dishes = [];
      if (response.items) {
        // 后端返回的格式是 { "items": [...], "total": ..., "page": ..., "page_size": ... }
        dishes = response.items || [];
      } else if (response.code === 200 && response.data && response.data.items) {
        // 兼容其他可能的响应格式
        dishes = response.data.items || [];
      }
      
      // 转换菜品数据格式，确保状态值正确，并过滤掉未上架的菜品
      const formattedDishes = dishes
        .filter(dish => dish.status === 'PUBLISHED') // 只显示已上架的菜品
        .map(dish => ({
          id: dish.id,
          name: dish.name,
          description: dish.description,
          price: dish.price,
          image: dish.image,
          status: dish.status,
          category: dish.category_id,
          sales: dish.sales || 0 // 添加月售数据，默认为0
        }));
      
      // 更新数据
      this.setData({
        dishes: [...this.data.dishes, ...formattedDishes],
        loading: false,
        hasMore: formattedDishes.length === this.data.pageSize,
        page: this.data.page + 1
      });
    } catch (error) {
      console.error('加载菜品失败:', error);
      this.setData({ 
        loading: false,
        dishes: [],
        hasMore: false
      });
      
      // 显示错误提示
      wx.showToast({
        title: '加载菜品失败，请检查网络连接',
        icon: 'none',
        duration: 2000
      });
    }
  },

  // 加载更多菜品
  loadMoreDishes() {
    this.loadDishes();
  },

  // 预览菜品图片
  previewDishImage(e) {
    const image = e.currentTarget.dataset.image;
    this.setData({
      previewVisible: true,
      previewImage: image
    });
  },

  // 关闭图片预览
  closePreview() {
    this.setData({ previewVisible: false });
  },

  // 打开购物车
  openCart() {
    wx.navigateTo({
      url: '/pages/restaurant/cart'
    });
  },

  // 返回上一页
  goBack() {
    wx.navigateBack();
  },

  // 添加菜品
  addDish(e) {
    const dishId = e.currentTarget.dataset.id;
    const dish = this.data.dishes.find(item => item.id === dishId);
    
    if (dish) {
      let cart = [...this.data.cart];
      const existingItem = cart.find(item => item.id === dishId);
      
      if (existingItem) {
        // 商品已在购物车中，增加数量
        existingItem.quantity += 1;
      } else {
        // 商品不在购物车中，添加新商品
        cart.push({
          ...dish,
          quantity: 1
        });
      }
      
      // 计算购物车商品数量
      const cartCount = cart.reduce((total, item) => total + item.quantity, 0);
      // 计算购物车总价
      const totalPrice = this.calculateTotalPrice(cart);
      
      // 更新购物车数据
      this.setData({
        cart,
        cartCount,
        totalPrice
      });
      
      // 保存到本地存储
      this.saveCart();
      
      // 显示成功提示
      wx.showToast({
        title: '已添加到购物车',
        icon: 'success',
        duration: 1500
      });
    }
  },

  // 计算购物车总价
  calculateTotalPrice(cart) {
    const targetCart = cart || this.data.cart;
    const totalPrice = targetCart.reduce((total, item) => total + item.price * item.quantity, 0);
    return totalPrice;
  },

  // 切换购物车面板
  toggleCart() {
    this.setData({
      cartPanelVisible: !this.data.cartPanelVisible
    });
  },

  // 减少商品数量
  decreaseQuantity(e) {
    const dishId = e.currentTarget.dataset.id;
    let cart = [...this.data.cart];
    const existingItem = cart.find(item => item.id === dishId);
    
    if (existingItem) {
      if (existingItem.quantity > 1) {
        existingItem.quantity -= 1;
      } else {
        // 数量为1时，从购物车中移除
        cart = cart.filter(item => item.id !== dishId);
      }
      
      // 计算购物车商品数量
      const cartCount = cart.reduce((total, item) => total + item.quantity, 0);
      // 计算购物车总价
      const totalPrice = this.calculateTotalPrice(cart);
      
      // 更新购物车数据
      this.setData({
        cart,
        cartCount,
        totalPrice
      });
      
      // 保存到本地存储
      this.saveCart();
    }
  },

  // 增加商品数量
  increaseQuantity(e) {
    const dishId = e.currentTarget.dataset.id;
    let cart = [...this.data.cart];
    const existingItem = cart.find(item => item.id === dishId);
    
    if (existingItem) {
      existingItem.quantity += 1;
      
      // 计算购物车商品数量
      const cartCount = cart.reduce((total, item) => total + item.quantity, 0);
      // 计算购物车总价
      const totalPrice = this.calculateTotalPrice(cart);
      
      // 更新购物车数据
      this.setData({
        cart,
        cartCount,
        totalPrice
      });
      
      // 保存到本地存储
      this.saveCart();
    }
  },

  // 结算
  checkout() {
    if (this.data.cart.length === 0) {
      wx.showToast({
        title: '购物车是空的',
        icon: 'none',
        duration: 1500
      });
      return;
    }
    
    // 跳转到结算页面
    wx.navigateTo({
      url: '/pages/restaurant/checkout'
    });
  },

  // 下拉刷新
  async onPullDownRefresh() {
    this.setData({
      page: 1,
      dishes: [],
      hasMore: true
    });
    await this.loadDishes();
    wx.stopPullDownRefresh();
  }
});
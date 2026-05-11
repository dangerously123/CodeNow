Page({
  data: {
    // 购物车数据
    cart: [],
    // 购物车商品数量
    cartCount: 0,
    // 总价格
    totalPrice: 0,
    // 当前用户ID
    userId: null
  },

  onLoad() {
    console.log('购物车页面加载');
    // 获取当前用户ID
    const userInfo = wx.getStorageSync('userInfo');
    this.setData({
      userId: userInfo.id || userInfo.user_id || 1
    });
    this.loadCart();
  },

  onShow() {
    console.log('购物车页面显示');
    this.loadCart();
  },

  // 获取用户特定的购物车键
  getCartKey() {
    return `cart_${this.data.userId}`;
  },

  // 加载购物车数据
  loadCart() {
    const cart = wx.getStorageSync(this.getCartKey()) || [];
    const cartCount = cart.reduce((total, item) => total + item.quantity, 0);
    const totalPrice = cart.reduce((total, item) => total + item.price * item.quantity, 0);
    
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

  // 返回上一页
  goBack() {
    wx.navigateBack();
  },

  // 去购物
  goShopping() {
    wx.navigateTo({
      url: '/pages/restaurant/restaurant'
    });
  },

  // 增加商品数量
  increaseQuantity(e) {
    const dishId = e.currentTarget.dataset.id;
    let cart = [...this.data.cart];
    const item = cart.find(item => item.id === dishId);
    
    if (item) {
      item.quantity += 1;
      
      const cartCount = cart.reduce((total, item) => total + item.quantity, 0);
      const totalPrice = cart.reduce((total, item) => total + item.price * item.quantity, 0);
      
      this.setData({
        cart,
        cartCount,
        totalPrice
      });
      
      this.saveCart();
    }
  },

  // 减少商品数量
  decreaseQuantity(e) {
    const dishId = e.currentTarget.dataset.id;
    let cart = [...this.data.cart];
    const item = cart.find(item => item.id === dishId);
    
    if (item) {
      if (item.quantity > 1) {
        item.quantity -= 1;
      } else {
        // 商品数量为1时，询问是否删除
        wx.showModal({
          title: '确认删除',
          content: '确定要删除这个商品吗？',
          success: (res) => {
            if (res.confirm) {
              cart = cart.filter(item => item.id !== dishId);
              this.updateCart(cart);
            }
          }
        });
        return;
      }
      
      const cartCount = cart.reduce((total, item) => total + item.quantity, 0);
      const totalPrice = cart.reduce((total, item) => total + item.price * item.quantity, 0);
      
      this.setData({
        cart,
        cartCount,
        totalPrice
      });
      
      this.saveCart();
    }
  },

  // 删除商品
  removeItem(e) {
    const dishId = e.currentTarget.dataset.id;
    wx.showModal({
      title: '确认删除',
      content: '确定要删除这个商品吗？',
      success: (res) => {
        if (res.confirm) {
          let cart = [...this.data.cart];
          cart = cart.filter(item => item.id !== dishId);
          this.updateCart(cart);
        }
      }
    });
  },

  // 更新购物车数据
  updateCart(cart) {
    const cartCount = cart.reduce((total, item) => total + item.quantity, 0);
    const totalPrice = cart.reduce((total, item) => total + item.price * item.quantity, 0);
    
    this.setData({
      cart,
      cartCount,
      totalPrice
    });
    
    this.saveCart();
  },

  // 去结算
  checkout() {
    wx.showToast({
      title: '结算功能开发中',
      icon: 'none'
    });
  },

  // 清空购物车
  clearCart() {
    if (this.data.cart.length === 0) {
      wx.showToast({
        title: '购物车已为空',
        icon: 'none'
      });
      return;
    }

    wx.showModal({
      title: '确认清空',
      content: '确定要清空购物车吗？',
      success: (res) => {
        if (res.confirm) {
          wx.removeStorageSync('cart');
          this.setData({
            cart: [],
            cartCount: 0,
            totalPrice: 0
          });
          wx.showToast({
            title: '购物车已清空',
            icon: 'success'
          });
        }
      }
    });
  }
});
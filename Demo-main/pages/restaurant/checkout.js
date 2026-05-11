// 引入 API
const { restaurantApi } = require('../../utils/api');

Page({
  data: {
    // 购物车数据
    cart: [],
    // 收货地址
    address: null,
    // 地址列表
    addresses: [],
    // 联系信息
    contactInfo: {
      remark: ''
    },
    // 价格信息
    subtotal: 0, // 商品总价
    deliveryFee: 0, // 配送费
    totalPrice: 0, // 总计
    // 提交状态
    submitting: false,
    // 当前用户ID
    userId: null,
    // 地址选择弹窗显示状态
    showAddressModal: false
  },

  onLoad() {
    console.log('结算页面加载');
    // 获取当前用户ID
    const userInfo = wx.getStorageSync('userInfo');
    this.setData({
      userId: userInfo.id || userInfo.user_id || 1
    });
    // 加载购物车数据
    this.loadCart();
    // 加载地址信息（从后端API）
    this.loadAddressesFromAPI();
  },

  onShow() {
    console.log('结算页面显示');
    // 刷新地址信息（从地址编辑页面返回时更新）
    this.loadAddressesFromAPI();
    // 刷新购物车数据
    this.loadCart();
  },

  // 获取用户特定的键前缀
  getUserKey(prefix) {
    return `${prefix}_${this.data.userId}`;
  },

  // 加载购物车数据
  loadCart() {
    const cart = wx.getStorageSync(this.getUserKey('cart')) || [];
    this.setData({ cart });
    // 计算价格
    this.calculatePrice();
  },

  // 从后端API加载地址列表
  async loadAddressesFromAPI() {
    try {
      const response = await restaurantApi.getUserAddresses();
      if (response && response.code === 200 && response.data) {
        const addresses = response.data;
        // 找到上次使用的地址或默认地址
        let address = null;
        // 优先选择默认地址
        const defaultAddress = addresses.find(addr => addr.is_default);
        if (defaultAddress) {
          address = defaultAddress;
        } else {
          // 其次选择上次使用的地址
          const lastUsedAddress = addresses.find(addr => addr.is_last_used);
          if (lastUsedAddress) {
            address = lastUsedAddress;
          } else if (addresses.length > 0) {
            // 否则选择第一个地址
            address = addresses[0];
          }
        }
        this.setData({ 
          address,
          addresses 
        });
      }
    } catch (error) {
      console.error('加载地址列表失败:', error);
      // 如果API调用失败，尝试从本地存储加载
      this.loadAddressFromLocal();
    }
  },

  // 从本地存储加载地址（降级方案）
  loadAddressFromLocal() {
    const addresses = wx.getStorageSync(this.getUserKey('addresses')) || [];
    const lastUsedAddressId = wx.getStorageSync(this.getUserKey('lastUsedAddressId'));
    
    let address = null;
    if (lastUsedAddressId && addresses.length > 0) {
      address = addresses.find(addr => addr.id === lastUsedAddressId);
    }
    
    if (!address && addresses.length > 0) {
      address = addresses[0];
    }
    
    this.setData({ 
      address,
      addresses 
    });
  },

  // 选择地址
  chooseAddress() {
    this.setData({ showAddressModal: true });
  },
  
  // 关闭地址选择弹窗
  closeAddressModal() {
    this.setData({ showAddressModal: false });
  },
  
  // 阻止弹窗内容区域点击关闭
  preventClose() {
    // 空函数，阻止事件冒泡
  },
  
  // 选择地址
  async selectAddress(e) {
    const addressId = e.currentTarget.dataset.id;
    const { addresses } = this.data;
    
    const selectedAddress = addresses.find(addr => String(addr.id) === String(addressId));
    if (selectedAddress) {
      this.setData({ 
        address: selectedAddress,
        showAddressModal: false 
      });
      // 调用API设置为上次使用地址
      try {
        await restaurantApi.setLastUsedAddress(addressId);
      } catch (error) {
        console.error('设置上次使用地址失败:', error);
      }
    }
  },

  // 从微信获取地址
  getAddressFromWechat() {
    wx.chooseAddress({
      success: (res) => {
        console.log('选择地址成功:', res);
        const addressData = {
          name: res.userName,
          phone: res.telNumber,
          detail: res.provinceName + res.cityName + res.countyName + res.detailInfo,
          gateway: '',
          is_default: false
        };
        // 调用API保存地址
        this.saveAddressToAPI(addressData);
      },
      fail: (err) => {
        console.error('选择地址失败:', err);
        wx.showToast({
          title: '选择地址失败',
          icon: 'none'
        });
      }
    });
  },

  // 通过API保存地址
  async saveAddressToAPI(addressData) {
    try {
      const response = await restaurantApi.createAddress(addressData);
      if (response && response.code === 201) {
        const newAddress = response.data;
        this.setData({ address: newAddress });
        // 刷新地址列表
        await this.loadAddressesFromAPI();
        wx.showToast({ title: '地址保存成功', icon: 'success' });
      }
    } catch (error) {
      console.error('保存地址失败:', error);
      wx.showToast({ title: '保存地址失败', icon: 'none' });
    }
  },

  // 显示手动填写地址表单
  showManualAddressForm() {
    this.setData({ showAddressModal: false });
    wx.navigateTo({
      url: '/pages/restaurant/address-edit'
    });
  },

  // 编辑地址
  editAddress(e) {
    const { id, item } = e.currentTarget.dataset;
    this.setData({ showAddressModal: false });
    wx.navigateTo({
      url: `/pages/restaurant/address-edit?id=${id}`
    });
  },

  // 删除地址
  async deleteAddress(e) {
    const addressId = e.currentTarget.dataset.id;
    
    wx.showModal({
      title: '确认删除',
      content: '确定要删除这个收货地址吗？',
      confirmColor: '#ff4d4f',
      success: async (res) => {
        if (res.confirm) {
          try {
            const response = await restaurantApi.deleteAddress(addressId);
            if (response && response.code === 200) {
              wx.showToast({
                title: '删除成功',
                icon: 'success'
              });
              // 刷新地址列表
              await this.loadAddressesFromAPI();
            }
          } catch (error) {
            console.error('删除地址失败:', error);
            wx.showToast({
              title: '删除失败',
              icon: 'none'
            });
          }
        }
      }
    });
  },

  // 计算价格
  calculatePrice() {
    const { cart, deliveryFee } = this.data;
    const subtotal = cart.reduce((total, item) => total + item.price * item.quantity, 0);
    const totalPrice = subtotal + deliveryFee;
    
    this.setData({
      subtotal,
      totalPrice
    });
  },

  // 输入备注
  onRemarkInput(e) {
    this.setData({ 'contactInfo.remark': e.detail.value });
  },

  // 提交订单
  async submitOrder() {
    const { cart, address, contactInfo } = this.data;
    
    if (!address) {
      wx.showToast({ title: '请选择收货地址', icon: 'none' });
      return;
    }
    
    if (cart.length === 0) {
      wx.showToast({ title: '购物车是空的', icon: 'none' });
      return;
    }
    
    this.setData({ submitting: true });
    
    try {
      const orderData = {
        address: address.detail,
        items: cart.map(item => ({
          dish_id: item.id,
          quantity: item.quantity,
          price: item.price
        })),
        remark: contactInfo.remark
      };
      
      const response = await restaurantApi.createOrder(orderData);
      
      if (response.code === 201) {
        wx.setStorageSync(this.getUserKey('cart'), []);
        
        wx.showToast({
          title: '订单提交成功',
          icon: 'success',
          duration: 2000
        });
        
        setTimeout(() => {
          wx.navigateTo({
            url: '/pages/worker/restaurant/orders/index'
          });
        }, 2000);
      } else {
        wx.showToast({ title: '订单提交失败', icon: 'none' });
      }
    } catch (error) {
      console.error('提交订单失败:', error);
      wx.showToast({ title: '订单提交失败，请稍后重试', icon: 'none' });
    } finally {
      this.setData({ submitting: false });
    }
  },

  // 返回上一页
  goBack() {
    wx.navigateBack();
  }
});

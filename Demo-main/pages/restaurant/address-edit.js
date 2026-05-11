// 引入 API
const { restaurantApi } = require('../../utils/api');

Page({
  data: {
    address: {
      id: null,
      name: '',
      phone: '',
      gateway: '',
      detail: '',
      isDefault: false
    },
    userId: null
  },

  onLoad(options) {
    console.log('地址编辑页面加载');
    const userInfo = wx.getStorageSync('userInfo');
    this.setData({
      userId: userInfo.id || userInfo.user_id || 1
    });
    
    // 如果是编辑模式，加载现有地址
    if (options && options.id) {
      // 更新导航栏标题
      wx.setNavigationBarTitle({
        title: '编辑收货地址'
      });
      this.loadAddress(options.id);
    }
  },

  // 加载现有地址
  async loadAddress(addressId) {
    try {
      const response = await restaurantApi.getAddress(addressId);
      if (response && response.code === 200 && response.data) {
        const addr = response.data;
        this.setData({
          address: {
            id: addr.id,
            name: addr.name || '',
            phone: addr.phone || '',
            gateway: addr.gateway || '',
            detail: addr.detail || '',
            isDefault: addr.is_default || false
          }
        });
      }
    } catch (error) {
      console.error('加载地址失败:', error);
    }
  },

  // 输入姓名
  onNameInput(e) {
    this.setData({ 'address.name': e.detail.value });
  },

  // 输入电话
  onPhoneInput(e) {
    this.setData({ 'address.phone': e.detail.value });
  },

  // 输入门户号
  onGatewayInput(e) {
    this.setData({ 'address.gateway': e.detail.value });
  },

  // 输入详细地址
  onDetailInput(e) {
    this.setData({ 'address.detail': e.detail.value });
  },

  // 切换默认地址
  toggleDefault() {
    const { isDefault } = this.data.address;
    this.setData({ 'address.isDefault': !isDefault });
  },

  // 保存地址
  async saveAddress() {
    const { id, name, phone, gateway, detail, isDefault } = this.data.address;
    
    // 验证数据
    if (!name) {
      wx.showToast({ title: '请输入姓名', icon: 'none' });
      return;
    }
    
    if (!phone) {
      wx.showToast({ title: '请输入联系电话', icon: 'none' });
      return;
    }
    
    if (!detail && !gateway) {
      wx.showToast({ title: '请输入地址信息', icon: 'none' });
      return;
    }
    
    // 使用详细地址，如果没有则使用门户号
    const addressDetail = detail || gateway;
    
    try {
      let response;
      if (id) {
        // 更新现有地址
        response = await restaurantApi.updateAddress(id, {
          name,
          phone,
          gateway,
          detail: addressDetail,
          is_default: isDefault
        });
      } else {
        // 创建新地址
        response = await restaurantApi.createAddress({
          name,
          phone,
          gateway,
          detail: addressDetail,
          is_default: isDefault
        });
      }
      
      if (response && (response.code === 200 || response.code === 201)) {
        wx.showToast({
          title: id ? '地址更新成功' : '地址保存成功',
          icon: 'success'
        });
        
        setTimeout(() => {
          wx.navigateBack();
        }, 1500);
      } else {
        wx.showToast({ title: '保存失败', icon: 'none' });
      }
    } catch (error) {
      console.error('保存地址失败:', error);
      wx.showToast({ title: '保存失败，请稍后重试', icon: 'none' });
    }
  },

  // 返回上一页
  goBack() {
    wx.navigateBack();
  }
});

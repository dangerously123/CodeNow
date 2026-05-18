const { restaurantApi } = require('../../../../utils/api');

Page({
  data: {
    // 菜品ID，编辑时会传入
    dishId: null,
    // 菜品信息
    dish: {
      name: '',
      description: '',
      price: 0,
      category_id: 1,
      status: 'PUBLISHED',
      image: '',
      images: [],
      stock: 0,
      specifications: []
    },
    // 菜品分类
    categories: [],
    // 分类名称
    categoryName: '',
    // 分类选择器的索引
    categoryIndex: 0,
    // 加载状态
    loading: false,
    // 提交中状态
    submitting: false
  },

  onLoad(options) {
    console.log('菜品编辑页面加载', options);
    this.setData({ dishId: options.id });
    this.loadCategories();
    if (options.id) {
      this.loadDishDetail(options.id);
    }
  },

  // 加载菜品分类
  loadCategories() {
    this.setData({ loading: true });
    restaurantApi.getCategories()
      .then(res => {
        console.log('菜品分类数据:', res);
        // 检查响应格式
        if (res.items) {
          // 直接使用 res.items，因为后端返回的格式是 { "items": [...], "total": ..., "page": ..., "page_size": ... }
          const categories = res.items || [];
          this.setData({ categories });
          // 更新分类名称
          this.updateCategoryName();
        } else if (res.code === 200 && res.data && res.data.items) {
          // 兼容其他可能的响应格式
          const categories = res.data.items || [];
          this.setData({ categories });
          // 更新分类名称
          this.updateCategoryName();
        }
      })
      .catch(err => {
        console.error('获取菜品分类失败:', err);
        wx.showToast({ title: '获取分类失败', icon: 'none' });
      })
      .finally(() => {
        this.setData({ loading: false });
      });
  },

  // 更新分类名称和选择器索引
  updateCategoryName() {
    const { categories, dish } = this.data;
    const category = categories.find(c => c.id == dish.category_id);
    const categoryIndex = categories.findIndex(c => c.id == dish.category_id);
    this.setData({
      categoryName: category ? category.name : '',
      categoryIndex: categoryIndex >= 0 ? categoryIndex : 0
    });
  },

  // 加载菜品详情
  loadDishDetail(dishId) {
    this.setData({ loading: true });
    // 调用API获取菜品详情
    restaurantApi.getDish(dishId)
      .then(res => {
        console.log('获取菜品详情响应:', res);
        // 检查响应格式
        if (res.id) {
          // 直接使用 res，因为后端返回的是 DishResponse 模型
          this.setData({ dish: res });
          // 更新分类名称
          this.updateCategoryName();
        } else if (res.code === 200 && res.data) {
          // 兼容其他可能的响应格式
          this.setData({ dish: res.data });
          // 更新分类名称
          this.updateCategoryName();
        } else {
          wx.showToast({ title: '获取菜品详情失败', icon: 'none' });
        }
      })
      .catch(err => {
        console.error('获取菜品详情失败:', err);
        wx.showToast({ title: '获取菜品详情失败', icon: 'none' });
      })
      .finally(() => {
        this.setData({ loading: false });
      });
  },

  // 输入名称
  onNameInput(e) {
    this.setData({ 'dish.name': e.detail.value });
  },

  // 输入描述
  onDescriptionInput(e) {
    this.setData({ 'dish.description': e.detail.value });
  },

  // 输入价格
  onPriceInput(e) {
    const price = parseFloat(e.detail.value) || 0;
    this.setData({ 'dish.price': price });
  },

  // 输入库存
  onStockInput(e) {
    const stock = parseInt(e.detail.value) || 0;
    this.setData({ 'dish.stock': stock });
  },

  // 选择分类
  onCategoryChange(e) {
    const { categories } = this.data;
    const index = e.detail.value;
    const category = categories[index];
    if (category) {
      this.setData({ 
        'dish.category_id': category.id,
        categoryIndex: index
      });
      // 更新分类名称
      this.updateCategoryName();
    }
  },

  // 选择状态
  onStatusChange(e) {
    const status = e.detail.value === 0 ? 'PUBLISHED' : 'UNPUBLISHED';
    this.setData({ 'dish.status': status });
  },

  // 上传图片
  uploadImage() {
    wx.chooseImage({
      count: 1,
      sizeType: ['compressed'],
      sourceType: ['album', 'camera'],
      success: (res) => {
        const tempFilePaths = res.tempFilePaths;
        console.log('选择的图片:', tempFilePaths);
        
        // 显示上传中提示
        wx.showLoading({ title: '上传中...' });
        
        // 调用上传图片API
        const { API_URL } = require('../../../../../env.js');
        wx.uploadFile({
          url: `${API_URL}/upload/image`, // 上传图片的API地址
          filePath: tempFilePaths[0],
          name: 'file',
          success: (uploadRes) => {
            console.log('上传图片响应:', uploadRes);
            try {
              const data = JSON.parse(uploadRes.data);
              if (data.success && data.data && data.data.url) {
                // 使用服务器返回的永久URL
                this.setData({ 'dish.image': data.data.url });
                wx.showToast({ title: '上传成功', icon: 'success' });
              } else {
                wx.showToast({ title: '上传失败', icon: 'none' });
              }
            } catch (error) {
              console.error('解析上传响应失败:', error);
              wx.showToast({ title: '上传失败', icon: 'none' });
            }
          },
          fail: (error) => {
            console.error('上传图片失败:', error);
            wx.showToast({ title: '上传失败，请重试', icon: 'none' });
          },
          complete: () => {
            wx.hideLoading();
          }
        });
      }
    });
  },

  // 保存菜品
  saveDish() {
    const { dish, dishId } = this.data;
    
    // 验证数据
    if (!dish.name) {
      wx.showToast({ title: '请输入菜品名称', icon: 'none' });
      return;
    }
    if (dish.price <= 0) {
      wx.showToast({ title: '请输入正确的价格', icon: 'none' });
      return;
    }
    if (!dish.category_id) {
      wx.showToast({ title: '请选择菜品分类', icon: 'none' });
      return;
    }

    this.setData({ submitting: true });
    
    // 调用API保存菜品
    const apiCall = dishId 
      ? restaurantApi.updateDish(dishId, dish)
      : restaurantApi.createDish(dish);
    
    apiCall
      .then(res => {
        console.log('保存菜品响应:', res);
        // 检查响应格式
        if (res.code === 200 || res.code === 201) {
          // 处理包含 code 字段的响应
          wx.showToast({
            title: dishId ? '修改成功' : '添加成功',
            icon: 'success',
            duration: 1500
          });
          setTimeout(() => {
            wx.navigateBack();
          }, 1500);
        } else if (res.id) {
          // 处理直接返回 DishResponse 模型的响应
          wx.showToast({
            title: dishId ? '修改成功' : '添加成功',
            icon: 'success',
            duration: 1500
          });
          setTimeout(() => {
            wx.navigateBack();
          }, 1500);
        } else {
          wx.showToast({ title: '保存失败', icon: 'none' });
        }
      })
      .catch(err => {
        console.error('保存菜品失败:', err);
        wx.showToast({ title: '保存失败', icon: 'none' });
      })
      .finally(() => {
        this.setData({ submitting: false });
      });
  },

  // 返回上一页
  goBack() {
    wx.navigateBack();
  }
});
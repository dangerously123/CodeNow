// 人员管理页面
const { usersApi, permissionApi } = require('../../../utils/api');

Page({
  data: {
    // 搜索表单
    searchForm: {
      phone: '',
      role: ''
    },
    // 角色选项
    roleOptions: [
      { label: '全部', value: '' },
      { label: '工作人员（维修）', value: 'staff_maintenance' },
      { label: '工作人员（场馆）', value: 'staff_venue' },
      { label: '工作人员（餐厅）', value: 'staff_restaurant' },
      { label: '普通用户', value: 'resident' }
    ],
    // 用于picker的角色选项（过滤掉空值）
    roleOptionsForPicker: [
      { label: '工作人员（维修）', value: 'staff_maintenance' },
      { label: '工作人员（场馆）', value: 'staff_venue' },
      { label: '工作人员（餐厅）', value: 'staff_restaurant' },
      { label: '普通用户', value: 'resident' }
    ],
    // 角色索引
    roleIndex: 0,
    // 用户列表
    users: [],
    // 分页信息
    currentPage: 1,
    pageSize: 10,
    total: 0,
    totalPages: 0,
    // 加载状态
    loading: false,
    // 提交状态
    submitting: false,
    // 对话框状态
    dialogVisible: false,
    // 是否编辑模式
    isEdit: false,
    // 用户表单
    userForm: {
      id: '',
      username: '',
      name: '',
      password: '',
      role: 'resident'
    },
    // 表单角色索引
    formRoleIndex: 6 // 默认普通用户
  },

  onLoad() {
    // 隐藏首页按钮（小房子）
    wx.hideHomeButton();
    // 权限检查
    this.checkPermission();
  },

  // 权限检查
  checkPermission() {
    const userInfo = wx.getStorageSync('userInfo') || {};
    let role = userInfo.role || '';
    
    // 将admin角色统一修改为manager
    if (role === 'admin') {
      role = 'manager';
    }
    
    // 只有管理员角色可以访问此页面
    const adminRoles = ['manager', 'director', 'section_chief'];
    if (!adminRoles.includes(role)) {
      wx.showToast({
        title: '权限不足，无法访问此页面',
        icon: 'none',
        duration: 2000
      });
      
      // 延迟跳转，确保用户看到提示
      setTimeout(() => {
        // 根据用户角色跳转到对应页面
        const roleRoutes = {
          'resident': '/pages/index/index',
          'staff': '/pages/worker/task/index',
          'staff_maintenance': '/pages/worker/task/index',
          'staff_venue': '/pages/worker/task/index',
          'staff_restaurant': '/pages/worker/task/index'
        };
        
        const targetUrl = roleRoutes[role] || '/pages/index/index';
        wx.redirectTo({ url: targetUrl });
      }, 1000);
      return;
    }
    
    // 权限验证通过，加载数据
    this.loadUsers();
  },
  
  // 返回管理界面
  navigateBack() {
    console.log('点击返回按钮，准备跳转到管理界面');
    wx.redirectTo({
      url: '/pages/manager/manage/index',
      success: function(res) {
        console.log('跳转成功', res);
      },
      fail: function(res) {
        console.log('跳转失败', res);
        wx.showToast({
          title: '跳转失败，请重试',
          icon: 'none',
          duration: 2000
        });
      }
    });
  },

  // 加载用户列表
  loadUsers() {
    const { currentPage, pageSize, searchForm } = this.data;
    const skip = (currentPage - 1) * pageSize;
    
    this.setData({ loading: true });
    
    usersApi.getUsers({
      skip,
      limit: pageSize,
      phone: searchForm.phone,
      role: searchForm.role || undefined
    })
    .then(res => {
      console.log('接口返回数据:', res);
      
      // 检查返回数据格式
      let users = [];
      let total = 0;
      
      if (Array.isArray(res)) {
        // 如果返回的是数组
        users = res;
        total = res.length;
      } else if (res.data && Array.isArray(res.data)) {
        // 如果返回的是 { data: [] }
        users = res.data;
        total = res.data.length;
      } else if (res.list && Array.isArray(res.list)) {
        // 如果返回的是 { list: [] }
        users = res.list;
        total = res.total || res.list.length;
      } else {
        console.error('返回数据格式不正确:', res);
        users = [];
        total = 0;
      }
      
      const totalPages = Math.ceil(total / pageSize);
      
      // 确保每个用户都有必要的属性，并转换为标准格式
      const processedUsers = users.map((user, index) => {
        console.log(`用户 ${index} 原始数据:`, user);
        
        // 尝试从不同字段获取角色信息
        let role = user.role || user.Role || user.role_id || user.roleId || user.RoleName || user.role_name || 'resident';
        
        // 确保角色值是字符串类型
        if (typeof role !== 'string') {
          role = String(role);
        }
        
        // 确保nickname字段存在
        const nickname = user.nickname || user.name || user.NickName || user.nickName || '';
        
        // 确保phone字段存在
        const phone = user.phone || user.Phone || user.phoneNumber || user.PhoneNumber || '';
        
        // 使用getRoleName函数转换角色名称
        const roleName = this.getRoleName(role);
        
        console.log(`用户 ${index} 角色值:`, role);
        console.log(`用户 ${index} 角色名称:`, roleName);
        console.log(`用户 ${index} 昵称:`, nickname);
        console.log(`用户 ${index} 电话:`, phone);
        
        const processedUser = {
          ...user,
          role: role,
          roleName: roleName,
          nickname: nickname,
          phone: phone,
          isWhitelist: false
        };
        
        console.log(`用户 ${index} 处理后数据:`, processedUser);
        return processedUser;
      });
      
      console.log('处理后的用户数据:', processedUsers);
      
      // 获取白名单用户ID列表
      this.loadWhitelistUsers(processedUsers);
    })
    .catch(err => {
      console.error('获取用户列表失败:', err);
      wx.showToast({
        title: '获取数据失败',
        icon: 'none',
        duration: 2000
      });
      this.setData({ loading: false });
    });
  },

  // 搜索输入变化
  onInputChange(e) {
    const { field } = e.currentTarget.dataset;
    const { value } = e.detail;
    
    this.setData({
      [`searchForm.${field}`]: value
    });
  },

  // 角色选择变化
  onRoleChange(e) {
    const { value } = e.detail;
    const roleValue = this.data.roleOptions[value].value;
    
    this.setData({
      roleIndex: value,
      [`searchForm.role`]: roleValue
    });
  },

  // 搜索
  search() {
    this.setData({ currentPage: 1 });
    this.loadUsers();
  },

  // 上一页
  prevPage() {
    if (this.data.currentPage > 1) {
      this.setData({ currentPage: this.data.currentPage - 1 });
      this.loadUsers();
    }
  },

  // 下一页
  nextPage() {
    if (this.data.currentPage < this.data.totalPages) {
      this.setData({ currentPage: this.data.currentPage + 1 });
      this.loadUsers();
    }
  },

  // 添加账号
  addAccount() {
    this.setData({
      isEdit: false,
      userForm: {
        id: '',
        username: '',
        name: '',
        password: '',
        role: 'resident'
      },
      formRoleIndex: 3, // 默认普通用户
      dialogVisible: true
    });
  },

  // 编辑账号
  editAccount(e) {
    const user = e.currentTarget.dataset.user;
    const roleIndex = this.data.roleOptionsForPicker.findIndex(opt => opt.value === user.role);
    
    this.setData({
      isEdit: true,
      userForm: {
        id: user.id,
        username: user.username,
        name: user.name || user.nickname || '',
        password: '',
        role: user.role
      },
      formRoleIndex: roleIndex >= 0 ? roleIndex : 4,
      dialogVisible: true
    });
  },

  // 表单输入变化
  onFormInput(e) {
    const { field } = e.currentTarget.dataset;
    const { value } = e.detail;
    
    this.setData({
      [`userForm.${field}`]: value
    });
  },

  // 表单角色选择变化
  onFormRoleChange(e) {
    const { value } = e.detail;
    const roleValue = this.data.roleOptionsForPicker[value].value;
    
    this.setData({
      formRoleIndex: value,
      [`userForm.role`]: roleValue
    });
  },

  // 关闭对话框
  closeDialog() {
    this.setData({ dialogVisible: false });
  },

  // 确认对话框
  confirmDialog() {
    const { userForm, isEdit } = this.data;
    
    // 表单验证
    if (!userForm.username) {
      wx.showToast({
        title: '请输入用户名',
        icon: 'none',
        duration: 2000
      });
      return;
    }
    
    if (!userForm.name) {
      wx.showToast({
        title: '请输入姓名',
        icon: 'none',
        duration: 2000
      });
      return;
    }
    
    if (!isEdit && !userForm.password) {
      wx.showToast({
        title: '请输入密码',
        icon: 'none',
        duration: 2000
      });
      return;
    }
    
    if (!userForm.role) {
      wx.showToast({
        title: '请选择角色',
        icon: 'none',
        duration: 2000
      });
      return;
    }
    
    this.setData({ submitting: true });
    
    const userData = {
      username: userForm.username,
      nickname: userForm.name,
      role: userForm.role
    };
    
    if (!isEdit) {
      userData.password = userForm.password;
    }
    
    if (isEdit) {
      // 更新用户
      usersApi.updateUser(userForm.id, userData)
        .then(res => {
          wx.showToast({
            title: '编辑成功',
            icon: 'success',
            duration: 2000
          });
          this.closeDialog();
          this.loadUsers();
        })
        .catch(err => {
          console.error('编辑用户失败:', err);
          wx.showToast({
            title: '编辑失败',
            icon: 'none',
            duration: 2000
          });
        })
        .finally(() => {
          this.setData({ submitting: false });
        });
    } else {
      // 创建用户
      usersApi.createUser(userData)
        .then(res => {
          wx.showToast({
            title: '添加成功',
            icon: 'success',
            duration: 2000
          });
          this.closeDialog();
          this.loadUsers();
        })
        .catch(err => {
          console.error('添加用户失败:', err);
          wx.showToast({
            title: '添加失败',
            icon: 'none',
            duration: 2000
          });
        })
        .finally(() => {
          this.setData({ submitting: false });
        });
    }
  },

  // 删除账号
  deleteAccount(e) {
    const id = e.currentTarget.dataset.id;
    
    wx.showModal({
      title: '确认删除',
      content: '确定要删除这个账号吗？',
      success: (res) => {
        if (res.confirm) {
          usersApi.deleteUser(id)
            .then(res => {
              wx.showToast({
                title: '删除成功',
                icon: 'success',
                duration: 2000
              });
              this.loadUsers();
            })
            .catch(err => {
              console.error('删除用户失败:', err);
              wx.showToast({
                title: '删除失败',
                icon: 'none',
                duration: 2000
              });
            });
        }
      }
    });
  },

  // 获取角色名称
  getRoleName(role) {
    // 确保 role 是字符串类型
    if (!role || typeof role !== 'string') {
      return '住户';
    }
    
    // 直接返回中文角色值
    if (/^[\u4e00-\u9fa5]+$/.test(role)) {
      return role;
    }
    
    const roleMap = {
      'admin': '管理员',
      'staff': '工作人员',
      'staff_maintenance': '工作人员（维修）',
      'staff_venue': '工作人员（场馆）',
      'staff_restaurant': '工作人员（餐厅）',
      'resident': '住户',
      // 可能的其他角色值
      'manager': '管理员',
      'director': '管理员',
      'section_chief': '管理员'
    };
    
    return roleMap[role] || role || '住户';
  },

  // 获取角色颜色
  getRoleColor(role) {
    const colorMap = {
      'admin': '#ff4d4f',
      'staff': '#1890ff',
      'staff_maintenance': '#52c41a',
      'staff_venue': '#faad14',
      'staff_restaurant': '#722ed1',
      'resident': '#13c2c2',
      // 中文角色值映射
      '管理员': '#ff4d4f',
      '工作人员': '#1890ff',
      '工作人员（维修）': '#52c41a',
      '工作人员（场馆）': '#faad14',
      '工作人员（餐厅）': '#722ed1',
      '住户': '#13c2c2',
      // 简短中文角色值映射
      '维修': '#52c41a',
      '场馆': '#faad14',
      '餐厅': '#722ed1',
      '主任/科长': '#ff4d4f',
      '后台管理员': '#ff4d4f'
    };
    return colorMap[role] || '#999';
  },

  // 获取角色权限说明
  getRoleDesc(role) {
    const descMap = {
      'admin': '拥有系统所有权限',
      'staff': '基础工作人员权限',
      'staff_maintenance': '维修相关权限',
      'staff_venue': '场馆管理权限',
      'staff_restaurant': '餐厅管理权限',
      'resident': '普通用户权限'
    };
    return descMap[role] || '';
  },

  // 加载白名单用户列表
  loadWhitelistUsers(users) {
    permissionApi.getWhitelist()
      .then(res => {
        const whitelistData = res.data || res;
        const whitelistIds = new Set();
        
        if (whitelistData.items) {
          whitelistData.items.forEach(item => {
            if (item.user_id) {
              whitelistIds.add(item.user_id);
            }
          });
        } else if (Array.isArray(whitelistData)) {
          whitelistData.forEach(item => {
            if (item.user_id) {
              whitelistIds.add(item.user_id);
            }
          });
        }
        
        // 更新用户的白名单状态
        const updatedUsers = users.map(user => ({
          ...user,
          isWhitelist: whitelistIds.has(user.id)
        }));
        
        this.setData({
          users: updatedUsers,
          total: users.length,
          totalPages: Math.ceil(users.length / this.data.pageSize),
          loading: false
        });
      })
      .catch(err => {
        console.error('获取白名单失败:', err);
        this.setData({
          users: users,
          total: users.length,
          totalPages: Math.ceil(users.length / this.data.pageSize),
          loading: false
        });
      });
  },
  
  // 添加到白名单
  addToWhitelist(e) {
    const userId = e.currentTarget.dataset.userId;
    const userName = e.currentTarget.dataset.userName;
    
    wx.showModal({
      title: '确认加入白名单',
      content: `确定要将"${userName}"加入白名单吗？`,
      success: (res) => {
        if (res.confirm) {
          permissionApi.addWhitelist({ user_id: userId })
            .then(res => {
              wx.showToast({
                title: '加入成功',
                icon: 'success',
                duration: 2000
              });
              this.loadUsers();
            })
            .catch(err => {
              console.error('加入白名单失败:', err);
              wx.showToast({
                title: err.message || '加入失败',
                icon: 'none',
                duration: 2000
              });
            });
        }
      }
    });
  },
  
  // 从白名单移除
  removeFromWhitelist(e) {
    const userId = e.currentTarget.dataset.userId;
    const userName = e.currentTarget.dataset.userName;
    
    wx.showModal({
      title: '确认移出白名单',
      content: `确定要将"${userName}"移出白名单吗？`,
      success: (res) => {
        if (res.confirm) {
          permissionApi.getWhitelist()
            .then(whitelistRes => {
              const whitelistData = whitelistRes.data || whitelistRes;
              let whitelistId = null;
              
              if (whitelistData.items) {
                const item = whitelistData.items.find(item => item.user_id === userId);
                whitelistId = item?.id;
              } else if (Array.isArray(whitelistData)) {
                const item = whitelistData.find(item => item.user_id === userId);
                whitelistId = item?.id;
              }
              
              if (whitelistId) {
                permissionApi.deleteWhitelist(whitelistId)
                  .then(res => {
                    wx.showToast({
                      title: '移除成功',
                      icon: 'success',
                      duration: 2000
                    });
                    this.loadUsers();
                  })
                  .catch(err => {
                    console.error('移出白名单失败:', err);
                    wx.showToast({
                      title: err.message || '移除失败',
                      icon: 'none',
                      duration: 2000
                    });
                  });
              } else {
                wx.showToast({
                  title: '未找到白名单记录',
                  icon: 'none',
                  duration: 2000
                });
              }
            })
            .catch(err => {
              console.error('获取白名单失败:', err);
              wx.showToast({
                title: '操作失败',
                icon: 'none',
                duration: 2000
              });
            });
        }
      }
    });
  },
  
  // 格式化时间
  formatTime(time) {
    if (!time) return '';
    
    const date = new Date(time);
    const year = date.getFullYear();
    const month = (date.getMonth() + 1).toString().padStart(2, '0');
    const day = date.getDate().toString().padStart(2, '0');
    const hours = date.getHours().toString().padStart(2, '0');
    const minutes = date.getMinutes().toString().padStart(2, '0');
    
    return `${year}-${month}-${day} ${hours}:${minutes}`;
  }
});
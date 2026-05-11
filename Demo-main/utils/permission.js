const { permissionApi } = require('./api');

const rolePageMap = {
  'resident': [
    '/pages/index/index',
    '/pages/service/service',
    '/pages/mine/mine',
    '/pages/report/report',
    '/pages/query/query',
    '/pages/notification/notification'
  ],
  'staff': [
    '/pages/index/index',
    '/pages/service/service',
    '/pages/mine/mine',
    '/pages/report/report',
    '/pages/query/query',
    '/pages/notification/notification',
    '/pages/worker/task/index',
    '/pages/worker/stats/index',
    '/pages/worker/profile/index'
  ],
  'staff_maintenance': [
    '/pages/index/index',
    '/pages/service/service',
    '/pages/mine/mine',
    '/pages/report/report',
    '/pages/query/query',
    '/pages/notification/notification',
    '/pages/worker/task/index',
    '/pages/worker/stats/index',
    '/pages/worker/profile/index'
  ],
  'staff_venue': [
    '/pages/index/index',
    '/pages/service/service',
    '/pages/mine/mine',
    '/pages/report/report',
    '/pages/query/query',
    '/pages/notification/notification',
    '/pages/venue-staff/reservation/index',
    '/pages/venue-staff/venue/index',
    '/pages/venue-staff/profile/index'
  ],
  'staff_restaurant': [
    '/pages/index/index',
    '/pages/service/service',
    '/pages/mine/mine',
    '/pages/report/report',
    '/pages/query/query',
    '/pages/notification/notification',
    '/pages/worker/restaurant/index',
    '/pages/worker/restaurant/dishes/index',
    '/pages/worker/restaurant/orders/index',
    '/pages/worker/restaurant/stats/index',
    '/pages/worker/profile/index'
  ],
  'manager': [
    '/pages/index/index',
    '/pages/service/service',
    '/pages/mine/mine',
    '/pages/report/report',
    '/pages/query/query',
    '/pages/notification/notification',
    '/pages/worker/task/index',
    '/pages/worker/stats/index',
    '/pages/worker/profile/index',
    '/pages/manager/approval/index',
    '/pages/manager/dashboard/index',
    '/pages/manager/manage/index',
    '/pages/manager/admin/admin',
    '/pages/manager/feedback/index',
    '/pages/manager/feedback/detail'
  ],
  'director': [
    '/pages/index/index',
    '/pages/service/service',
    '/pages/mine/mine',
    '/pages/report/report',
    '/pages/query/query',
    '/pages/notification/notification',
    '/pages/worker/task/index',
    '/pages/worker/stats/index',
    '/pages/worker/profile/index',
    '/pages/manager/approval/index',
    '/pages/manager/dashboard/index',
    '/pages/manager/manage/index',
    '/pages/manager/admin/admin',
    '/pages/manager/feedback/index',
    '/pages/manager/feedback/detail'
  ],
  'section_chief': [
    '/pages/index/index',
    '/pages/service/service',
    '/pages/mine/mine',
    '/pages/report/report',
    '/pages/query/query',
    '/pages/notification/notification',
    '/pages/worker/task/index',
    '/pages/worker/stats/index',
    '/pages/worker/profile/index',
    '/pages/manager/approval/index',
    '/pages/manager/dashboard/index',
    '/pages/manager/manage/index',
    '/pages/manager/admin/admin',
    '/pages/manager/feedback/index',
    '/pages/manager/feedback/detail'
  ],
  'admin': [
    '/pages/index/index',
    '/pages/service/service',
    '/pages/mine/mine',
    '/pages/report/report',
    '/pages/query/query',
    '/pages/notification/notification',
    '/pages/worker/task/index',
    '/pages/worker/stats/index',
    '/pages/worker/profile/index',
    '/pages/manager/approval/index',
    '/pages/manager/dashboard/index',
    '/pages/manager/manage/index',
    '/pages/manager/admin/admin',
    '/pages/manager/feedback/index',
    '/pages/manager/feedback/detail'
  ]
};

function checkPermission(pagePath, userRole) {
  const role = userRole || 'resident';
  const allowedPages = rolePageMap[role] || rolePageMap['resident'];
  return allowedPages.includes(pagePath);
}

function validatePermission(pagePath) {
  const isLoggedIn = wx.getStorageSync('isLoggedIn');
  const userInfo = wx.getStorageSync('userInfo') || {};
  let userRole = userInfo.role || 'resident';
  
  if (userRole === 'admin') {
    userRole = 'director';
  }
  
  if (!isLoggedIn) {
    wx.redirectTo({
      url: '/pages/login/login'
    });
    return false;
  }
  
  if (!checkPermission(pagePath, userRole)) {
    wx.showToast({
      title: '您没有权限访问此页面',
      icon: 'none',
      duration: 2000
    });
    
    setTimeout(() => {
      wx.switchTab({
        url: '/pages/index/index'
      });
    }, 2000);
    return false;
  }
  
  return true;
}

function getAvailablePorts(userRole) {
  const role = userRole || 'resident';
  
  const portMap = {
    'resident': [
      { id: 'normal', name: '普通端口', icon: 'home', url: '/pages/index/index' }
    ],
    'staff': [
      { id: 'normal', name: '普通端口', icon: 'home', url: '/pages/index/index' },
      { id: 'staff', name: '工作人员端口', icon: 'work', url: '/pages/worker/task/index' }
    ],
    'staff_maintenance': [
      { id: 'normal', name: '普通端口', icon: 'home', url: '/pages/index/index' },
      { id: 'staff', name: '工作人员端口', icon: 'work', url: '/pages/worker/task/index' }
    ],
    'staff_venue': [
      { id: 'normal', name: '普通端口', icon: 'home', url: '/pages/index/index' },
      { id: 'venue', name: '场馆管理端口', icon: 'location', url: '/pages/venue-staff/reservation/index' }
    ],
    'staff_restaurant': [
      { id: 'normal', name: '普通端口', icon: 'home', url: '/pages/index/index' },
      { id: 'restaurant', name: '餐厅管理端口', icon: 'restaurant', url: '/pages/worker/restaurant/index' }
    ],
    'manager': [
      { id: 'normal', name: '普通端口', icon: 'home', url: '/pages/index/index' },
      { id: 'staff', name: '工作人员端口', icon: 'work', url: '/pages/worker/task/index' },
      { id: 'manager', name: '管理员端口', icon: 'setting', url: '/pages/manager/dashboard/index' }
    ],
    'director': [
      { id: 'normal', name: '普通端口', icon: 'home', url: '/pages/index/index' },
      { id: 'staff', name: '工作人员端口', icon: 'work', url: '/pages/worker/task/index' },
      { id: 'manager', name: '管理员端口', icon: 'setting', url: '/pages/manager/dashboard/index' }
    ],
    'section_chief': [
      { id: 'normal', name: '普通端口', icon: 'home', url: '/pages/index/index' },
      { id: 'staff', name: '工作人员端口', icon: 'work', url: '/pages/worker/task/index' },
      { id: 'manager', name: '管理员端口', icon: 'setting', url: '/pages/manager/dashboard/index' }
    ]
  };
  
  return portMap[role] || portMap['resident'];
}

async function validateLocationPermission(latitude, longitude, checkFunctions = null) {
  try {
    const response = await permissionApi.validatePermission({
      latitude,
      longitude,
      check_functions: checkFunctions
    });
    
    if (response.code === 200) {
      wx.setStorageSync('permission', response.data);
      return response.data;
    } else {
      wx.setStorageSync('permission', {
        is_whitelist: false,
        within_radius: false,
        can_use_app: false,
        functions: {},
        message: '权限验证失败'
      });
      return null;
    }
  } catch (error) {
    console.error('权限验证失败:', error);
    wx.setStorageSync('permission', {
      is_whitelist: false,
      within_radius: false,
      can_use_app: true,
      functions: {
        feedback: true,
        maintenance: false,
        announcement: true
      },
      message: '无法连接服务器，使用默认权限'
    });
    return null;
  }
}

function canUseFunction(functionName) {
  const permission = wx.getStorageSync('permission');
  if (!permission || !permission.functions) {
    if (functionName === 'feedback') {
      return true;
    }
    return false;
  }
  return permission.functions[functionName] !== false;
}

function isWhitelistUser() {
  const permission = wx.getStorageSync('permission');
  return permission?.is_whitelist === true;
}

function isWithinRadius() {
  const permission = wx.getStorageSync('permission');
  return permission?.within_radius === true;
}

function canUseApp() {
  const permission = wx.getStorageSync('permission');
  return permission?.can_use_app !== false;
}

module.exports = {
  checkPermission,
  validatePermission,
  getAvailablePorts,
  validateLocationPermission,
  canUseFunction,
  isWhitelistUser,
  isWithinRadius,
  canUseApp
};
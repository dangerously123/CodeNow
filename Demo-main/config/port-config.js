const PORT_CONFIG = {
  ports: {
    normal: {
      id: 'normal',
      name: '普通端口',
      icon: 'home',
      description: '系统默认的普通用户端口',
      defaultUrl: '/pages/index/index',
      basePath: '/pages/index',
      roles: ['resident', 'staff_maintenance', 'staff_venue', 'staff_restaurant', 'manager', 'admin', 'director']
    },
    manager: {
      id: 'manager',
      name: '管理员端口',
      icon: 'setting',
      description: '管理员专用端口，提供系统管理功能',
      defaultUrl: '/pages/manager/dashboard/index',
      basePath: '/pages/manager',
      roles: ['manager', 'admin', 'director']
    },
    venue: {
      id: 'venue',
      name: '场馆端口',
      icon: 'venue',
      description: '场馆工作人员专用端口',
      defaultUrl: '/pages/venue-staff/reservation/index',
      basePath: '/pages/venue-staff',
      roles: ['staff_venue']
    },
    maintenance: {
      id: 'maintenance',
      name: '维修端口',
      icon: 'wrench',
      description: '维修工作人员专用端口',
      defaultUrl: '/pages/worker/task/index',
      basePath: '/pages/worker',
      roles: ['staff_maintenance']
    },
    restaurant: {
      id: 'restaurant',
      name: '餐厅端口',
      icon: 'utensils',
      description: '餐厅工作人员专用端口',
      defaultUrl: '/pages/worker/restaurant/index',
      basePath: '/pages/worker/restaurant',
      roles: ['staff_restaurant']
    }
  },

  rolePortMapping: {
    resident: ['normal'],
    staff_maintenance: ['normal', 'maintenance'],
    staff_venue: ['normal', 'venue'],
    staff_restaurant: ['normal', 'restaurant'],
    manager: ['normal', 'manager'],
    admin: ['normal', 'manager'],
    director: ['normal', 'manager']
  }
};

const PortConfig = {
  getPortById(portId) {
    return PORT_CONFIG.ports[portId] || null;
  },

  getPortsByRole(role) {
    const portIds = PORT_CONFIG.rolePortMapping[role] || ['normal'];
    return portIds.map(portId => PORT_CONFIG.ports[portId]).filter(Boolean);
  },

  getAllPorts() {
    return Object.values(PORT_CONFIG.ports);
  },

  hasAccess(role, portId) {
    const allowedPorts = PORT_CONFIG.rolePortMapping[role] || [];
    return allowedPorts.includes(portId);
  },

  getDefaultPort(role) {
    const ports = this.getPortsByRole(role);
    if (role === 'resident') {
      return ports.find(p => p.id === 'normal');
    }
    return ports[0];
  },

  isTabBarPage(url) {
    const tabBarUrls = ['/pages/index/index', '/pages/service/service', '/pages/mine/mine'];
    return tabBarUrls.includes(url);
  }
};

module.exports = PortConfig;
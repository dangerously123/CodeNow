const PortConfig = require('../config/port-config');

const PortAuth = {
  getCurrentUserRole() {
    try {
      const userInfo = wx.getStorageSync('userInfo');
      return userInfo.role || 'resident';
    } catch (error) {
      console.error('获取用户角色失败:', error);
      return 'resident';
    }
  },

  getCurrentUserId() {
    try {
      const userInfo = wx.getStorageSync('userInfo');
      return userInfo.id || userInfo.user_id || null;
    } catch (error) {
      console.error('获取用户ID失败:', error);
      return null;
    }
  },

  getCurrentUserName() {
    try {
      const userInfo = wx.getStorageSync('userInfo');
      return userInfo.nickname || userInfo.name || '未知用户';
    } catch (error) {
      console.error('获取用户名失败:', error);
      return '未知用户';
    }
  },

  canAccessPort(role, portId) {
    return PortConfig.hasAccess(role, portId);
  },

  canSwitchPort(portId) {
    const role = this.getCurrentUserRole();
    return this.canAccessPort(role, portId);
  },

  getAccessiblePorts() {
    const role = this.getCurrentUserRole();
    return PortConfig.getPortsByRole(role);
  },

  hasSwitchPermission() {
    const accessiblePorts = this.getAccessiblePorts();
    return accessiblePorts.length > 1;
  },

  validatePortSwitch(portId) {
    const role = this.getCurrentUserRole();
    
    if (!this.canAccessPort(role, portId)) {
      return {
        success: false,
        message: `当前角色(${role})无权访问该端口`,
        code: 'PORT_ACCESS_DENIED'
      };
    }

    const port = PortConfig.getPortById(portId);
    if (!port) {
      return {
        success: false,
        message: '端口不存在',
        code: 'PORT_NOT_FOUND'
      };
    }

    return {
      success: true,
      message: '验证通过',
      code: 'SUCCESS',
      port: port
    };
  },

  getCurrentPort() {
    try {
      const pages = getCurrentPages();
      if (!pages || pages.length === 0) {
        console.warn('当前页面列表为空，使用默认端口');
        return PortConfig.getDefaultPort(this.getCurrentUserRole());
      }
      
      const currentPage = pages[pages.length - 1];
      if (!currentPage || !currentPage.route) {
        console.warn('当前页面信息不可用，使用默认端口');
        return PortConfig.getDefaultPort(this.getCurrentUserRole());
      }
      
      const currentUrl = '/' + currentPage.route;
      
      const role = this.getCurrentUserRole();
      const accessiblePorts = PortConfig.getPortsByRole(role);
      
      for (const port of accessiblePorts) {
        const basePath = port.basePath || port.defaultUrl;
        if (currentUrl.startsWith(basePath)) {
          return port;
        }
      }
      
      return accessiblePorts[0] || PortConfig.getDefaultPort(role);
    } catch (error) {
      console.error('获取当前端口失败:', error);
      return PortConfig.getDefaultPort(this.getCurrentUserRole());
    }
  },
  
  getCurrentPortSafe() {
    try {
      return this.getCurrentPort();
    } catch (error) {
      console.warn('安全获取端口失败，使用默认端口');
      return PortConfig.getDefaultPort(this.getCurrentUserRole());
    }
  },

  redirectToPort(portId) {
    const validation = this.validatePortSwitch(portId);
    
    if (!validation.success) {
      wx.showModal({
        title: '权限不足',
        content: validation.message,
        showCancel: false,
        confirmText: '确定',
        success: () => {
          const defaultPort = PortConfig.getDefaultPort(this.getCurrentUserRole());
          this.navigateToPort(defaultPort);
        }
      });
      return;
    }

    const port = validation.port;
    this.navigateToPort(port);
  },

  navigateToPort(port) {
    const url = port.defaultUrl;
    
    if (PortConfig.isTabBarPage(url)) {
      wx.switchTab({
        url: url,
        success: () => {
          console.log('成功切换到端口:', port.name);
        },
        fail: (err) => {
          console.error('切换端口失败:', err);
          wx.showToast({
            title: '切换失败',
            icon: 'none'
          });
        }
      });
    } else {
      wx.redirectTo({
        url: url,
        success: () => {
          console.log('成功切换到端口:', port.name);
        },
        fail: (err) => {
          console.error('切换端口失败:', err);
          wx.showToast({
            title: '切换失败',
            icon: 'none'
          });
        }
      });
    }
  },

  validatePageAccess(pageUrl) {
    const role = this.getCurrentUserRole();
    const accessiblePorts = PortConfig.getPortsByRole(role);
    
    for (const port of accessiblePorts) {
      if (pageUrl.startsWith(port.defaultUrl)) {
        return { success: true, message: '有权限访问' };
      }
    }
    
    return {
      success: false,
      message: '当前角色无权访问该页面',
      code: 'PAGE_ACCESS_DENIED',
      redirectUrl: PortConfig.getDefaultPort(role).defaultUrl
    };
  }
};

module.exports = PortAuth;
const PortAuth = require('../../utils/port-auth');
const PortLogger = require('../../utils/port-logger');

Component({
  properties: {
    userRole: {
      type: String,
      value: 'resident',
      observer: function(newVal) {
        this.initPorts();
      }
    },
    showLabel: {
      type: Boolean,
      value: true
    },
    compactMode: {
      type: Boolean,
      value: false
    }
  },

  data: {
    availablePorts: [],
    currentPort: null,
    hasPermission: false,
    isLoading: true
  },

  ready() {
    this.initPorts();
  },

  methods: {
    initPorts() {
      this.setData({ isLoading: true });
      
      try {
        const role = this.properties.userRole || PortAuth.getCurrentUserRole();
        const accessiblePorts = PortAuth.getAccessiblePorts();
        const currentPort = PortAuth.getCurrentPort();
        
        this.setData({
          availablePorts: accessiblePorts,
          currentPort: currentPort ? currentPort.id : accessiblePorts[0]?.id,
          hasPermission: accessiblePorts.length > 1,
          isLoading: false
        });
      } catch (error) {
        console.error('初始化端口失败:', error);
        this.setData({ isLoading: false });
      }
    },

    handlePortSwitch(e) {
      const portId = e.currentTarget.dataset.portId;
      if (!portId) return;

      const validation = PortAuth.validatePortSwitch(portId);
      
      if (!validation.success) {
        PortLogger.logAccessDenied(portId);
        
        wx.showModal({
          title: '权限不足',
          content: validation.message,
          showCancel: false,
          confirmText: '确定'
        });
        return;
      }

      const currentPort = PortAuth.getCurrentPort();
      PortLogger.logSwitch(
        currentPort ? currentPort.id : 'unknown',
        portId,
        true,
        null
      );

      PortAuth.redirectToPort(portId);
    },

    getPortIcon(iconType) {
      const iconMap = {
        home: '🏠',
        setting: '⚙️',
        venue: '🏟️',
        wrench: '🔧',
        utensils: '🍴'
      };
      return iconMap[iconType] || '📱';
    }
  }
});
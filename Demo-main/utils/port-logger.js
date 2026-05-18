const PortAuth = require('./port-auth');
const { API_URL } = require('../env.js');

const PortLogger = {
  LOG_STORAGE_KEY: 'port_switch_logs',
  MAX_LOG_ENTRIES: 100,

  createLogEntry(sourcePort, targetPort, success = true, errorMessage = null) {
    const userInfo = wx.getStorageSync('userInfo') || {};
    
    return {
      id: Date.now(),
      user_id: userInfo.id || userInfo.user_id || null,
      user_name: userInfo.nickname || userInfo.name || '未知用户',
      user_role: userInfo.role || 'resident',
      source_port: sourcePort,
      target_port: targetPort,
      success: success,
      error_message: errorMessage,
      timestamp: new Date().toISOString(),
      device_info: this.getDeviceInfo()
    };
  },

  getDeviceInfo() {
    try {
      const systemInfo = wx.getSystemInfoSync();
      return {
        platform: systemInfo.platform,
        system: systemInfo.system,
        version: systemInfo.version,
        model: systemInfo.model
      };
    } catch (error) {
      return {};
    }
  },

  saveLog(logEntry) {
    try {
      const logs = this.getLogs();
      logs.unshift(logEntry);
      
      if (logs.length > this.MAX_LOG_ENTRIES) {
        logs.pop();
      }
      
      wx.setStorageSync(this.LOG_STORAGE_KEY, logs);
      
      this.uploadLog(logEntry);
      
      console.log('端口切换日志已保存:', logEntry);
    } catch (error) {
      console.error('保存端口切换日志失败:', error);
    }
  },

  getLogs() {
    try {
      return wx.getStorageSync(this.LOG_STORAGE_KEY) || [];
    } catch (error) {
      console.error('获取端口切换日志失败:', error);
      return [];
    }
  },

  clearLogs() {
    try {
      wx.removeStorageSync(this.LOG_STORAGE_KEY);
      console.log('端口切换日志已清空');
    } catch (error) {
      console.error('清空端口切换日志失败:', error);
    }
  },

  async uploadLog(logEntry) {
    try {
      const token = wx.getStorageSync('access_token');
      if (!token) {
        console.log('未登录，跳过日志上传');
        return;
      }

      const response = await wx.request({
        url: `${API_URL}/port-switch/log`,
        method: 'POST',
        header: {
          'Content-Type': 'application/json',
          'Authorization': `Bearer ${token}`
        },
        data: logEntry
      });

      if (response.statusCode === 200) {
        console.log('端口切换日志上传成功');
      } else {
        console.warn('端口切换日志上传失败:', response.statusCode);
      }
    } catch (error) {
      console.warn('端口切换日志上传异常:', error);
    }
  },

  logSwitch(sourcePort, targetPort, success = true, errorMessage = null) {
    const logEntry = this.createLogEntry(sourcePort, targetPort, success, errorMessage);
    this.saveLog(logEntry);
    return logEntry;
  },

  logAccessDenied(targetPort) {
    const currentPort = PortAuth.getCurrentPort();
    return this.logSwitch(
      currentPort ? currentPort.id : 'unknown',
      targetPort,
      false,
      '权限不足，无法访问该端口'
    );
  },

  getLogSummary() {
    const logs = this.getLogs();
    const summary = {
      totalSwitches: logs.length,
      successCount: logs.filter(l => l.success).length,
      failCount: logs.filter(l => !l.success).length,
      recentLogs: logs.slice(0, 10)
    };
    return summary;
  }
};

module.exports = PortLogger;
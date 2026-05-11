// utils/socket.js
class WebSocketClient {
  constructor(url) {
    this.url = url;
    this.socket = null;
    this.isConnected = false;
    this.messageQueue = [];
    this.eventListeners = {};
  }

  // 连接WebSocket
  connect() {
    return new Promise((resolve, reject) => {
      // 关闭现有连接
      if (this.socket) {
        this.socket.close();
      }

      // 创建新连接
      this.socket = wx.connectSocket({
        url: this.url,
        header: {
          'Authorization': `Bearer ${wx.getStorageSync('access_token')}`
        },
        success: () => {
          console.log('WebSocket连接成功');
        },
        fail: (error) => {
          console.error('WebSocket连接失败:', error);
          reject(error);
        }
      });

      // 监听连接成功
      this.socket.onOpen(() => {
        console.log('WebSocket连接已打开');
        this.isConnected = true;
        resolve();

        // 发送队列中的消息
        this.sendQueuedMessages();
      });

      // 监听消息
      this.socket.onMessage((res) => {
        try {
          const message = JSON.parse(res.data);
          this.handleMessage(message);
        } catch (error) {
          console.error('WebSocket消息解析失败:', error);
        }
      });

      // 监听连接关闭
      this.socket.onClose(() => {
        console.log('WebSocket连接已关闭');
        this.isConnected = false;
      });

      // 监听错误
      this.socket.onError((error) => {
        console.error('WebSocket错误:', error);
        this.isConnected = false;
        reject(error);
      });
    });
  }

  // 发送消息
  send(event, data) {
    const message = {
      event,
      data,
      timestamp: new Date().toISOString()
    };

    if (this.isConnected) {
      this.socket.send({
        data: JSON.stringify(message)
      });
    } else {
      // 加入消息队列
      this.messageQueue.push(message);
    }
  }

  // 发送队列中的消息
  sendQueuedMessages() {
    while (this.messageQueue.length > 0) {
      const message = this.messageQueue.shift();
      this.socket.send({
        data: JSON.stringify(message)
      });
    }
  }

  // 处理接收到的消息
  handleMessage(message) {
    const { event, data } = message;
    
    // 触发对应事件的监听器
    if (this.eventListeners[event]) {
      this.eventListeners[event].forEach(callback => {
        callback(data);
      });
    }
  }

  // 监听事件
  on(event, callback) {
    if (!this.eventListeners[event]) {
      this.eventListeners[event] = [];
    }
    this.eventListeners[event].push(callback);
  }

  // 移除事件监听器
  off(event, callback) {
    if (this.eventListeners[event]) {
      this.eventListeners[event] = this.eventListeners[event].filter(cb => cb !== callback);
    }
  }

  // 关闭连接
  close() {
    if (this.socket) {
      this.socket.close();
      this.socket = null;
      this.isConnected = false;
    }
  }
}

// 导出单例
let socketInstance = null;
let announcementSocketInstance = null;

function getSocketInstance() {
  if (!socketInstance) {
    const wsUrl = 'ws://localhost:8000/ws';
    socketInstance = new WebSocketClient(wsUrl);
  }
  return socketInstance;
}

function getAnnouncementSocketInstance() {
  if (!announcementSocketInstance) {
    const userId = wx.getStorageSync('user_id') || 0;
    const wsUrl = `ws://localhost:8000/api/v1/announcements/ws?user_id=${userId}`;
    announcementSocketInstance = new WebSocketClient(wsUrl);
  }
  return announcementSocketInstance;
}

module.exports = {
  WebSocketClient,
  getSocketInstance,
  getAnnouncementSocketInstance
};
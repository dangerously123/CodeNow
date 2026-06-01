// utils/socket.js
class WebSocketClient {
  constructor(url) {
    this.url = url;
    this.socket = null;
    this.isConnected = false;
    this.messageQueue = [];
    this.eventListeners = {};
  }

  connect() {
    return new Promise((resolve, reject) => {
      if (this.socket) {
        this.socket.close();
      }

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

      this.socket.onOpen(() => {
        console.log('WebSocket连接已打开');
        this.isConnected = true;
        resolve();
        this.sendQueuedMessages();
      });

      this.socket.onMessage((res) => {
        try {
          const message = JSON.parse(res.data);
          this.handleMessage(message);
        } catch (error) {
          console.error('WebSocket消息解析失败:', error);
        }
      });

      this.socket.onClose(() => {
        console.log('WebSocket连接已关闭');
        this.isConnected = false;
      });

      this.socket.onError((error) => {
        console.error('WebSocket错误:', error);
        this.isConnected = false;
        reject(error);
      });
    });
  }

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
      this.messageQueue.push(message);
    }
  }

  sendQueuedMessages() {
    while (this.messageQueue.length > 0) {
      const message = this.messageQueue.shift();
      this.socket.send({
        data: JSON.stringify(message)
      });
    }
  }

  handleMessage(message) {
    const { event, data } = message;
    
    if (this.eventListeners[event]) {
      this.eventListeners[event].forEach(callback => {
        callback(data);
      });
    }
  }

  on(event, callback) {
    if (!this.eventListeners[event]) {
      this.eventListeners[event] = [];
    }
    this.eventListeners[event].push(callback);
  }

  off(event, callback) {
    if (this.eventListeners[event]) {
      this.eventListeners[event] = this.eventListeners[event].filter(cb => cb !== callback);
    }
  }

  close() {
    if (this.socket) {
      this.socket.close();
      this.socket = null;
      this.isConnected = false;
    }
  }
}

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

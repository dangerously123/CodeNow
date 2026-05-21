// 引入 API
const { feedbackApi } = require('../../utils/api');

// 事件分类映射（英文 -> 中文）
const categoryMap = {
  'repair': '水电维修',
  'sanitation': '公共卫生',
  'safety': '安全隐患',
  'road_safety': '道路安全',
  'greening': '绿化养护',
  'equipment': '设备故障',
  'noise': '噪音扰民',
  'other': '其他',
  'suggestion': '建议反馈',
  'electric': '电路维修',
  'water': '水管维修',
  'appliance': '家电维修',
  'comprehensive': '综合维修'
};

// 状态映射（英文 -> 中文）
const statusMap = {
  'submitted': { text: '已提交', color: '#007aff' },
  'pending': { text: '待派单', color: '#999' },
  'dispatched': { text: '已派单', color: '#007aff' },
  'processing': { text: '维修中', color: '#ff9500' },
  'awaiting_review': { text: '待验收', color: '#5856d6' },
  'completed': { text: '已完成', color: '#52c41a' },
  'rejected': { text: '已驳回', color: '#ff4d4f' },
  'rework': { text: '重新返修', color: '#fa8c16' }
};

// 获取中文分类名称
function getCategoryName(type) {
  return categoryMap[type] || type || '未分类';
}

// 分类图标映射
const categoryIconMap = {
  'repair': '🔧',
  'sanitation': '🧹',
  'safety': '⚠️',
  'road_safety': '🛣️',
  'greening': '🌿',
  'equipment': '🔨',
  'noise': '🔊',
  'other': '📋',
  'suggestion': '📝',
  'electric': '⚡',
  'water': '💧',
  'appliance': '📺',
  'comprehensive': '🔧'
};

// 获取分类图标
function getCategoryIcon(type) {
  return categoryIconMap[type] || '📋';
}

// 获取状态信息
function getStatusInfo(status) {
  return statusMap[status] || { text: status || '未知', color: '#999' };
}

// 格式化时间（转换为北京时间）
function formatTime(timestamp) {
  if (!timestamp) return 'null';
  
  try {
    let date = new Date(timestamp);
    if (isNaN(date.getTime())) {
      if (typeof timestamp === 'string') {
        return timestamp.replace('T', ' ').replace(/\.\d+Z?$/, '');
      }
      return timestamp;
    }
    
    // 如果时间字符串不带时区标记（没有Z或+08:00等），假设是UTC时间
    // 手动添加8小时转换为北京时间
    let hours = date.getUTCHours() + 8;
    let day = date.getUTCDate();
    let month = date.getUTCMonth() + 1;
    let year = date.getUTCFullYear();
    
    // 处理跨天情况
    if (hours >= 24) {
      hours -= 24;
      day += 1;
      // 处理跨月情况（简化处理）
      const daysInMonth = [31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31];
      if (day > daysInMonth[month - 1]) {
        day = 1;
        month += 1;
        if (month > 12) {
          month = 1;
          year += 1;
        }
      }
    }
    
    const minutes = date.getUTCMinutes();
    const seconds = date.getUTCSeconds();
    
    return `${year}-${String(month).padStart(2, '0')}-${String(day).padStart(2, '0')} ${String(hours).padStart(2, '0')}:${String(minutes).padStart(2, '0')}:${String(seconds).padStart(2, '0')}`;
  } catch {
    if (typeof timestamp === 'string') {
      return timestamp.replace('T', ' ').replace(/\.\d+Z?$/, '');
    }
    return timestamp;
  }
}

Page({
  data: {
    ticketId: null,
    ticketDetail: null,
    timeline: [],
    loading: true,
    replyContent: '',
    comments: []
  },

  async onLoad(options) {
    console.log('工单详情页面加载:', options);
    const ticketId = options.id;
    if (!ticketId) {
      wx.showToast({ title: '工单ID不存在', icon: 'none' });
      setTimeout(() => {
        wx.navigateBack();
      }, 1500);
      return;
    }
    
    this.setData({ ticketId });
    await this.loadTicketDetail(ticketId);
  },

  // 加载工单详情
  async loadTicketDetail(ticketId) {
    this.setData({ loading: true });
    
    try {
      const [detail, timeline, comments] = await Promise.all([
        feedbackApi.getFeedbackDetail(ticketId),
        feedbackApi.getFeedbackTimeline(ticketId),
        feedbackApi.getFeedbackComments(ticketId)
      ]);
      
      console.log('工单详情:', detail);
      console.log('时间轴:', timeline);
      console.log('评论:', comments);
      
      // 转换媒体文件URL为完整URL
      const { BASE_URL } = require('../../env.js');
      const normalizeMediaUrl = (url) => {
        if (!url) return url;
        if (url.startsWith('/')) return BASE_URL + url;
        if (BASE_URL.startsWith('https://') && url.startsWith('http://')) {
          return url.replace(/^http:\/\//, 'https://');
        }
        return url;
      };
      
      // 处理用户上传的媒体文件，统一duration字段
      const media_files = detail.media_files?.map(file => ({
        ...file,
        file_url: normalizeMediaUrl(file.file_url),
        thumbnail_url: normalizeMediaUrl(file.thumbnail_url),
        // 统一duration字段，支持多种后端返回格式
        duration: file.duration || file.length || file.audio_duration || 0
      })) || [];
      
      // 处理维修人员上传的媒体文件
      const repair_media_files = detail.repair_media_files?.map(file => ({
        ...file,
        file_url: normalizeMediaUrl(file.file_url),
        thumbnail_url: normalizeMediaUrl(file.thumbnail_url),
        // 统一duration字段，支持多种后端返回格式
        duration: file.duration || file.length || file.audio_duration || 0
      })) || [];
      
      // 转换语音文件URL为完整URL，统一duration字段
      const voiceFiles = detail.voiceFiles?.map(voice => ({
        ...voice,
        url: normalizeMediaUrl(voice.url),
        // 统一duration字段
        duration: voice.duration || voice.length || voice.audio_duration || 0
      })) || [];
      
      // 格式化时间轴数据
      const formattedTimeline = (timeline.timeline || []).map(item => ({
        ...item,
        timestamp: formatTime(item.timestamp)
      }));
      
      // 格式化工单数据
      const formattedDetail = {
        ...detail,
        media_files: media_files,
        repair_media_files: repair_media_files,
        voiceFiles: voiceFiles,
        category: getCategoryName(detail.type),
        categoryIcon: getCategoryIcon(detail.type),
        statusInfo: getStatusInfo(detail.status),
        timeDisplay: formatTime(detail.created_at_display || detail.created_at),
        locationDisplay: detail.location_display || (detail.location?.address || detail.address || '未指定位置'),
        householdNumber: detail.location?.room || detail.room,
        phone: detail.contact?.contact_phone || detail.contact_phone
      };
      
      // 格式化评论时间
      const formattedComments = (comments || []).map(comment => ({
        ...comment,
        created_at: formatTime(comment.created_at)
      }));
      
      this.setData({
        ticketDetail: formattedDetail,
        timeline: formattedTimeline,
        comments: formattedComments,
        loading: false
      });
    } catch (error) {
      console.error('加载工单详情失败:', error);
      this.setData({ loading: false });
      wx.showToast({ title: '加载失败，请重试', icon: 'none' });
    }
  },

  // 处理回复输入
  bindReplyInput(e) {
    this.setData({ replyContent: e.detail.value });
  },

  // 发送回复
  async sendReply() {
    const { ticketId, replyContent } = this.data;
    
    if (!replyContent || !replyContent.trim()) {
      wx.showToast({ title: '请输入回复内容', icon: 'none' });
      return;
    }
    
    wx.showLoading({ title: '发送中...' });
    
    try {
      // 调用后端添加评论接口
      await feedbackApi.addComment(ticketId, replyContent);
      
      wx.hideLoading();
      wx.showToast({ title: '回复成功', icon: 'success' });
      
      // 清空回复输入
      this.setData({ replyContent: '' });
      
      // 重新加载评论
      await this.loadTicketDetail(ticketId);
    } catch (error) {
      wx.hideLoading();
      console.error('回复失败:', error);
      wx.showToast({ title: error.message || '回复失败，请重试', icon: 'none' });
    }
  },

  // 视频播放错误处理
  onVideoError(e) {
    const index = e.currentTarget.dataset.index;
    console.error('视频播放失败:', e.detail);
    
    wx.showModal({
      title: '视频播放失败',
      content: '该视频无法播放，请尝试重新加载或检查网络',
      showCancel: false
    });
  },

  // 预览图片
  previewImage(e) {
    const url = e.currentTarget.dataset.url;
    const media_files = this.data.ticketDetail?.media_files || [];
    const imageUrls = media_files
      .filter(item => item.media_type === 'image' || !item.media_type)
      .map(item => item.file_url);
    
    wx.previewImage({
      current: url,
      urls: imageUrls
    });
  },

  // 播放语音
  playVoice(e) {
    const url = e.currentTarget.dataset.url;
    const innerAudioContext = wx.createInnerAudioContext();
    innerAudioContext.src = url;
    innerAudioContext.play();
    
    innerAudioContext.onEnded(() => {
      innerAudioContext.destroy();
    });
    
    innerAudioContext.onError((res) => {
      console.log('播放失败', res);
      wx.showToast({
        title: '播放失败，请重试',
        icon: 'none'
      });
      innerAudioContext.destroy();
    });
  },

  // 保存语音
  saveVoice(e) {
    const url = e.currentTarget.dataset.url;
    wx.showLoading({ title: '保存中...' });
    
    wx.downloadFile({
      url: url,
      success: (res) => {
        if (res.statusCode === 200) {
          wx.saveFile({
            tempFilePath: res.tempFilePath,
            success: (res) => {
              wx.hideLoading();
              wx.showToast({
                title: '保存成功',
                icon: 'success'
              });
            },
            fail: () => {
              wx.hideLoading();
              wx.showToast({
                title: '保存失败，请重试',
                icon: 'none'
              });
            }
          });
        } else {
          wx.hideLoading();
          wx.showToast({
            title: '下载失败，请重试',
            icon: 'none'
          });
        }
      },
      fail: () => {
        wx.hideLoading();
        wx.showToast({
          title: '下载失败，请重试',
          icon: 'none'
        });
      }
    });
  },

  // 返回上一页
  goBack() {
    wx.navigateBack();
  },

  // 返回首页
  goHome() {
    wx.switchTab({ url: '/pages/index/index' });
  }
});

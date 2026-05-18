// 引入 API
const { feedbackApi, staffApi, managerApi } = require('../../utils/api');
const { post } = require('../../utils/request');

// 反馈类型映射
const typeMap = {
  'feature': { text: '功能建议', icon: '💡' },
  'content': { text: '内容错误', icon: '📝' },
  'experience': { text: '使用体验', icon: '😊' },
  'water': { text: '水管维修', icon: '💧' },
  'electricity': { text: '电路维修', icon: '⚡' },
  'internet': { text: '网络维修', icon: '📶' },
  'gas': { text: '燃气维修', icon: '🔥' },
  'appliance': { text: '家电维修', icon: '🔧' },
  'repair': { text: '综合维修', icon: '🛠️' },
  'other': { text: '其他问题', icon: '📋' }
};

// 状态映射
const statusMap = {
  'pending': { text: '待处理', color: '#999' },
  'submitted': { text: '待派单', color: '#999' },
  'processing': { text: '处理中', color: '#ff9500' },
  'resolved': { text: '已解决', color: '#52c41a' },
  'closed': { text: '已关闭', color: '#007aff' },
  'completed': { text: '已完成', color: '#52c41a' },
  'assigned': { text: '已派单', color: '#52c41a' },
  'waiting': { text: '待接单', color: '#ff9500' },
  'reviewing': { text: '待验收', color: '#007aff' }
};

// 格式化时间函数（转换为北京时间）
function formatTime(timeString) {
  if (!timeString) return '';
  
  try {
    let date = new Date(timeString);
    if (isNaN(date.getTime())) {
      return timeString.replace('T', ' ').replace(/\.\d+Z?$/, '');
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
    return timeString.replace('T', ' ').replace(/\.\d+Z?$/, '');
  }
}

// 优先级映射
const priorityMap = {
  'low': { text: '低', color: '#52c41a' },
  'medium': { text: '中', color: '#ff9500' },
  'high': { text: '高', color: '#ff4d4f' }
};

Page({
  data: {
    feedback: null,
    loading: true,
    comments: [],
    showCommentInput: false,
    commentContent: '',
    currentUser: {}
  },

  async onLoad(options) {
    console.log('反馈详情页面加载', options);
    // 获取当前用户信息
    this.loadCurrentUser();
    const feedbackId = options.id;
    if (feedbackId) {
      await this.loadFeedbackDetail(feedbackId);
      await this.loadComments(feedbackId);
    }
  },

  // 加载当前用户信息
  loadCurrentUser() {
    try {
      const userInfo = wx.getStorageSync('userInfo') || {};
      this.setData({
        currentUser: {
          nickname: userInfo.nickname || userInfo.name || '用户'
        }
      });
    } catch (error) {
      console.error('加载用户信息失败:', error);
    }
  },

  // 加载反馈详情
  async loadFeedbackDetail(feedbackId) {
    this.setData({ loading: true });
    
    try {
      let response;
      // 尝试使用管理员接口加载（不需要认证）
      try {
        response = await managerApi.getApprovalDetail(feedbackId);
        console.log('使用管理员接口获取反馈详情:', response);
      } catch (error) {
        console.warn('管理员接口失败，尝试用户接口:', error);
        response = await feedbackApi.getProblemFeedbackDetail(feedbackId);
        console.log('使用用户接口获取反馈详情:', response);
      }
      
      const feedback = response;
      const typeInfo = typeMap[feedback.type] || { text: feedback.type, icon: '📋' };
      const statusInfo = statusMap[feedback.status] || { text: feedback.status, color: '#999' };
      const priorityInfo = priorityMap[feedback.priority] || { text: feedback.priority, color: '#999' };
      
      // 转换媒体文件URL为完整URL
      const { BASE_URL } = require('../../env.js');
      const mediaFiles = feedback.media_files?.map(file => {
        const duration = file.duration;
        let durationStr = '';
        if (duration) {
          if (file.media_type === 'voice') {
            durationStr = (duration / 1000).toFixed(1);
          } else {
            durationStr = String(duration);
          }
        }
        return {
          ...file,
          file_url: file.file_url.startsWith('/') ? BASE_URL + file.file_url : file.file_url,
          thumbnail_url: file.thumbnail_url?.startsWith('/') ? BASE_URL + file.thumbnail_url : file.thumbnail_url,
          durationStr: durationStr
        };
      }) || [];
      
      const formattedFeedback = {
        id: feedback.id,
        feedbackNo: feedback.feedback_no,
        type: feedback.type,
        typeText: typeInfo.text,
        typeIcon: typeInfo.icon,
        title: feedback.title,
        description: feedback.description,
        contactInfo: feedback.contact_phone,
        status: feedback.status,
        statusText: statusInfo.text,
        statusColor: statusInfo.color,
        priority: feedback.priority,
        priorityText: priorityInfo.text,
        priorityColor: priorityInfo.color,
        createdAt: formatTime(feedback.created_at),
        updatedAt: formatTime(feedback.updated_at),
        repairTime: formatTime(feedback.repair_time),
        building: feedback.building,
        unit: feedback.unit,
        room: feedback.room,
        floor: feedback.floor,
        householdNumber: feedback.household_number,
        roomNumber: feedback.room_number,
        entranceInfo: feedback.entrance_info,
        entranceText: feedback.entrance_name || feedback.entrance_info || '',
        assigneeId: feedback.assignee_id,
        assignedAt: formatTime(feedback.assigned_at),
        solution: feedback.solution,
        completedAt: formatTime(feedback.completed_at),
        mediaFiles: mediaFiles,
        comments: feedback.comments || []
      };
      
      this.setData({
        feedback: formattedFeedback,
        loading: false
      });
    } catch (error) {
      console.error('加载反馈详情失败:', error);
      this.setData({ loading: false });
      wx.showToast({ title: '加载失败，请重试', icon: 'none' });
    }
  },

  // 加载评论
  async loadComments(feedbackId) {
    try {
      const comments = await feedbackApi.getFeedbackComments(feedbackId);
      // 格式化评论时间
      const formattedComments = comments.map(comment => ({
        ...comment,
        created_at: formatTime(comment.created_at)
      }));
      this.setData({ comments: formattedComments });
    } catch (error) {
      console.error('加载评论失败:', error);
    }
  },

  // 预览图片
  previewImage(e) {
    const current = e.currentTarget.dataset.url;
    const imageUrls = this.data.feedback.mediaFiles
      .filter(item => item.media_type === 'image' || !item.media_type)
      .map(item => item.file_url);
    
    wx.previewImage({
      current: current,
      urls: imageUrls
    });
  },

  // 预览视频
  previewVideo(e) {
    const videoUrl = e.currentTarget.dataset.url;
    wx.playVideo({
      src: videoUrl,
      showCenterPlayBtn: true,
      controls: true
    });
  },

  // 播放语音
  playVoice(e) {
    const voiceUrl = e.currentTarget.dataset.url;
    wx.showToast({ title: '播放中...', icon: 'none', duration: 2000 });
    
    // 创建音频播放器
    const audio = wx.createInnerAudioContext();
    audio.src = voiceUrl;
    audio.autoplay = true;
    
    audio.onEnded(() => {
      audio.destroy();
      wx.showToast({ title: '播放完成', icon: 'success' });
    });
    
    audio.onError((err) => {
      console.error('播放失败:', err);
      audio.destroy();
      wx.showToast({ title: '播放失败', icon: 'none' });
    });
  },

  // 完成处理
  async completeProcessing() {
    const feedbackId = this.data.feedback.id;
    
    wx.showModal({
      title: '确认完成处理',
      content: '请输入解决方案',
      editable: true,
      placeholderText: '请描述问题的解决方案',
      success: async (res) => {
        if (res.confirm && res.content) {
          try {
            wx.showLoading({ title: '处理中...' });
            await feedbackApi.updateProblemFeedbackStatus(feedbackId, 'resolved', res.content);
            wx.hideLoading();
            wx.showToast({ title: '处理完成', icon: 'success' });
            // 重新加载详情
            await this.loadFeedbackDetail(feedbackId);
          } catch (error) {
            wx.hideLoading();
            wx.showToast({ title: '操作失败', icon: 'none' });
          }
        }
      }
    });
  },

  // 关闭反馈
  async closeFeedback() {
    const feedbackId = this.data.feedback.id;
    
    wx.showModal({
      title: '确认关闭',
      content: '是否确认关闭此问题反馈？',
      success: async (res) => {
        if (res.confirm) {
          try {
            wx.showLoading({ title: '处理中...' });
            await feedbackApi.updateProblemFeedbackStatus(feedbackId, 'closed');
            wx.hideLoading();
            wx.showToast({ title: '已关闭', icon: 'success' });
            // 重新加载详情
            await this.loadFeedbackDetail(feedbackId);
          } catch (error) {
            wx.hideLoading();
            wx.showToast({ title: '操作失败', icon: 'none' });
          }
        }
      }
    });
  },

  // 显示评论输入框
  showCommentInput() {
    this.setData({ showCommentInput: true });
  },

  // 隐藏评论输入框
  hideCommentInput() {
    this.setData({ showCommentInput: false, commentContent: '' });
  },

  // 输入评论内容
  inputComment(e) {
    this.setData({ commentContent: e.detail.value });
  },

  // 提交评论
  async submitComment() {
    const feedbackId = this.data.feedback.id;
    const content = this.data.commentContent.trim();
    
    if (!content) {
      wx.showToast({ title: '请输入评论内容', icon: 'none' });
      return;
    }
    
    try {
      wx.showLoading({ title: '提交中...' });
      // 使用不需要认证的方式调用接口
      await feedbackApi.addComment(feedbackId, content);
      wx.hideLoading();
      wx.showToast({ title: '评论成功', icon: 'success' });
      // 重新加载详情和评论列表
      await this.loadFeedbackDetail(feedbackId);
      await this.loadComments(feedbackId);
      // 隐藏输入框
      this.hideCommentInput();
    } catch (error) {
      wx.hideLoading();
      wx.showToast({ title: '评论失败', icon: 'none' });
    }
  },

  // 拨打电话
  makeCall() {
    const contactInfo = this.data.feedback.contactInfo;
    if (contactInfo) {
      wx.makePhoneCall({ phoneNumber: contactInfo });
    }
  },

  // 返回上一页
  goBack() {
    wx.navigateBack();
  }
});
Page({
  data: {
    videoUrl: '',
    videoLoaded: false,
    videoError: false,
    errorMessage: '',
    isPlaying: false,
    loading: true
  },

  onLoad(options) {
    console.log('=== 视频播放页面加载 ===');
    console.log('传入参数:', options);
    let videoUrl = options.url;
    
    if (!videoUrl || videoUrl === 'undefined' || videoUrl === 'null') {
      videoUrl = wx.getStorageSync('videoUrl') || '';
    }
    
    // 解码URL编码
    if (videoUrl) {
      try {
        videoUrl = decodeURIComponent(videoUrl);
        console.log('URL解码成功:', videoUrl);
      } catch (e) {
        console.log('URL解码失败，使用原始URL:', videoUrl);
      }
    }
    
    console.log('最终视频URL:', videoUrl);
    console.log('URL类型:', typeof videoUrl);
    console.log('URL是否为空:', !videoUrl);
    console.log('URL是否以http开头:', videoUrl && videoUrl.startsWith('http'));
    
    if (!videoUrl) {
      this.setData({ 
        videoError: true, 
        errorMessage: '视频URL为空',
        loading: false
      });
      wx.showToast({ title: '视频URL为空', icon: 'none' });
      return;
    }
    
    // 验证URL格式
    if (!videoUrl.startsWith('http')) {
      this.setData({ 
        videoError: true, 
        errorMessage: '视频URL格式不正确',
        loading: false
      });
      wx.showToast({ title: '视频URL格式不正确', icon: 'none' });
      return;
    }
    
    // 保存到本地缓存作为备用
    wx.setStorageSync('videoUrl', videoUrl);
    
    this.setData({ videoUrl, loading: false });
    
    // 延迟播放，确保DOM渲染完成
    setTimeout(() => {
      this.playVideo();
    }, 800);
  },

  playVideo() {
    console.log('=== 尝试播放视频 ===');
    const videoContext = wx.createVideoContext('videoPlayer');
    if (videoContext) {
      console.log('视频上下文创建成功，尝试播放');
      videoContext.play();
      console.log('play() 已调用');
    } else {
      console.log('视频上下文创建失败');
      wx.showToast({ title: '视频初始化失败', icon: 'none' });
    }
  },

  onVideoLoaded() {
    console.log('视频加载成功');
    this.setData({ videoLoaded: true, videoError: false });
  },

  onVideoPlay() {
    console.log('视频开始播放');
    this.setData({ isPlaying: true });
  },

  onVideoPause() {
    console.log('视频暂停');
    this.setData({ isPlaying: false });
  },

  onVideoError(e) {
    console.error('=== 视频加载失败 ===');
    console.error('错误详情:', e.detail);
    console.error('错误码:', e.detail.errCode);
    console.error('错误信息:', e.detail.errMsg);
    
    let errorMsg = '视频加载失败';
    if (e.detail.errCode) {
      switch(e.detail.errCode) {
        case 4:
          errorMsg = '网络错误，无法加载视频';
          break;
        case 1:
          errorMsg = '视频格式不支持';
          break;
        case 2:
          errorMsg = '视频文件损坏';
          break;
        case 3:
          errorMsg = '视频解密失败';
          break;
        default:
          errorMsg = '视频加载失败: ' + e.detail.errCode;
      }
    }
    
    this.setData({ 
      videoError: true, 
      videoLoaded: false,
      isPlaying: false,
      errorMessage: errorMsg
    });
    
    wx.showToast({
      title: errorMsg,
      icon: 'none',
      duration: 3000
    });
  },

  retryLoad() {
    console.log('重新加载视频');
    this.setData({ videoError: false, videoLoaded: false, errorMessage: '', isPlaying: false });
    
    // 重新播放
    setTimeout(() => {
      this.playVideo();
    }, 500);
  },

  goBack() {
    wx.navigateBack();
  },

  onUnload() {
    const videoContext = wx.createVideoContext('videoPlayer');
    if (videoContext) {
      videoContext.stop();
    }
  }
});
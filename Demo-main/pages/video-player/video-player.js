Page({
  data: {
    videoUrl: '',
    posterUrl: '',
    videoLoaded: false,
    videoError: false,
    errorMessage: '',
    loading: true
  },

  onLoad(options) {
    console.log('=== 视频播放页面加载 ===');
    console.log('传入参数:', options);
    
    let videoUrl = options.url;
    let thumbnailUrl = options.thumbnail || '';
    
    if (!videoUrl || videoUrl === 'undefined' || videoUrl === 'null') {
      videoUrl = wx.getStorageSync('videoUrl') || '';
      thumbnailUrl = wx.getStorageSync('thumbnailUrl') || '';
    }
    
    if (videoUrl) {
      try {
        videoUrl = decodeURIComponent(videoUrl);
        console.log('URL解码成功:', videoUrl);
      } catch (e) {
        console.log('URL解码失败，使用原始URL:', videoUrl);
      }
    }
    
    if (thumbnailUrl) {
      try {
        thumbnailUrl = decodeURIComponent(thumbnailUrl);
        console.log('缩略图URL解码成功:', thumbnailUrl);
      } catch (e) {
        console.log('缩略图URL解码失败，使用原始URL:', thumbnailUrl);
      }
    }
    
    console.log('最终视频URL:', videoUrl);
    console.log('缩略图URL:', thumbnailUrl);
    
    if (!videoUrl) {
      this.setData({ 
        videoError: true, 
        errorMessage: '视频URL为空',
        loading: false
      });
      wx.showToast({ title: '视频URL为空', icon: 'none' });
      return;
    }
    
    if (!videoUrl.startsWith('http')) {
      this.setData({ 
        videoError: true, 
        errorMessage: '视频URL格式不正确',
        loading: false
      });
      wx.showToast({ title: '视频URL格式不正确', icon: 'none' });
      return;
    }
    
    wx.setStorageSync('videoUrl', videoUrl);
    wx.setStorageSync('thumbnailUrl', thumbnailUrl);
    
    this.setData({ 
      videoUrl: videoUrl, 
      posterUrl: thumbnailUrl || '',
      loading: false 
    });
  },

  onVideoLoaded() {
    console.log('视频加载成功');
    this.setData({ videoLoaded: true, videoError: false });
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
    this.setData({ 
      videoError: false, 
      videoLoaded: false, 
      errorMessage: '',
      loading: true 
    });
  },

  goBack() {
    wx.navigateBack();
  },

  onUnload() {
    const videoContext = wx.createVideoContext('videoPlayer');
    if (videoContext) {
      videoContext.stop();
      videoContext.destroy();
    }
  }
});
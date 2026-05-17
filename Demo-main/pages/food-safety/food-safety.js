const { foodSafetyApi } = require('../../utils/api');

Page({
  data: {
    activeTab: 'detection',
    tabs: [
      { id: 'detection', name: '检测报告' },
      { id: '留样', name: '留样记录' },
      { id: 'trace', name: '食材溯源' }
    ],
    detectionReports: [],
    sampleRecords: [],
    traceRecords: []
  },

  async onLoad() {
    console.log('放心食安页面加载');
    await this.loadAllData();
  },

  async loadAllData() {
    wx.showLoading({ title: '加载中...' });
    try {
      const [reports, samples, traces] = await Promise.all([
        foodSafetyApi.getReports(),
        foodSafetyApi.getSamples(),
        foodSafetyApi.getTraces()
      ]);
      
      const formattedReports = reports.map(item => ({
        id: item.id,
        operator: item.operator || '',
        operationTime: this.formatDateTime(item.operation_time),
        image: item.image || ''
      }));
      
      const formattedSamples = samples.map(item => ({
        id: item.id,
        operator: item.operator || '',
        operationTime: this.formatDateTime(item.operation_time),
        image: item.image || ''
      }));
      
      const formattedTraces = traces.map(item => ({
        id: item.id,
        operator: item.operator || '',
        operationTime: this.formatDateTime(item.operation_time),
        image: item.image || ''
      }));
      
      this.setData({
        detectionReports: formattedReports.length > 0 ? formattedReports : this.getDefaultReports(),
        sampleRecords: formattedSamples.length > 0 ? formattedSamples : this.getDefaultSamples(),
        traceRecords: formattedTraces.length > 0 ? formattedTraces : this.getDefaultTraces()
      });
    } catch (error) {
      console.error('加载数据失败:', error);
      this.setData({
        detectionReports: this.getDefaultReports(),
        sampleRecords: this.getDefaultSamples(),
        traceRecords: this.getDefaultTraces()
      });
    } finally {
      wx.hideLoading();
    }
  },

  getDefaultReports() {
    return [
      {
        id: 1,
        operator: '李管理员',
        operationTime: '2026-04-15 14:07',
        image: ''
      },
      {
        id: 2,
        operator: '王管理员',
        operationTime: '2026-03-18 10:30',
        image: ''
      }
    ];
  },

  getDefaultSamples() {
    return [
      {
        id: 1,
        operator: '张厨师',
        operationTime: '2026-04-16 12:00',
        image: ''
      },
      {
        id: 2,
        operator: '李厨师',
        operationTime: '2026-04-16 12:00',
        image: ''
      },
      {
        id: 3,
        operator: '王厨师',
        operationTime: '2026-04-16 12:00',
        image: ''
      }
    ];
  },

  getDefaultTraces() {
    return [
      {
        id: 1,
        operator: '采购员小王',
        operationTime: '2026-04-15 09:00',
        image: ''
      },
      {
        id: 2,
        operator: '采购员小李',
        operationTime: '2026-04-16 10:30',
        image: ''
      },
      {
        id: 3,
        operator: '采购员小张',
        operationTime: '2026-04-16 11:00',
        image: ''
      }
    ];
  },

  formatDate(dateStr) {
    if (!dateStr) return '';
    try {
      const date = new Date(dateStr.replace('T', ' '));
      return `${date.getFullYear()}-${String(date.getMonth() + 1).padStart(2, '0')}-${String(date.getDate()).padStart(2, '0')}`;
    } catch {
      return dateStr;
    }
  },

  formatDateTime(dateStr) {
    if (!dateStr) return '';
    try {
      const date = new Date(dateStr.replace('T', ' '));
      return `${date.getFullYear()}-${String(date.getMonth() + 1).padStart(2, '0')}-${String(date.getDate()).padStart(2, '0')} ${String(date.getHours()).padStart(2, '0')}:${String(date.getMinutes()).padStart(2, '0')}`;
    } catch {
      return dateStr;
    }
  },

  switchTab(e) {
    const tabId = e.currentTarget.dataset.id;
    this.setData({ activeTab: tabId });
  },

  viewDetail(e) {
    const id = e.currentTarget.dataset.id;
    wx.showToast({ title: `查看详情: ${id}`, icon: 'none' });
  },

  goBack() {
    wx.navigateBack();
  }
});
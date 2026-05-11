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
        title: item.title,
        date: this.formatDate(item.report_date),
        status: item.status,
        items: item.items || []
      }));
      
      const formattedSamples = samples.map(item => ({
        id: item.id,
        foodName: item.food_name,
        sampleTime: this.formatDateTime(item.sample_time),
        storageLocation: item.storage_location,
        expiryTime: this.formatDateTime(item.expiry_time),
        operator: item.operator
      }));
      
      const formattedTraces = traces.map(item => ({
        id: item.id,
        foodName: item.food_name,
        origin: item.origin,
        supplier: item.supplier,
        batch: item.batch,
        arrivalDate: this.formatDate(item.arrival_date),
        certificate: item.certificate || '未上传'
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
        title: '2026年4月食品安全检测报告',
        date: '2026-04-15',
        status: '合格',
        items: [
          { name: '蔬菜农残检测', result: '合格' },
          { name: '肉类检疫', result: '合格' },
          { name: '食用油检测', result: '合格' },
          { name: '餐具卫生', result: '合格' }
        ]
      },
      {
        id: 2,
        title: '2026年3月食品安全检测报告',
        date: '2026-03-18',
        status: '合格',
        items: [
          { name: '蔬菜农残检测', result: '合格' },
          { name: '肉类检疫', result: '合格' },
          { name: '食用油检测', result: '合格' },
          { name: '餐具卫生', result: '合格' }
        ]
      }
    ];
  },

  getDefaultSamples() {
    return [
      {
        id: 1,
        foodName: '红烧肉',
        sampleTime: '2026-04-16 12:00',
        storageLocation: '留样柜A-01',
        expiryTime: '2026-04-18 12:00',
        operator: '张厨师'
      },
      {
        id: 2,
        foodName: '清蒸鱼',
        sampleTime: '2026-04-16 12:00',
        storageLocation: '留样柜A-02',
        expiryTime: '2026-04-18 12:00',
        operator: '李厨师'
      },
      {
        id: 3,
        foodName: '清炒时蔬',
        sampleTime: '2026-04-16 12:00',
        storageLocation: '留样柜A-03',
        expiryTime: '2026-04-18 12:00',
        operator: '王厨师'
      }
    ];
  },

  getDefaultTraces() {
    return [
      {
        id: 1,
        foodName: '五花肉',
        origin: '山东寿光',
        supplier: '鑫农源食品有限公司',
        batch: '20260415001',
        arrivalDate: '2026-04-15',
        certificate: '已上传'
      },
      {
        id: 2,
        foodName: '西兰花',
        origin: '云南昆明',
        supplier: '绿源蔬菜基地',
        batch: '20260416002',
        arrivalDate: '2026-04-16',
        certificate: '已上传'
      },
      {
        id: 3,
        foodName: '草鱼',
        origin: '湖北洪湖',
        supplier: '洪湖水产养殖基地',
        batch: '20260416003',
        arrivalDate: '2026-04-16',
        certificate: '已上传'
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
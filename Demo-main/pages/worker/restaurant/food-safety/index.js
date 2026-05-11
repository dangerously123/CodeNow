const { foodSafetyApi } = require('../../../../utils/api');

Page({
  data: {
    activeTab: 'reports',
    tabs: [
      { id: 'reports', name: '检测报告' },
      { id: 'samples', name: '留样记录' },
      { id: 'traces', name: '食材溯源' }
    ],
    reports: [],
    samples: [],
    traces: [],
    loading: false,
    showModal: false,
    isEdit: false,
    modalType: '',
    editId: null,
    formData: {
      report: {
        title: '',
        report_date: '',
        status: '合格',
        items: []
      },
      sample: {
        food_name: '',
        sample_time: '',
        storage_location: '',
        expiry_time: '',
        operator: ''
      },
      trace: {
        food_name: '',
        origin: '',
        supplier: '',
        batch: '',
        arrival_date: '',
        certificate: '已上传',
        certificate_url: ''
      }
    }
  },

  onLoad() {
    console.log('食品安全管理页面加载');
    this.loadAllData();
  },

  async loadAllData() {
    this.setData({ loading: true });
    try {
      const [reports, samples, traces] = await Promise.all([
        foodSafetyApi.getReports(),
        foodSafetyApi.getSamples(),
        foodSafetyApi.getTraces()
      ]);
      
      this.setData({
        reports: reports.map(r => ({
          ...r,
          report_date: this.formatDate(r.report_date)
        })),
        samples: samples.map(s => ({
          ...s,
          sample_time: this.formatDateTime(s.sample_time),
          expiry_time: this.formatDateTime(s.expiry_time)
        })),
        traces: traces.map(t => ({
          ...t,
          arrival_date: this.formatDate(t.arrival_date)
        }))
      });
    } catch (error) {
      console.error('加载数据失败:', error);
      wx.showToast({ title: '加载失败', icon: 'none' });
    } finally {
      this.setData({ loading: false });
    }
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

  openAddModal(e) {
    const type = e.currentTarget.dataset.type;
    this.setData({
      showModal: true,
      isEdit: false,
      modalType: type,
      editId: null
    });
    this.resetFormData();
  },

  openEditModal(e) {
    const { type, id } = e.currentTarget.dataset;
    this.setData({
      showModal: true,
      isEdit: true,
      modalType: type,
      editId: id
    });
    this.loadEditData(type, id);
  },

  closeModal() {
    this.setData({
      showModal: false,
      isEdit: false,
      modalType: '',
      editId: null
    });
    this.resetFormData();
  },

  resetFormData() {
    this.setData({
      formData: {
        report: {
          title: '',
          report_date: '',
          status: '合格',
          items: []
        },
        sample: {
          food_name: '',
          sample_time: '',
          storage_location: '',
          expiry_time: '',
          operator: ''
        },
        trace: {
          food_name: '',
          origin: '',
          supplier: '',
          batch: '',
          arrival_date: '',
          certificate: '已上传',
          certificate_url: ''
        }
      }
    });
  },

  loadEditData(type, id) {
    let data = null;
    if (type === 'report') {
      data = this.data.reports.find(r => r.id === id);
    } else if (type === 'sample') {
      data = this.data.samples.find(s => s.id === id);
    } else if (type === 'trace') {
      data = this.data.traces.find(t => t.id === id);
    }
    
    if (data) {
      if (type === 'report') {
        this.setData({
          'formData.report.title': data.title || '',
          'formData.report.report_date': data.report_date || '',
          'formData.report.status': data.status || '合格',
          'formData.report.items': data.items ? [...data.items] : []
        });
      } else if (type === 'sample') {
        this.setData({
          'formData.sample.food_name': data.food_name || '',
          'formData.sample.sample_time': data.sample_time || '',
          'formData.sample.storage_location': data.storage_location || '',
          'formData.sample.expiry_time': data.expiry_time || '',
          'formData.sample.operator': data.operator || ''
        });
      } else if (type === 'trace') {
        this.setData({
          'formData.trace.food_name': data.food_name || '',
          'formData.trace.origin': data.origin || '',
          'formData.trace.supplier': data.supplier || '',
          'formData.trace.batch': data.batch || '',
          'formData.trace.arrival_date': data.arrival_date || '',
          'formData.trace.certificate': data.certificate || '已上传',
          'formData.trace.certificate_url': data.certificate_url || ''
        });
      }
    }
  },

  handleInput(e) {
    const { field, type } = e.currentTarget.dataset;
    const value = e.detail.value;
    
    if (type === 'report') {
      this.setData({
        [`formData.report.${field}`]: value
      });
    } else if (type === 'sample') {
      this.setData({
        [`formData.sample.${field}`]: value
      });
    } else if (type === 'trace') {
      this.setData({
        [`formData.trace.${field}`]: value
      });
    }
  },

  handleStatusChange(e) {
    const { type } = e.currentTarget.dataset;
    const value = e.detail.value;
    
    if (type === 'report') {
      this.setData({
        'formData.report.status': value
      });
    }
  },

  addReportItem() {
    const items = [...this.data.formData.report.items];
    items.push({ name: '', result: '' });
    this.setData({
      'formData.report.items': items
    });
  },

  removeReportItem(e) {
    const index = e.currentTarget.dataset.index;
    const items = this.data.formData.report.items.filter((_, i) => i !== index);
    this.setData({
      'formData.report.items': items
    });
  },

  updateReportItem(e) {
    const { index, field } = e.currentTarget.dataset;
    const value = e.detail.value;
    const items = [...this.data.formData.report.items];
    items[index][field] = value;
    this.setData({
      'formData.report.items': items
    });
  },

  async submitForm() {
    const { isEdit, modalType, editId, formData } = this.data;
    
    try {
      wx.showLoading({ title: '提交中...' });
      
      if (isEdit) {
        if (modalType === 'report') {
          await foodSafetyApi.updateReport(editId, formData.report);
        } else if (modalType === 'sample') {
          await foodSafetyApi.updateSample(editId, formData.sample);
        } else if (modalType === 'trace') {
          await foodSafetyApi.updateTrace(editId, formData.trace);
        }
        wx.hideLoading();
        wx.showToast({ title: '更新成功', icon: 'success' });
      } else {
        if (modalType === 'report') {
          await foodSafetyApi.createReport(formData.report);
        } else if (modalType === 'sample') {
          await foodSafetyApi.createSample(formData.sample);
        } else if (modalType === 'trace') {
          await foodSafetyApi.createTrace(formData.trace);
        }
        wx.hideLoading();
        wx.showToast({ title: '添加成功', icon: 'success' });
      }
      
      this.closeModal();
      this.loadAllData();
    } catch (error) {
      wx.hideLoading();
      console.error('提交失败:', error);
      wx.showToast({ title: '提交失败', icon: 'none' });
    }
  },

  async deleteItem(e) {
    const { type, id } = e.currentTarget.dataset;
    
    wx.showModal({
      title: '确认删除',
      content: '确定要删除这条记录吗？',
      success: async (res) => {
        if (res.confirm) {
          try {
            wx.showLoading({ title: '删除中...' });
            
            if (type === 'report') {
              await foodSafetyApi.deleteReport(id);
            } else if (type === 'sample') {
              await foodSafetyApi.deleteSample(id);
            } else if (type === 'trace') {
              await foodSafetyApi.deleteTrace(id);
            }
            
            wx.hideLoading();
            wx.showToast({ title: '删除成功', icon: 'success' });
            this.loadAllData();
          } catch (error) {
            wx.hideLoading();
            console.error('删除失败:', error);
            wx.showToast({ title: '删除失败', icon: 'none' });
          }
        }
      }
    });
  },

  goBack() {
    wx.navigateBack();
  }
});
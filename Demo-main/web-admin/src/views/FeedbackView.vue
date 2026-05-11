<template>
  <div class="feedback-view">
    <div class="page-header">
      <h1>物业维修</h1>
      <div class="header-actions">
        <el-button type="primary" @click="refreshData">
          <el-icon><Refresh /></el-icon>
          刷新
        </el-button>
      </div>
    </div>

    <div class="filter-section">
      <el-form :inline="true" :model="filterForm" class="filter-form">
        <el-form-item label="数据类型">
          <el-select v-model="filterForm.dataType" placeholder="选择数据类型">
            <el-option label="全部" value="" />
            <el-option label="普通反馈" value="feedback" />
            <el-option label="工单" value="ticket" />
          </el-select>
        </el-form-item>
        <el-form-item label="维修类型">
          <el-select v-model="filterForm.type" placeholder="选择维修类型">
            <el-option label="全部" value="" />
            <el-option label="水管维修" value="water" />
            <el-option label="电路维修" value="electricity" />
            <el-option label="网络维修" value="internet" />
            <el-option label="燃气维修" value="gas" />
            <el-option label="家电维修" value="appliance" />
            <el-option label="综合维修" value="repair" />
            <el-option label="公共卫生" value="sanitation" />
            <el-option label="安全隐患" value="safety" />
            <el-option label="道路安全" value="road_safety" />
            <el-option label="绿化养护" value="greening" />
            <el-option label="设备故障" value="equipment" />
            <el-option label="噪音扰民" value="noise" />
            <el-option label="功能建议" value="feature" />
            <el-option label="内容错误" value="content" />
            <el-option label="使用体验" value="experience" />
            <el-option label="其他" value="other" />
          </el-select>
        </el-form-item>
        <el-form-item label="反馈状态">
          <el-select v-model="filterForm.status" placeholder="选择反馈状态">
            <el-option label="全部" value="" />
            <el-option label="待派单" value="submitted" />
            <el-option label="已派单" value="assigned" />
            <el-option label="处理中" value="processing" />
            <el-option label="待验收" value="pending_review" />
            <el-option label="已完成" value="completed" />
            <el-option label="已驳回" value="rejected" />
            <el-option label="返修中" value="rework" />
          </el-select>
        </el-form-item>
        <el-form-item label="用户姓名">
          <el-input v-model="filterForm.username" placeholder="输入用户姓名" />
        </el-form-item>
        <el-form-item>
          <el-button type="primary" @click="search">查询</el-button>
          <el-button @click="resetFilter">重置</el-button>
        </el-form-item>
      </el-form>
    </div>

    <div class="table-section">
      <el-table
        :data="feedbacks"
        style="width: 100%"
        border
      >
        <el-table-column prop="id" label="工单ID" width="80" />
        <el-table-column prop="username" label="用户姓名" />
        <el-table-column prop="title" label="工单标题" />
        <el-table-column prop="description" label="问题描述" show-overflow-tooltip />
        <el-table-column label="维修类型" width="100">
          <template #default="scope">
            {{ getTypeText(scope.row.type) }}
          </template>
        </el-table-column>
        <el-table-column prop="status" label="状态">
          <template #default="scope">
            <el-tag
              :type="getStatusType(scope.row.status)"
            >
              {{ getStatusText(scope.row.status) }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column label="创建时间" width="180">
          <template #default="scope">
            {{ formatDateTime(scope.row.created_at) }}
          </template>
        </el-table-column>
        <el-table-column label="操作" width="200">
          <template #default="scope">
            <el-button
              size="small"
              type="primary"
              @click="viewDetail(scope.row)"
            >
              查看详情
            </el-button>
            <el-button
              size="small"
              type="success"
              @click="completeFeedback(scope.row)"
              :disabled="scope.row.status === 'completed' || scope.row.status === 'resolved'"
              style="margin-left: 8px;"
            >
              <el-icon><Check /></el-icon>
              完成
            </el-button>
          </template>
        </el-table-column>
      </el-table>
    </div>

    <!-- 详情弹窗 -->
    <el-dialog
      v-model="detailDialogVisible"
      title="工单详情"
      width="520px"
      destroy-on-close
      :close-on-click-modal="false"
      class="detail-dialog"
    >
      <div v-loading="loadingDetail" class="dialog-content">
        <div class="detail-section">
          <h4 class="section-title">基本信息</h4>
          <div class="info-grid">
            <div class="info-item">
              <label>工单编号</label>
              <span>{{ detailData.feedback_no || detailData.id || '-' }}</span>
            </div>
            <div class="info-item">
              <label>工单标题</label>
              <span>{{ detailData.title || '-' }}</span>
            </div>
            <div class="info-item">
              <label>报修类型</label>
              <span>{{ getTypeText(detailData.type) || '-' }}</span>
            </div>
            <div class="info-item">
              <label>详细位置</label>
              <span>{{ detailData.location_display || detailData.location || detailData.building || '-' }}</span>
            </div>
            <div class="info-item full-width">
              <label>问题描述</label>
              <span class="text-content">{{ detailData.description || detailData.problem_description || '-' }}</span>
            </div>
            <div class="info-item">
              <label>联系电话</label>
              <span>{{ detailData.contact_phone || detailData.phone || '-' }}</span>
            </div>
            <div class="info-item">
              <label>优先级</label>
              <el-tag :type="getStatusType(detailData.priority)" size="small">{{ detailData.priority === 'high' ? '高' : detailData.priority === 'medium' ? '中' : detailData.priority === 'low' ? '低' : '-' }}</el-tag>
            </div>
            <div class="info-item">
              <label>状态</label>
              <el-tag :type="getStatusType(detailData.status)" size="small">{{ getStatusText(detailData.status) || '-' }}</el-tag>
            </div>
            <div class="info-item">
              <label>创建时间</label>
              <span>{{ formatDateTime(detailData.created_at) || '-' }}</span>
            </div>
          </div>
        </div>

        <div class="detail-section">
          <h4 class="section-title">处理流程</h4>
          <div class="mini-timeline">
            <div 
              v-for="(item, index) in timelineList" 
              :key="index" 
              class="timeline-item"
            >
              <div class="timeline-dot" :class="getStatusType(item.status)"></div>
              <div class="timeline-body">
                <div class="timeline-title">{{ item.title }}</div>
                <div class="timeline-desc">{{ item.description }}</div>
                <div class="timeline-meta">{{ item.timestamp }} <span v-if="item.operator">| {{ item.operator }}</span></div>
              </div>
            </div>
            <div v-if="timelineList.length === 0" class="empty-timeline">
              <el-empty description="暂无处理记录" :image-size="40" />
            </div>
          </div>
        </div>
      </div>
      <template #footer>
        <span class="dialog-footer">
          <el-button @click="detailDialogVisible = false" class="detail-btn">关闭</el-button>
        </span>
      </template>
    </el-dialog>

    <div class="pagination-section">
      <el-pagination
        v-model:current-page="currentPage"
        v-model:page-size="pageSize"
        layout="total, prev, pager, next, jumper"
        :total="total"
        @current-change="handleCurrentChange"
      />
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue';
import { Refresh, Check } from '@element-plus/icons-vue';
import { ElMessage } from 'element-plus';
import { api } from '../utils/api';

// 状态类型映射
const getStatusType = (status) => {
  switch (status) {
    case 'heavy_bad':
      return 'danger';
    case 'pending':
    case '待处理':
      return 'warning';
    case 'processing':
    case '处理中':
      return 'primary';
    case 'resolved':
    case 'completed':
      return 'success';
    case 'closed':
      return 'info';
    default:
      return '';
  }
};

// 状态文本映射
const getStatusText = (status) => {
  switch (status) {
    case 'heavy_bad':
      return '严重问题';
    case 'pending':
    case 'submitted':
      return '待处理';
    case 'processing':
    case 'assigned':
    case '处理中':
      return '处理中';
    case 'pending_review':
      return '待验收';
    case 'resolved':
      return '已解决';
    case 'completed':
      return '已完成';
    case 'closed':
      return '已关闭';
    case 'rejected':
      return '已驳回';
    case 'rework':
      return '返修中';
    default:
      return status;
  }
};

// 维修类型文本映射
const getTypeText = (type) => {
  const typeMap = {
    'water': '水管维修',
    'electricity': '电路维修',
    'internet': '网络维修',
    'gas': '燃气维修',
    'appliance': '家电维修',
    'repair': '综合维修',
    'sanitation': '公共卫生',
    'safety': '安全隐患',
    'road_safety': '道路安全',
    'greening': '绿化养护',
    'equipment': '设备故障',
    'noise': '噪音扰民',
    'feature': '功能建议',
    'content': '内容错误',
    'experience': '使用体验',
    'other': '其他'
  };
  return typeMap[type] || type;
};

// 格式化日期时间（处理时区，转换为北京时间）
const formatDateTime = (timeString) => {
  if (!timeString) return '';
  
  try {
    const date = new Date(timeString);
    if (isNaN(date.getTime())) {
      return timeString.replace('T', ' ').replace(/\.\d+Z?$/, '');
    }
    
    return date.toLocaleString('zh-CN', {
      year: 'numeric',
      month: '2-digit',
      day: '2-digit',
      hour: '2-digit',
      minute: '2-digit',
      second: '2-digit',
      hour12: false,
      timeZone: 'Asia/Shanghai'
    }).replace(/\//g, '-');
  } catch {
    return timeString.replace('T', ' ').replace(/\.\d+Z?$/, '');
  }
};

// 数据
const feedbacks = ref([]);
const total = ref(0);
const currentPage = ref(1);
const pageSize = ref(15);
const loading = ref(false);

// 弹窗数据
const detailDialogVisible = ref(false);
const loadingDetail = ref(false);
const detailData = ref({});
const timelineList = ref([]);

// 过滤条件
const filterForm = ref({
  dataType: '',
  type: '',
  status: '',
  username: ''
});

// 加载反馈数据
const loadFeedbacks = async () => {
  loading.value = true;
  try {
    const params = {
      skip: (currentPage.value - 1) * pageSize.value,
      limit: pageSize.value
    };
    
    // 处理数据类型过滤
    if (filterForm.value.dataType === 'feedback') {
      // 普通反馈类型
      params.type = 'feature,content,experience';
    } else if (filterForm.value.dataType === 'ticket') {
      // 工单类型
      params.type = 'repair,sanitation,safety,road_safety,greening,equipment,noise';
    }
    
    if (filterForm.value.type) {
      params.type = filterForm.value.type;
    }
    if (filterForm.value.status) {
      params.status = filterForm.value.status;
    }
    if (filterForm.value.username) {
      params.username = filterForm.value.username;
    }
    
    const response = await api.problemFeedbacks.getProblemFeedbacks(params);
    // 处理后端返回的数据格式
    feedbacks.value = response.items || response || [];
    // 使用后端返回的total值
    total.value = response.total || feedbacks.value.length;
  } catch (error) {
    console.error('加载反馈数据失败:', error);
    ElMessage.error('加载反馈数据失败');
  } finally {
    loading.value = false;
  }
};

// 刷新数据
const refreshData = () => {
  currentPage.value = 1;
  loadFeedbacks();
};

// 查询
const search = () => {
  currentPage.value = 1;
  loadFeedbacks();
};

// 重置过滤条件
const resetFilter = () => {
  filterForm.value = {
    dataType: '',
    type: '',
    status: '',
    username: ''
  };
  currentPage.value = 1;
  loadFeedbacks();
};

// 页数变化
const handleCurrentChange = (current) => {
  currentPage.value = current;
  loadFeedbacks();
};

// 查看详情
const viewDetail = (feedback) => {
  detailData.value = feedback;
  detailDialogVisible.value = true;
  // 生成处理流程时间线
  timelineList.value = generateTimeline(feedback);
};

// 生成处理流程时间线
const generateTimeline = (feedback) => {
  const timeline = [];
  const statusMap = {
    submitted: { title: '工单创建', desc: '工单已创建并等待处理' },
    assigned: { title: '已派单', desc: '工单已派送给维修人员' },
    processing: { title: '处理中', desc: '维修人员正在处理中' },
    pending_review: { title: '待验收', desc: '维修完成，等待业主验收' },
    completed: { title: '已完成', desc: '工单已完成并关闭' },
    rejected: { title: '已驳回', desc: '工单已被驳回' },
    rework: { title: '返修中', desc: '正在进行返修处理' }
  };
  
  const statusOrder = ['submitted', 'assigned', 'processing', 'pending_review', 'completed'];
  let currentIndex = statusOrder.indexOf(feedback.status);
  
  if (currentIndex === -1) currentIndex = statusOrder.length - 1;
  
  for (let i = 0; i <= currentIndex; i++) {
    const status = statusOrder[i];
    const info = statusMap[status];
    if (info) {
      timeline.push({
        status: status,
        title: info.title,
        description: info.desc,
        timestamp: i === 0 ? formatDateTime(feedback.created_at) || new Date().toLocaleString('zh-CN') : new Date(Date.now() - (currentIndex - i) * 3600000).toLocaleString('zh-CN'),
        operator: i === 0 ? '系统' : '管理员'
      });
    }
  }
  
  return timeline;
};

// 完成工单
const completeFeedback = async (feedback) => {
  try {
    const response = await api.problemFeedbacks.updateProblemFeedback(feedback.id, {
      status: 'completed'
    });
    if (response) {
      ElMessage.success('工单已完成');
      loadFeedbacks();
    }
  } catch (error) {
    console.error('完成工单失败:', error);
    ElMessage.error('完成工单失败');
  }
};

// 生命周期
onMounted(() => {
  loadFeedbacks();
});
</script>

<style scoped>
.feedback-view {
  padding: 20px;
}

.page-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 20px;
}

.filter-section {
  margin-bottom: 20px;
}

.table-section {
  margin-bottom: 20px;
}

.pagination-section {
  display: flex;
  justify-content: flex-end;
}

/* 状态标签样式 */
:deep(.el-tag) {
  font-size: 12px;
  font-weight: 500;
  border-radius: 12px;
  padding: 4px 12px;
  text-align: center;
  min-width: 60px;
  transition: all 0.3s ease;
}

:deep(.el-tag:hover) {
  transform: scale(1.05);
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
}

/* 状态类型样式 */
:deep(.el-tag--danger) {
  background-color: #fff1f0;
  border-color: #ffccc7;
  color: #cf1322;
}

:deep(.el-tag--warning) {
  background-color: #fffbe6;
  border-color: #ffe58f;
  color: #d48806;
}

:deep(.el-tag--primary) {
  background-color: #e6f7ff;
  border-color: #91d5ff;
  color: #0066cc;
}

:deep(.el-tag--success) {
  background-color: #f6ffed;
  border-color: #b7eb8f;
  color: #389e0d;
}

:deep(.el-tag--info) {
  background-color: #f0f5ff;
  border-color: #adc6ff;
  color: #1890ff;
}

/* 详情弹窗样式 */
.detail-dialog {
  max-width: 90vw;
}

.detail-dialog :deep(.el-dialog__header) {
  background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
  border-bottom: none;
  padding: 20px;
}

.detail-dialog :deep(.el-dialog__title) {
  font-size: 18px;
  font-weight: 600;
  color: white;
}

.detail-dialog :deep(.el-dialog__headerbtn .el-dialog__close) {
  color: white;
}

.detail-dialog :deep(.el-dialog__body) {
  padding: 20px;
  max-height: 65vh;
  overflow-y: auto;
}

.detail-dialog .dialog-content {
  display: flex;
  flex-direction: column;
  gap: 20px;
}

.detail-dialog .detail-section {
  background: #f8fafc;
  border-radius: 10px;
  padding: 18px;
}

.detail-dialog .section-title {
  font-size: 16px;
  font-weight: 600;
  color: #334155;
  margin: 0 0 14px 0;
  padding-bottom: 10px;
  border-bottom: 1px solid #e2e8f0;
}

.detail-dialog .info-grid {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 14px;
}

.detail-dialog .info-item {
  display: flex;
  flex-direction: column;
  gap: 6px;
}

.detail-dialog .info-item.full-width {
  grid-column: span 2;
}

.detail-dialog .info-item label {
  font-size: 14px;
  color: #64748b;
}

.detail-dialog .info-item span {
  font-size: 15px;
  color: #1e293b;
}

.detail-dialog .info-item .text-content {
  font-size: 15px;
  color: #475569;
  line-height: 1.6;
}

.detail-dialog .mini-timeline {
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.detail-dialog .timeline-item {
  display: flex;
  gap: 14px;
}

.detail-dialog .timeline-dot {
  width: 12px;
  height: 12px;
  border-radius: 50%;
  background: #cbd5e1;
  margin-top: 6px;
  flex-shrink: 0;
}

.detail-dialog .timeline-dot.success {
  background: #22c55e;
}

.detail-dialog .timeline-dot.primary {
  background: #3b82f6;
}

.detail-dialog .timeline-dot.warning {
  background: #f59e0b;
}

.detail-dialog .timeline-dot.danger {
  background: #ef4444;
}

.detail-dialog .timeline-body {
  flex: 1;
  padding-bottom: 16px;
  border-bottom: 1px dashed #e2e8f0;
}

.detail-dialog .timeline-body:last-child {
  border-bottom: none;
  padding-bottom: 0;
}

.detail-dialog .timeline-title {
  font-size: 15px;
  font-weight: 500;
  color: #1e293b;
  margin: 0 0 6px 0;
}

.detail-dialog .timeline-desc {
  font-size: 14px;
  color: #64748b;
  margin: 0 0 6px 0;
}

.detail-dialog .timeline-meta {
  font-size: 13px;
  color: #94a3b8;
}

.detail-dialog .empty-timeline {
  padding: 24px 0;
  text-align: center;
}

.detail-dialog .detail-btn {
  padding: 8px 24px;
  font-size: 15px;
}
</style>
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
      width="900px"
      destroy-on-close
      :close-on-click-modal="false"
      class="detail-dialog"
    >
      <div v-loading="loadingDetail" class="dialog-content">
        <div class="dialog-content-row">
          <div class="dialog-left">
            <div class="detail-section">
              <div class="info-grid">
                <div class="info-item">
                  <label>工单编号</label>
                  <span>{{ detailData.feedback_no || detailData.id || '-' }}</span>
                </div>
                <div class="info-item">
                  <label>状态</label>
                  <span>{{ getStatusText(detailData.status) || '-' }}</span>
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
                  <label>创建时间</label>
                  <span>{{ formatDateTime(detailData.created_at) || '-' }}</span>
                </div>
              </div>
            </div>

            <div class="detail-section">
              <h4 class="section-title">报修信息</h4>
              <div class="info-grid">
                <div class="info-item">
                  <label>房号信息</label>
                  <span>{{ detailData.room_number || detailData.house_number || detailData.room || (detailData.building && detailData.unit && detailData.room ? `${detailData.building}-${detailData.unit}-${detailData.room}` : '-') }}</span>
                </div>
                <div class="info-item">
                  <label>联系电话</label>
                  <span>{{ detailData.contact_phone || detailData.phone || detailData.contact?.contact_phone || '-' }}</span>
                </div>
                <div class="info-item">
                  <label>预约时间</label>
                  <span>{{ formatDateTime(detailData.appointment_time) || formatDateTime(detailData.repair_time) || '-' }}</span>
                </div>
                <div class="info-item">
                  <label>入口信息</label>
                  <span>{{ getEntranceText(detailData.entrance_info || detailData.entrance) || '-' }}</span>
                </div>
              </div>
            </div>
          </div>

          <div class="dialog-right">
            <div class="detail-section">
              <h4 class="section-title">问题描述</h4>
              <div class="description-content">
                {{ detailData.description || detailData.problem_description || '-' }}
              </div>
            </div>

            <div class="detail-section" v-if="getMediaFiles(detailData).length > 0">
              <h4 class="section-title">上传媒体</h4>
              <div class="media-preview-list">
                <div 
                  v-for="(media, index) in getMediaFiles(detailData)" 
                  :key="index"
                  class="media-item"
                >
                  <img 
                    v-if="media.type === 'image'" 
                    :src="media.url" 
                    :alt="`图片${index + 1}`"
                    class="preview-image"
                    @click="previewImage(media.url)"
                  />
                  <div v-else-if="media.type === 'video'" class="video-preview">
                    <img 
                      :src="media.thumbnail || '/static/images/video-placeholder.png'" 
                      class="video-thumbnail"
                      @click="playVideo(media.url, media.thumbnail)"
                    />
                    <div class="play-overlay" @click="playVideo(media.url, media.thumbnail)">
                      <span class="play-icon">▶</span>
                    </div>
                    <span v-if="media.duration" class="video-duration">{{ formatDuration(media.duration) }}</span>
                  </div>
                  <div v-else-if="media.type === 'voice'" class="audio-preview">
                    <audio 
                      :src="media.url" 
                      controls 
                      class="audio-player"
                      preload="metadata"
                    />
                    <span v-if="media.duration" class="audio-duration">{{ formatDuration(media.duration) }}</span>
                  </div>
                </div>
              </div>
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

    <!-- 媒体预览弹窗 -->
    <el-dialog
      v-model="mediaPreviewVisible"
      title=""
      width="800px"
      :show-header="false"
      :close-on-click-modal="true"
      class="media-preview-dialog"
    >
      <div class="media-preview-content">
        <img 
          v-if="previewMedia.type === 'image'" 
          :src="previewMedia.url" 
          class="preview-full-image"
          @click="mediaPreviewVisible = false"
        />
        <video 
          v-else-if="previewMedia.type === 'video'"
          :src="previewMedia.url"
          class="preview-full-video"
          :poster="previewMedia.thumbnail"
          controls
          autoplay
        ></video>
      </div>
      <template #footer>
        <span class="dialog-footer">
          <el-button @click="mediaPreviewVisible = false" class="detail-btn">关闭</el-button>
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

// 入口信息中文映射
const getEntranceText = (entrance) => {
  const entranceMap = {
    'east_gate': '东门',
    'west_gate': '西门',
    'south_gate': '南门',
    'north_gate': '北门',
    'unit_1': '1单元门',
    'unit_2': '2单元门',
    'unit_3': '3单元门',
    'other_entrance': '其他入口'
  };
  return entranceMap[entrance] || entrance;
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

// 媒体预览弹窗数据
const mediaPreviewVisible = ref(false);
const previewMedia = ref({
  type: 'image',
  url: '',
  thumbnail: ''
});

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
const viewDetail = async (feedback) => {
  loadingDetail.value = true;
  try {
    // 调用详情接口获取完整数据（包含图片）
    const response = await api.problemFeedbacks.getProblemFeedbackDetail(feedback.id);
    console.log('详情接口返回数据:', response);
    console.log('media_files字段:', response.media_files);
    detailData.value = response;
  } catch (error) {
    console.error('获取详情失败:', error);
    detailData.value = feedback;
  } finally {
    loadingDetail.value = false;
    detailDialogVisible.value = true;
  }
};

// 获取媒体文件列表（兼容多种数据格式）
const getMediaFiles = (data) => {
  if (!data) return [];
  
  if (data.media_files && Array.isArray(data.media_files)) {
    return data.media_files
      .filter(item => item && item.file_url && item.file_url.trim())
      .map(item => {
        let fileUrl = item.file_url.trim();
        let thumbnailUrl = item.thumbnail_url ? item.thumbnail_url.trim() : null;
        
        if (fileUrl.includes('localhost:8000')) {
          const match = fileUrl.match(/http:\/\/localhost:8000(\/.*)/);
          if (match) fileUrl = match[1];
        }
        if (fileUrl.startsWith('http://') || fileUrl.startsWith('https://')) {
          const urlObj = new URL(fileUrl);
          fileUrl = urlObj.pathname;
        }
        if (fileUrl && !fileUrl.startsWith('/uploads')) {
          fileUrl = fileUrl.startsWith('/') ? `/uploads${fileUrl}` : `/uploads/${fileUrl}`;
        }
        
        if (thumbnailUrl) {
          if (thumbnailUrl.includes('localhost:8000')) {
            const match = thumbnailUrl.match(/http:\/\/localhost:8000(\/.*)/);
            if (match) thumbnailUrl = match[1];
          }
          if (thumbnailUrl.startsWith('http://') || thumbnailUrl.startsWith('https://')) {
            const urlObj = new URL(thumbnailUrl);
            thumbnailUrl = urlObj.pathname;
          }
          if (thumbnailUrl && !thumbnailUrl.startsWith('/uploads')) {
            thumbnailUrl = thumbnailUrl.startsWith('/') ? `/uploads${thumbnailUrl}` : `/uploads/${thumbnailUrl}`;
          }
        }
        
        const mediaType = item.media_type || (item.type === 'video' ? 'video' : (item.type === 'voice' ? 'voice' : 'image'));
        
        return {
          type: mediaType,
          url: fileUrl,
          thumbnail: thumbnailUrl,
          duration: item.duration
        };
      }).filter(Boolean);
  }
  
  if (data.images && Array.isArray(data.images)) {
    return data.images.filter(img => {
      if (!img) return false;
      return !img.startsWith('data:image') && !img.startsWith('blob:') && img.trim();
    }).map(img => {
      let trimmedImg = img.trim();
      if (trimmedImg.includes('localhost:8000')) {
        const match = trimmedImg.match(/http:\/\/localhost:8000(\/.*)/);
        if (match) trimmedImg = match[1];
      }
      if (trimmedImg.startsWith('http://') || trimmedImg.startsWith('https://')) {
        const urlObj = new URL(trimmedImg);
        trimmedImg = urlObj.pathname;
      }
      return {
        type: 'image',
        url: trimmedImg.startsWith('/') ? trimmedImg : `/${trimmedImg}`,
        thumbnail: null,
        duration: null
      };
    });
  }
  
  return [];
};

// 获取维修照片（维修人员上传）
const getRepairMediaFiles = (data) => {
  if (!data) return [];
  
  if (data.repair_media_files && Array.isArray(data.repair_media_files)) {
    return data.repair_media_files
      .filter(item => item && item.file_url && item.file_url.trim())
      .map(item => {
        let fileUrl = item.file_url.trim();
        let thumbnailUrl = item.thumbnail_url ? item.thumbnail_url.trim() : null;
        
        if (fileUrl.includes('localhost:8000')) {
          const match = fileUrl.match(/http:\/\/localhost:8000(\/.*)/);
          if (match) fileUrl = match[1];
        }
        if (fileUrl.startsWith('http://') || fileUrl.startsWith('https://')) {
          const urlObj = new URL(fileUrl);
          fileUrl = urlObj.pathname;
        }
        if (fileUrl && !fileUrl.startsWith('/uploads')) {
          fileUrl = fileUrl.startsWith('/') ? `/uploads${fileUrl}` : `/uploads/${fileUrl}`;
        }
        
        if (thumbnailUrl) {
          if (thumbnailUrl.includes('localhost:8000')) {
            const match = thumbnailUrl.match(/http:\/\/localhost:8000(\/.*)/);
            if (match) thumbnailUrl = match[1];
          }
          if (thumbnailUrl.startsWith('http://') || thumbnailUrl.startsWith('https://')) {
            const urlObj = new URL(thumbnailUrl);
            thumbnailUrl = urlObj.pathname;
          }
          if (thumbnailUrl && !thumbnailUrl.startsWith('/uploads')) {
            thumbnailUrl = thumbnailUrl.startsWith('/') ? `/uploads${thumbnailUrl}` : `/uploads/${thumbnailUrl}`;
          }
        }
        
        const mediaType = item.media_type || (item.type === 'video' ? 'video' : (item.type === 'voice' ? 'voice' : 'image'));
        
        return {
          type: mediaType,
          url: fileUrl,
          thumbnail: thumbnailUrl,
          duration: item.duration
        };
      }).filter(Boolean);
  }
  
  return [];
};

// 获取图片列表（兼容旧代码）
const getImages = (data) => {
  return getMediaFiles(data)
    .filter(media => media.type === 'image')
    .map(media => media.url);
};

// 格式化视频时长
const formatDuration = (duration) => {
  if (!duration) return '';
  const seconds = Math.floor(duration / 1000);
  const mins = Math.floor(seconds / 60);
  const secs = seconds % 60;
  return `${mins}:${secs.toString().padStart(2, '0')}`;
};

// 播放视频（弹窗方式）
const playVideo = (videoUrl, thumbnail) => {
  previewMedia.value = {
    type: 'video',
    url: videoUrl,
    thumbnail: thumbnail
  };
  mediaPreviewVisible.value = true;
};

// 预览图片（弹窗方式）
const previewImage = (imgUrl) => {
  previewMedia.value = {
    type: 'image',
    url: imgUrl,
    thumbnail: ''
  };
  mediaPreviewVisible.value = true;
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

.detail-dialog .dialog-content {
  display: flex;
  flex-direction: column;
  gap: 20px;
}

.detail-dialog .dialog-content-row {
  display: flex;
  gap: 24px;
}

.detail-dialog .dialog-left {
  flex: 1;
  min-width: 380px;
}

.detail-dialog .dialog-right {
  flex: 1;
  min-width: 380px;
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
  max-height: 70vh;
  overflow-y: auto;
}

.detail-dialog .dialog-content {
  display: flex;
  flex-direction: column;
  gap: 20px;
}

.detail-dialog .detail-section {
  background: #ffffff;
  border-radius: 8px;
  padding: 16px;
  border: 1px solid #e2e8f0;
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

.detail-dialog .info-item label {
  font-size: 13px;
  color: #64748b;
}

.detail-dialog .info-item span {
  font-size: 14px;
  color: #1e293b;
  font-weight: 500;
}

.detail-dialog .description-content {
  font-size: 15px;
  color: #475569;
  line-height: 1.7;
  padding: 12px;
  background: #f8fafc;
  border-radius: 6px;
  border: 1px solid #e2e8f0;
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

.detail-dialog .media-preview-list {
  display: flex;
  flex-wrap: wrap;
  gap: 12px;
  margin-top: 12px;
}

.detail-dialog .media-item {
  position: relative;
}

.detail-dialog .preview-image {
  width: 120px;
  height: 120px;
  object-fit: cover;
  border-radius: 8px;
  cursor: pointer;
  border: 2px solid #e2e8f0;
  transition: all 0.3s ease;
}

.detail-dialog .preview-image:hover {
  border-color: #667eea;
  transform: scale(1.05);
  box-shadow: 0 4px 12px rgba(102, 126, 234, 0.3);
}

.detail-dialog .video-preview {
  position: relative;
  width: 120px;
  height: 120px;
  border-radius: 8px;
  overflow: hidden;
  border: 2px solid #e2e8f0;
  cursor: pointer;
  transition: all 0.3s ease;
}

.detail-dialog .video-preview:hover {
  border-color: #667eea;
  transform: scale(1.05);
  box-shadow: 0 4px 12px rgba(102, 126, 234, 0.3);
}

.detail-dialog .video-thumbnail {
  width: 100%;
  height: 100%;
  object-fit: cover;
}

.detail-dialog .play-overlay {
  position: absolute;
  top: 50%;
  left: 50%;
  transform: translate(-50%, -50%);
  width: 40px;
  height: 40px;
  background: rgba(0, 0, 0, 0.6);
  border-radius: 50%;
  display: flex;
  justify-content: center;
  align-items: center;
}

.detail-dialog .play-icon {
  color: white;
  font-size: 20px;
  margin-left: 4px;
}

.detail-dialog .video-duration {
  position: absolute;
  bottom: 4px;
  right: 4px;
  background: rgba(0, 0, 0, 0.7);
  color: white;
  font-size: 11px;
  padding: 2px 6px;
  border-radius: 4px;
}

.detail-dialog .audio-preview {
  width: 180px;
  padding: 12px;
  background: #f8fafc;
  border-radius: 8px;
  border: 2px solid #e2e8f0;
}

.detail-dialog .audio-player {
  width: 100%;
  min-height: 40px;
}

.detail-dialog .audio-duration {
  display: block;
  text-align: center;
  font-size: 12px;
  color: #94a3b8;
  margin-top: 6px;
}

/* 媒体预览弹窗样式 */
.media-preview-dialog {
  max-width: 90vw;
}

.media-preview-dialog :deep(.el-dialog__body) {
  padding: 0;
  background: #000;
  display: flex;
  justify-content: center;
  align-items: center;
}

.media-preview-dialog .media-preview-content {
  display: flex;
  justify-content: center;
  align-items: center;
  max-width: 100%;
  max-height: 70vh;
}

.media-preview-dialog .preview-full-image {
  max-width: 100%;
  max-height: 70vh;
  object-fit: contain;
  cursor: pointer;
}

.media-preview-dialog .preview-full-video {
  max-width: 100%;
  max-height: 70vh;
  object-fit: contain;
}
</style>
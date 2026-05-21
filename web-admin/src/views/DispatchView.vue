<template>
  <div class="dispatch">
    <el-card shadow="hover" style="margin-bottom: 20px;">
      <template #header>
        <div class="card-header">
          <span>工单派单</span>
        </div>
      </template>
      <el-form :model="searchForm" :inline="true" class="mb-4">
        <el-form-item label="工单编号">
          <el-input v-model="searchForm.id" placeholder="请输入工单编号" />
        </el-form-item>
        <el-form-item label="状态">
          <el-select v-model="searchForm.status" placeholder="请选择状态">
            <el-option label="全部" value="all" />
            <el-option label="待派单" value="submitted" />
            <el-option label="已派单" value="assigned" />
            <el-option label="维修中" value="processing" />
            <el-option label="待审批" value="pending_review" />
            <el-option label="已完成" value="completed" />
            <el-option label="已驳回" value="rejected" />
            <el-option label="返修中" value="rework" />
          </el-select>
        </el-form-item>
        <el-form-item label="报修类型">
          <el-select v-model="searchForm.type" placeholder="请选择类型">
            <el-option label="全部" value="all" />
            <el-option label="水电维修" value="repair" />
            <el-option label="公共卫生" value="sanitation" />
            <el-option label="安全隐患" value="safety" />
            <el-option label="道路安全" value="road_safety" />
            <el-option label="绿化养护" value="greening" />
            <el-option label="设备故障" value="equipment" />
            <el-option label="噪音扰民" value="noise" />
            <el-option label="建议反馈" value="suggestion" />
            <el-option label="其他" value="other" />
          </el-select>
        </el-form-item>
      </el-form>
      <el-form :model="searchForm" :inline="true" class="mb-4">
        <el-form-item label="优先级">
          <el-select v-model="searchForm.priority" placeholder="请选择优先级">
            <el-option label="全部" value="all" />
            <el-option label="低" value="low" />
            <el-option label="中" value="medium" />
            <el-option label="高" value="high" />
          </el-select>
        </el-form-item>
        <el-form-item label="排序">
          <el-select v-model="searchForm.sort" placeholder="请选择排序方式">
            <el-option label="创建时间（最新）" value="created_at_desc" />
            <el-option label="创建时间（最早）" value="created_at_asc" />
            <el-option label="优先级（高到低）" value="priority_desc" />
          </el-select>
        </el-form-item>
        <el-form-item>
          <el-button type="primary" @click="search">
            <el-icon><Search /></el-icon> 搜索
          </el-button>
          <el-button @click="resetSearch">重置</el-button>
        </el-form-item>
      </el-form>
      <el-table :data="tickets" style="width: 100%" v-loading="loading">
        <el-table-column prop="feedback_no" label="工单编号" width="120" />
        <el-table-column prop="title" label="工单标题" />
        <el-table-column prop="type_display" label="报修类型" width="100" />
        <el-table-column label="详细位置" width="200">
          <template #default="{ row }">
            <div>
              <div>{{ row.location_display || '未填写' }}</div>
              <div v-if="row.building || row.room" class="text-xs text-gray-500">
                {{ row.building || '' }} {{ row.room || '' }}
              </div>
            </div>
          </template>
        </el-table-column>
        <el-table-column prop="description" label="问题描述" show-overflow-tooltip />
        <el-table-column label="联系电话" width="120">
          <template #default="{ row }">
            {{ row.contact_phone || '未填写' }}
          </template>
        </el-table-column>
        <el-table-column label="优先级" width="80">
          <template #default="{ row }">
            <el-tag :type="getPriorityType(row.priority)">{{ getPriorityText(row.priority) }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="status_display" label="状态" width="100">
          <template #default="{ row }">
            <el-tag :type="getStatusType(row.status)">{{ row.status_display }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="created_at_display" label="创建时间" width="180" />
        <el-table-column label="操作" width="280">
          <template #default="{ row }">
            <el-button type="primary" size="small" @click="assignWorker(row)" :disabled="!canAssign(row.status)">
              派单
            </el-button>
            <el-button size="small" @click="reassignWorker(row)" :disabled="!canReassign(row.status)">
              改派
            </el-button>
            <el-button size="small" @click="replyTicket(row)">
              回复
            </el-button>
            <el-button size="small" @click="viewTicket(row.id)">
              查看
            </el-button>
          </template>
        </el-table-column>
      </el-table>
      <div class="pagination" style="margin-top: 20px;">
        <el-pagination
          v-model:current-page="currentPage"
          v-model:page-size="pageSize"
          layout="total, prev, pager, next, jumper"
          :total="total"
          @current-change="handleCurrentChange"
        />
      </div>
    </el-card>
    <!-- 派单对话框 -->
    <el-dialog
      v-model="assignDialogVisible"
      title="派单"
      width="600px"
    >
      <el-form :model="assignForm" label-width="100px">
        <el-form-item label="工单编号">
          <el-input v-model="assignForm.ticketId" readonly />
        </el-form-item>
        <el-form-item label="工单标题">
          <el-input v-model="assignForm.ticketTitle" readonly />
        </el-form-item>
        <el-form-item label="报修类型">
          <el-input v-model="assignForm.ticketType" readonly />
        </el-form-item>
        <el-form-item label="详细位置">
          <el-input v-model="assignForm.ticketLocation" readonly type="textarea" rows="2" />
        </el-form-item>
        <el-form-item label="问题描述">
          <el-input v-model="assignForm.ticketDescription" readonly type="textarea" rows="3" />
        </el-form-item>
        <el-form-item label="联系电话">
          <el-input v-model="assignForm.contactPhone" readonly />
        </el-form-item>
        <el-form-item label="工作人员" required>
          <el-select v-model="assignForm.workerId" placeholder="请选择工作人员" v-loading="loadingWorkers">
            <el-option
              v-for="worker in workers"
              :key="worker.value"
              :label="worker.label"
              :value="worker.value"
            />
          </el-select>
        </el-form-item>
        <el-form-item label="派单备注">
          <el-input
            v-model="assignForm.remark"
            type="textarea"
            rows="3"
            placeholder="请输入派单备注，如故障详情、注意事项等"
          />
        </el-form-item>
      </el-form>
      <template #footer>
        <span class="dialog-footer">
          <el-button @click="assignDialogVisible = false">取消</el-button>
          <el-button type="primary" @click="confirmAssign" :loading="submitting">确定</el-button>
        </span>
      </template>
    </el-dialog>
    
    <!-- 改派对话框 -->
    <el-dialog
      v-model="reassignDialogVisible"
      title="改派"
      width="600px"
    >
      <el-form :model="reassignForm" label-width="100px">
        <el-form-item label="工单编号">
          <el-input v-model="reassignForm.ticketId" readonly />
        </el-form-item>
        <el-form-item label="工单标题">
          <el-input v-model="reassignForm.ticketTitle" readonly />
        </el-form-item>
        <el-form-item label="当前处理人">
          <el-input v-model="reassignForm.currentWorker" readonly />
        </el-form-item>
        <el-form-item label="新处理人员" required>
          <el-select v-model="reassignForm.workerId" placeholder="请选择新处理人员" v-loading="loadingWorkers">
            <el-option
              v-for="worker in workers"
              :key="worker.value"
              :label="worker.label"
              :value="worker.value"
            />
          </el-select>
        </el-form-item>
        <el-form-item label="改派备注">
          <el-input
            v-model="reassignForm.remark"
            type="textarea"
            rows="3"
            placeholder="请输入改派原因"
          />
        </el-form-item>
      </el-form>
      <template #footer>
        <span class="dialog-footer">
          <el-button @click="reassignDialogVisible = false">取消</el-button>
          <el-button type="primary" @click="confirmReassign" :loading="submitting">确定</el-button>
        </span>
      </template>
    </el-dialog>
    
    <!-- 回复对话框 -->
    <el-dialog
      v-model="replyDialogVisible"
      title="回复工单"
      width="600px"
    >
      <el-form :model="replyForm" label-width="100px">
        <el-form-item label="工单编号">
          <el-input v-model="replyForm.ticketId" readonly />
        </el-form-item>
        <el-form-item label="工单标题">
          <el-input v-model="replyForm.ticketTitle" readonly />
        </el-form-item>
        <el-form-item label="回复内容" required>
          <el-input
            v-model="replyForm.content"
            type="textarea"
            rows="5"
            placeholder="请输入回复内容"
          />
        </el-form-item>
      </el-form>
      <template #footer>
        <span class="dialog-footer">
          <el-button @click="replyDialogVisible = false">取消</el-button>
          <el-button type="primary" @click="confirmReply" :loading="submitting">发送</el-button>
        </span>
      </template>
    </el-dialog>
    
    <!-- 驳回对话框 -->
    <el-dialog
      title="驳回工单"
      v-model="rejectDialogVisible"
      width="400px"
    >
      <el-form :model="rejectForm" label-width="100px">
        <el-form-item label="工单编号">
          <el-input v-model="rejectForm.ticketId" readonly />
        </el-form-item>
        <el-form-item label="工单标题">
          <el-input v-model="rejectForm.ticketTitle" readonly />
        </el-form-item>
        <el-form-item label="驳回原因" required>
          <el-input
            v-model="rejectForm.reason"
            type="textarea"
            rows="4"
            placeholder="请输入驳回原因"
          />
        </el-form-item>
      </el-form>
      <template #footer>
        <span class="dialog-footer">
          <el-button @click="rejectDialogVisible = false">取消</el-button>
          <el-button type="danger" @click="confirmReject" :loading="submitting">确认驳回</el-button>
        </span>
      </template>
    </el-dialog>
    
    <!-- 视频预览弹窗 -->
    <div v-if="showVideoModal" class="video-modal-overlay" @click="closeVideoModal">
      <div class="video-modal-content" @click.stop>
        <button class="video-modal-close" @click="closeVideoModal">×</button>
        <video 
          :src="currentVideoUrl" 
          controls 
          class="modal-video-player"
          autoplay
          poster="https://neeko-copilot.bytedance.net/api/text_to_image?prompt=video%20thumbnail%20placeholder&image_size=square"
        />
      </div>
    </div>
    
    <!-- 工单详情对话框 -->
    <el-dialog
      v-model="detailDialogVisible"
      title="工单详情"
      width="1000px"
      center
      destroy-on-close
      :close-on-click-modal="false"
    >
      <div v-loading="loadingDetail" class="detail-container">
        <!-- 右上角附件区域 -->
        <div class="attachment-sidebar" v-if="ticketDetail.media_files && ticketDetail.media_files.length > 0">
          <div class="attachment-header">
            <span class="attachment-title">附件</span>
            <span class="attachment-count">{{ ticketDetail.media_files.length }}个</span>
          </div>
          <div class="attachment-list">
            <div 
              v-for="(file, index) in ticketDetail.media_files" 
              :key="index" 
              class="attachment-item"
            >
              <template v-if="file.media_type === 'image' || !file.media_type">
                <el-image 
                  :src="file.file_url" 
                  :preview-src-list="imageUrls"
                  :preview-index="index"
                  class="attachment-image"
                  mode="contain"
                />
              </template>
              <template v-else-if="file.media_type === 'video'">
                <div class="attachment-video" @click="openVideoModal(file.file_url)">
                  <video 
                    :src="file.file_url" 
                    controls 
                    class="video-thumb"
                    poster="https://neeko-copilot.bytedance.net/api/text_to_image?prompt=video%20thumbnail%20placeholder&image_size=square"
                  />
                  <div class="video-overlay">
                    <span class="play-icon">▶</span>
                  </div>
                </div>
              </template>
              <template v-else-if="file.media_type === 'voice'">
                <div class="attachment-voice">
                  <div v-if="!file.file_url" class="audio-error">
                    <span class="error-icon">⚠</span>
                    <span class="error-text">音频文件未上传</span>
                  </div>
                  <audio 
                    v-else
                    :src="file.audio_blob_url || file.file_url" 
                    controls 
                    class="audio-thumb"
                    preload="metadata"
                    @error="(e) => handleAudioError(file, e)"
                    @loadedmetadata="(e) => handleAudioLoaded(file, e)"
                  />
                  <div class="audio-duration" v-if="file.duration">
                    {{ formatDuration(file.duration) }}
                  </div>
                </div>
              </template>
              <span class="attachment-name">{{ file.file_name || `附件${index + 1}` }}</span>
            </div>
          </div>
        </div>
        
        <!-- 左侧主内容区域 -->
        <div class="main-content">
          <!-- 工单基本信息 -->
          <el-card shadow="hover" class="info-card">
            <template #header>
              <div class="card-header">
                <span>基本信息</span>
              </div>
            </template>
            <div class="info-grid">
              <div class="info-item">
                <label>工单编号</label>
                <span>{{ ticketDetail.feedback_no || '-' }}</span>
              </div>
              <div class="info-item">
                <label>工单标题</label>
                <span>{{ ticketDetail.title || '-' }}</span>
              </div>
              <div class="info-item">
                <label>报修类型</label>
                <span>{{ ticketDetail.type_display || '-' }}</span>
              </div>
              <div class="info-item">
                <label>详细位置</label>
                <span>{{ ticketDetail.location_display || '-' }}</span>
              </div>
              <div class="info-item">
                <label>问题描述</label>
                <span class="multi-line">{{ ticketDetail.description || '-' }}</span>
              </div>
              <div class="info-item">
                <label>联系电话</label>
                <span>{{ ticketDetail.contact_phone || '-' }}</span>
              </div>
              <div class="info-item">
                <label>优先级</label>
                <el-tag :type="getPriorityType(ticketDetail.priority)">{{ getPriorityText(ticketDetail.priority) }}</el-tag>
              </div>
              <div class="info-item">
                <label>状态</label>
                <el-tag :type="getStatusType(ticketDetail.status)">{{ ticketDetail.status_display || '-' }}</el-tag>
              </div>
              <div class="info-item">
                <label>创建时间</label>
                <span>{{ formatTime(ticketDetail.created_at) || ticketDetail.created_at_display || '-' }}</span>
              </div>
              <div class="info-item">
                <label>处理人</label>
                <span>{{ ticketDetail.assignee?.name || ticketDetail.assignee_name || ticketDetail.assigned_to_name || '-' }}</span>
              </div>
            </div>
          </el-card>
          
          <!-- 维修结果信息 -->
          <el-card shadow="hover" class="info-card" v-if="ticketDetail.solution || ticketDetail.completed_at || (ticketDetail.repair_media_files && ticketDetail.repair_media_files.length > 0)">
            <template #header>
              <div class="card-header">
                <span>维修结果</span>
              </div>
            </template>
            <div class="repair-result">
              <div v-if="ticketDetail.solution" class="solution-item">
                <label>维修说明</label>
                <div class="solution-content">{{ ticketDetail.solution }}</div>
              </div>
              <div v-if="ticketDetail.completed_at" class="completed-time">
                <label>完成时间</label>
                <span>{{ ticketDetail.completed_at_display || formatTime(ticketDetail.completed_at) || '-' }}</span>
              </div>
              <!-- 维修人员上传的附件 -->
              <div v-if="ticketDetail.repair_media_files && ticketDetail.repair_media_files.length > 0" class="repair-attachments">
                <label>维修照片</label>
                <div class="attachments-grid">
                  <div 
                    v-for="(file, index) in ticketDetail.repair_media_files" 
                    :key="index" 
                    class="attachment-item-wrapper"
                  >
                    <template v-if="file.media_type === 'image' || !file.media_type">
                      <el-image 
                        :src="file.file_url" 
                        :preview-src-list="imageUrls"
                        :preview-index="index"
                        class="attachment-image-small"
                        mode="contain"
                      />
                    </template>
                    <template v-else-if="file.media_type === 'video'">
                      <div class="attachment-video-small" @click="openVideoModal(file.file_url)">
                        <video 
                          :src="file.file_url" 
                          controls 
                          class="video-thumb-small"
                          poster="https://neeko-copilot.bytedance.net/api/text_to_image?prompt=video%20thumbnail%20placeholder&image_size=square"
                        />
                        <div class="video-overlay-small">
                          <span class="play-icon-small">▶</span>
                        </div>
                      </div>
                    </template>
                    <template v-else-if="file.media_type === 'voice'">
                      <div class="attachment-voice-small">
                        <audio 
                          :src="file.audio_blob_url || file.file_url" 
                          controls 
                          class="audio-thumb-small"
                          preload="metadata"
                        />
                      </div>
                    </template>
                    <span class="attachment-name-small">{{ file.file_name || `附件${index + 1}` }}</span>
                  </div>
                </div>
              </div>
            </div>
          </el-card>
          
          <!-- 横向时间轴 - 处理流程 -->
          <el-card shadow="hover" class="timeline-card">
            <template #header>
              <div class="card-header">
                <span>处理流程</span>
              </div>
            </template>
            <div class="horizontal-timeline">
              <div 
                v-for="(item, index) in getVisibleSteps(timelineData, ticketDetail.status)" 
                :key="index" 
                class="timeline-step"
                :class="{ active: isStepActive(item.status, ticketDetail.status), completed: isStepCompleted(item.status, ticketDetail.status) }"
              >
                <div class="step-dot">
                  <span class="dot-icon">{{ getStepIcon(item.status) }}</span>
                </div>
                <div v-if="index < getVisibleSteps(timelineData, ticketDetail.status).length - 1" class="step-line-wrapper">
                  <div class="step-line-progress"></div>
                </div>
                <div class="step-content">
                  <div class="step-title">{{ item.title }}</div>
                  <div class="step-time">{{ formatTime(item.timestamp) }}</div>
                  <div class="step-desc">{{ item.description }}</div>
                </div>
              </div>
              <div v-if="timelineData.length === 0" class="empty-timeline">
                <el-empty description="暂无处理记录" />
              </div>
            </div>
          </el-card>
          
          <!-- 回复记录 -->
          <el-card shadow="hover" class="comments-card" v-if="commentsData.length > 0">
            <template #header>
              <div class="card-header">
                <span>回复记录</span>
              </div>
            </template>
            <div class="comments-list">
              <div v-for="(comment, index) in commentsData" :key="index" class="comment-item">
                <div class="comment-header">
                  <span class="comment-user">{{ comment.user_nickname || comment.username || '管理员' }}</span>
                  <span class="comment-time">{{ formatTime(comment.created_at) }}</span>
                </div>
                <div class="comment-content">{{ comment.content }}</div>
              </div>
            </div>
          </el-card>
        </div>
      </div>
      <template #footer>
        <span class="dialog-footer">
          <el-button @click="detailDialogVisible = false">关闭</el-button>
          <el-button 
            v-if="canApprove(ticketDetail.status)" 
            type="success" 
            @click="handleApprove"
            :loading="submitting"
          >
            通过
          </el-button>
          <el-button 
            v-if="canReject(ticketDetail.status)" 
            type="danger" 
            @click="openRejectModal"
          >
            驳回
          </el-button>
        </span>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, onMounted, onUnmounted } from 'vue'
import { Search } from '@element-plus/icons-vue'
import { ElMessage } from 'element-plus'
import { api } from '../utils/api'

const audioBlobUrls = ref({})
const audioErrors = ref({})

const fetchAudioFile = async (fileUrl) => {
  if (audioBlobUrls.value[fileUrl]) {
    return audioBlobUrls.value[fileUrl]
  }
  
  if (audioErrors.value[fileUrl]) {
    console.warn('音频文件之前加载失败，跳过重试:', fileUrl)
    return fileUrl
  }
  
  const filename = fileUrl.split('/').pop()
  const apiUrl = `/api/v1/upload/download/audio/${filename}`
  
  console.log(`[Audio] 开始获取音频文件: ${apiUrl}`)
  
  try {
    const token = localStorage.getItem('token')
    const response = await fetch(apiUrl, {
      method: 'GET',
      headers: {
        'Authorization': `Bearer ${token}`,
        'Accept': 'audio/*'
      }
    })
    
    console.log(`[Audio] HTTP状态码: ${response.status}`)
    
    if (!response.ok) {
      const errorText = await response.text().catch(() => '')
      throw new Error(`HTTP error! status: ${response.status}, message: ${errorText}`)
    }
    
    const contentType = response.headers.get('content-type') || 'audio/mpeg'
    const contentLength = response.headers.get('content-length')
    
    console.log(`[Audio] Content-Type: ${contentType}, Content-Length: ${contentLength}`)
    
    if (!contentType.startsWith('audio/')) {
      throw new Error(`Invalid content type: ${contentType}`)
    }
    
    const blob = await response.blob()
    console.log(`[Audio] Blob大小: ${blob.size} bytes, 类型: ${blob.type}`)
    
    const blobUrl = URL.createObjectURL(blob)
    audioBlobUrls.value[fileUrl] = blobUrl
    
    console.log(`[Audio] 音频文件获取成功，Blob URL已创建`)
    return blobUrl
  } catch (error) {
    console.error('[Audio] 获取音频文件失败:', error)
    audioErrors.value[fileUrl] = error.message
    ElMessage.error(`音频文件加载失败: ${error.message}`)
    return fileUrl
  }
}

const cleanupAudioUrls = () => {
  Object.values(audioBlobUrls.value).forEach(url => {
    URL.revokeObjectURL(url)
  })
  audioBlobUrls.value = {}
  audioErrors.value = {}
}

const handleAudioError = (file, event) => {
  console.error(`[Audio] 文件播放失败: ${file.file_url}`, event)
  const errorMessage = event.target.error ? event.target.error.message : '未知错误'
  ElMessage.error(`音频播放失败: ${errorMessage}`)
}

const handleAudioLoaded = (file, event) => {
  console.log(`[Audio] 文件加载完成: ${file.file_url}, 时长: ${event.target.duration}s`)
}

const formatDuration = (seconds) => {
  if (!seconds || isNaN(seconds)) return ''
  const mins = Math.floor(seconds / 60)
  const secs = Math.floor(seconds % 60)
  return `${mins.toString().padStart(2, '0')}:${secs.toString().padStart(2, '0')}`
}

const searchForm = ref({
  id: '',
  status: 'all',
  type: 'all',
  priority: 'all',
  sort: 'created_at_desc'
})

const tickets = ref([])
const workers = ref([])
const loading = ref(false)
const loadingWorkers = ref(false)
const submitting = ref(false)
const currentPage = ref(1)
const pageSize = ref(15)
const total = ref(0)

const assignDialogVisible = ref(false)
const assignForm = ref({
  ticketId: '',
  ticketTitle: '',
  ticketType: '',
  ticketLocation: '',
  ticketDescription: '',
  contactPhone: '',
  workerId: '',
  remark: ''
})

// 工单详情弹窗
const detailDialogVisible = ref(false)
const loadingDetail = ref(false)
const ticketDetail = ref({})
const timelineData = ref([])
const commentsData = ref([])
const imageUrls = ref([])

// 改派对话框
const reassignDialogVisible = ref(false)
const reassignForm = ref({
  ticketId: '',
  ticketTitle: '',
  currentWorker: '',
  workerId: '',
  remark: ''
})

// 回复对话框
const replyDialogVisible = ref(false)
const replyForm = ref({
  ticketId: '',
  ticketTitle: '',
  content: ''
})

// 驳回对话框
const rejectDialogVisible = ref(false)
const rejectForm = ref({
  ticketId: '',
  ticketTitle: '',
  reason: ''
})

const getStatusType = (status) => {
  switch (status) {
    case 'submitted':
    case 'pending_review':
      return 'warning'
    case 'assigned':
    case 'processing':
      return 'primary'
    case 'completed':
      return 'success'
    case 'rejected':
    case 'rework':
      return 'danger'
    default:
      return ''
  }
}

const getPriorityType = (priority) => {
  switch (priority) {
    case 'high':
      return 'danger'
    case 'medium':
      return 'warning'
    case 'low':
      return 'success'
    default:
      return ''
  }
}

const getPriorityText = (priority) => {
  switch (priority) {
    case 'high':
      return '高'
    case 'medium':
      return '中'
    case 'low':
      return '低'
    default:
      return '中'
  }
}

// 格式化时间（转换为北京时间）
const formatTime = (timeString) => {
  if (!timeString) return ''
  try {
    const date = new Date(timeString)
    if (isNaN(date.getTime())) {
      return timeString.replace('T', ' ').replace(/\.\d+Z?$/, '')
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
    }).replace(/\//g, '-')
  } catch {
    return timeString.replace('T', ' ').replace(/\.\d+Z?$/, '')
  }
}

// 获取时间轴类型
const getTimelineType = (status, currentStatus) => {
  // 定义状态的优先级顺序
  const statusOrder = ['submitted', 'assigned', 'processing', 'pending_review', 'completed', 'rejected', 'rework']
  const currentIndex = statusOrder.indexOf(currentStatus)
  const statusIndex = statusOrder.indexOf(status)
  
  // 如果当前状态还未到达该环节，显示灰色
  if (statusIndex > currentIndex) {
    return ''
  }
  
  switch (status) {
    case 'submitted':
      return 'success'
    case 'assigned':
      return 'primary'
    case 'processing':
      return 'warning'
    case 'completed':
      return 'success'
    case 'rejected':
      return 'danger'
    case 'rework':
      return 'warning'
    case 'pending_review':
      return 'warning'
    default:
      return 'info'
  }
}

// 获取时间轴图标
const getTimelineIcon = (status, currentStatus) => {
  // 定义状态的优先级顺序
  const statusOrder = ['submitted', 'assigned', 'processing', 'pending_review', 'completed', 'rejected', 'rework']
  const currentIndex = statusOrder.indexOf(currentStatus)
  const statusIndex = statusOrder.indexOf(status)
  
  // 如果当前状态还未到达该环节，显示默认图标
  if (statusIndex > currentIndex) {
    return 'Timer'
  }
  
  switch (status) {
    case 'submitted':
      return 'Timer'
    case 'assigned':
      return 'User'
    case 'processing':
      return 'Tools'
    case 'completed':
      return 'Check'
    case 'rejected':
      return 'Close'
    case 'rework':
      return 'RefreshLeft'
    case 'pending_review':
      return 'View'
    default:
      return 'Timer'
  }
}

const canAssign = (status) => {
  return status === 'submitted' || status === 'rejected' || status === 'rework'
}

const canReassign = (status) => {
  return status === 'assigned' || status === 'processing' || status === 'pending_review'
}

const statusOrder = ['submitted', 'assigned', 'processing', 'pending_review', 'completed', 'rejected', 'rework']

const isStepCompleted = (stepStatus, currentStatus) => {
  const currentIndex = statusOrder.indexOf(currentStatus)
  const stepIndex = statusOrder.indexOf(stepStatus)
  return stepIndex <= currentIndex
}

const isStepActive = (stepStatus, currentStatus) => {
  return stepStatus === currentStatus
}

const getVisibleSteps = (steps, currentStatus) => {
  if (!currentStatus) return steps
  
  const statusMap = {
    'submitted': 0,
    'assigned': 1,
    'processing': 2,
    'pending_review': 3,
    'completed': 4,
    'rejected': 0,
    'rework': 2
  }
  
  const showUpToIndex = statusMap[currentStatus] !== undefined ? statusMap[currentStatus] : steps.length - 1
  
  return steps.filter((step, index) => index <= showUpToIndex)
}

const canApprove = (status) => {
  return status === 'pending_review'
}

const canReject = (status) => {
  return status === 'pending_review' || status === 'assigned' || status === 'processing'
}

const handleApprove = async () => {
  try {
    submitting.value = true
    await api.manager.approvalAction(ticketDetail.value.id, { action: 'approve' })
    ElMessage.success('审批通过成功')
    detailDialogVisible.value = false
    fetchTickets()
  } catch (error) {
    console.error('审批通过失败:', error)
    ElMessage.error(error.message || '审批通过失败')
  } finally {
    submitting.value = false
  }
}

const openRejectModal = () => {
  rejectForm.value = {
    ticketId: ticketDetail.value.feedback_no,
    ticketTitle: ticketDetail.value.title,
    reason: ''
  }
  rejectDialogVisible.value = true
}

const confirmReject = async () => {
  if (!rejectForm.value.reason.trim()) {
    ElMessage.warning('请填写驳回原因')
    return
  }
  
  try {
    submitting.value = true
    await api.manager.approvalAction(ticketDetail.value.id, { 
      action: 'reject', 
      reason: rejectForm.value.reason 
    })
    ElMessage.success('驳回成功')
    rejectDialogVisible.value = false
    detailDialogVisible.value = false
    fetchTickets()
  } catch (error) {
    console.error('驳回失败:', error)
    ElMessage.error(error.message || '驳回失败')
  } finally {
    submitting.value = false
  }
}

const getStepIcon = (status) => {
  switch (status) {
    case 'submitted':
      return '📋'
    case 'assigned':
      return '👤'
    case 'processing':
      return '🔧'
    case 'pending_review':
      return '✅'
    case 'completed':
      return '🎉'
    case 'rejected':
      return '❌'
    case 'rework':
      return '🔄'
    default:
      return '📌'
  }
}

const fetchTickets = async () => {
  try {
    loading.value = true
    const skip = (currentPage.value - 1) * pageSize.value
    const response = await api.manager.getApprovalList(searchForm.value.status, skip, pageSize.value)
    tickets.value = response.list || []
    total.value = response.total || tickets.value.length
  } catch (error) {
    console.error('获取工单列表失败:', error)
    ElMessage.error('获取数据失败')
  } finally {
    loading.value = false
  }
}

const fetchWorkers = async () => {
  try {
    loadingWorkers.value = true
    const response = await api.manager.getManagePage()
    // 只显示维修工作人员
    const maintenanceWorkers = response.staff_list.filter(staff => {
      return staff.role === 'staff_maintenance'
    })
    workers.value = maintenanceWorkers.map(staff => ({
      value: staff.id,
      label: `${staff.nickname}（${staff.phone}）`
    }))
  } catch (error) {
    console.error('获取工作人员列表失败:', error)
    ElMessage.error('获取工作人员列表失败')
  } finally {
    loadingWorkers.value = false
  }
}

const search = () => {
  currentPage.value = 1
  fetchTickets()
}

const resetSearch = () => {
  searchForm.value = {
    id: '',
    status: 'all',
    type: 'all',
    priority: 'all',
    sort: 'created_at_desc'
  }
  currentPage.value = 1
  fetchTickets()
}

const assignWorker = (ticket) => {
  assignForm.value = {
    ticketId: ticket.feedback_no,
    ticketTitle: ticket.title,
    ticketType: ticket.type_display,
    ticketLocation: ticket.location_display || `${ticket.building || ''} ${ticket.room || ''}`,
    ticketDescription: ticket.description,
    contactPhone: ticket.contact_phone || '未填写',
    workerId: '',
    remark: ''
  }
  assignDialogVisible.value = true
}

const confirmAssign = async () => {
  if (!assignForm.value.workerId) {
    ElMessage.warning('请选择工作人员')
    return
  }
  
  try {
    submitting.value = true
    // 找到对应的工单ID
    const ticket = tickets.value.find(t => t.feedback_no === assignForm.value.ticketId)
    if (!ticket) {
      ElMessage.error('工单不存在')
      return
    }
    
    await api.manager.assignToStaff(ticket.id, assignForm.value.workerId)
    ElMessage.success('派单成功')
    assignDialogVisible.value = false
    fetchTickets() // 重新获取工单列表
  } catch (error) {
    console.error('派单失败:', error)
    ElMessage.error('派单失败')
  } finally {
    submitting.value = false
  }
}

const reassignWorker = (ticket) => {
  reassignForm.value = {
    ticketId: ticket.feedback_no,
    ticketTitle: ticket.title,
    currentWorker: ticket.assignee_name || ticket.assigned_to_name || '未分配',
    workerId: '',
    remark: ''
  }
  reassignDialogVisible.value = true
}

const confirmReassign = async () => {
  if (!reassignForm.value.workerId) {
    ElMessage.warning('请选择新处理人员')
    return
  }
  
  try {
    submitting.value = true
    // 找到对应的工单ID
    const ticket = tickets.value.find(t => t.feedback_no === reassignForm.value.ticketId)
    if (!ticket) {
      ElMessage.error('工单不存在')
      return
    }
    
    await api.manager.assignToStaff(ticket.id, reassignForm.value.workerId)
    ElMessage.success('改派成功')
    reassignDialogVisible.value = false
    fetchTickets() // 重新获取工单列表
  } catch (error) {
    console.error('改派失败:', error)
    ElMessage.error('改派失败')
  } finally {
    submitting.value = false
  }
}

const replyTicket = (ticket) => {
  replyForm.value = {
    ticketId: ticket.feedback_no,
    ticketTitle: ticket.title,
    content: ''
  }
  replyDialogVisible.value = true
}

const confirmReply = async () => {
  if (!replyForm.value.content.trim()) {
    ElMessage.warning('请输入回复内容')
    return
  }
  
  try {
    submitting.value = true
    // 找到对应的工单ID
    const ticket = tickets.value.find(t => t.feedback_no === replyForm.value.ticketId)
    if (!ticket) {
      ElMessage.error('工单不存在')
      return
    }
    
    await api.feedbacks.addComment(ticket.id, replyForm.value.content)
    ElMessage.success('回复成功')
    replyDialogVisible.value = false
    fetchTickets() // 重新获取工单列表
  } catch (error) {
    console.error('回复失败:', error)
    ElMessage.error(error.message || '回复失败')
  } finally {
    submitting.value = false
  }
}

const viewTicket = async (id) => {
  try {
    loadingDetail.value = true
    detailDialogVisible.value = true
    
    // 获取完整的工单详情
    const detailResponse = await api.manager.getApprovalDetail(id)
    
    // 处理媒体文件URL
    if (detailResponse.media_files) {
      detailResponse.media_files = await Promise.all(
        detailResponse.media_files.map(async (file) => {
          let fileUrl = file.file_url || file.url
          
          if (fileUrl) {
            if (fileUrl.startsWith('wxfile://')) {
              console.warn(`[Media] 检测到微信临时文件路径，需要从服务器获取: ${fileUrl}`)
              fileUrl = null
            } else if (!fileUrl.startsWith('http')) {
              fileUrl = `http://localhost:8000${fileUrl}`
            }
          }
          
          let thumbnailUrl = file.thumbnail_url
          if (thumbnailUrl && !thumbnailUrl.startsWith('http')) {
            thumbnailUrl = `http://localhost:8000${thumbnailUrl}`
          }
          
          let audioBlobUrl = null
          let audioDuration = file.duration || 0
          
          if (file.media_type === 'voice' && fileUrl) {
            audioBlobUrl = await fetchAudioFile(fileUrl)
          }
          
          return {
            ...file,
            file_url: fileUrl,
            url: fileUrl,
            thumbnail_url: thumbnailUrl,
            audio_blob_url: audioBlobUrl,
            audio_duration: audioDuration
          }
        })
      )
    }
    
    // 处理维修人员上传的媒体文件URL
    if (detailResponse.repair_media_files) {
      detailResponse.repair_media_files = await Promise.all(
        detailResponse.repair_media_files.map(async (file) => {
          let fileUrl = file.file_url || file.url
          
          if (fileUrl) {
            if (fileUrl.startsWith('wxfile://')) {
              console.warn(`[Media] 检测到微信临时文件路径，需要从服务器获取: ${fileUrl}`)
              fileUrl = null
            } else if (!fileUrl.startsWith('http')) {
              fileUrl = `http://localhost:8000${fileUrl}`
            }
          }
          
          let thumbnailUrl = file.thumbnail_url
          if (thumbnailUrl && !thumbnailUrl.startsWith('http')) {
            thumbnailUrl = `http://localhost:8000${thumbnailUrl}`
          }
          
          let audioBlobUrl = null
          let audioDuration = file.duration || 0
          
          if (file.media_type === 'voice' && fileUrl) {
            audioBlobUrl = await fetchAudioFile(fileUrl)
          }
          
          return {
            ...file,
            file_url: fileUrl,
            url: fileUrl,
            thumbnail_url: thumbnailUrl,
            audio_blob_url: audioBlobUrl,
            audio_duration: audioDuration
          }
        })
      )
    }
    
    ticketDetail.value = detailResponse
    
    // 提取图片URL用于预览（合并用户上传和维修人员上传的图片）
    const allMedia = [
      ...(detailResponse.media_files || []),
      ...(detailResponse.repair_media_files || [])
    ]
    imageUrls.value = allMedia
      .filter(f => f.media_type === 'image' || !f.media_type)
      .map(f => f.file_url)
    
    // 获取时间轴数据
    const timelineResponse = await api.manager.getFeedbackTimeline(id)
    timelineData.value = timelineResponse.timeline || []
    
    // 获取评论数据
    const commentsResponse = await api.feedbacks.getComments(id)
    commentsData.value = commentsResponse || []
  } catch (error) {
    console.error('获取工单详情失败:', error)
    ElMessage.error('获取工单详情失败')
  } finally {
    loadingDetail.value = false
  }
}

const handleCurrentChange = (current) => {
  currentPage.value = current
  fetchTickets()
}

// 视频预览弹窗
const showVideoModal = ref(false)
const currentVideoUrl = ref('')

const openVideoModal = (url) => {
  currentVideoUrl.value = url
  showVideoModal.value = true
}

const closeVideoModal = () => {
  showVideoModal.value = false
  currentVideoUrl.value = ''
}

onMounted(() => {
  fetchTickets()
  fetchWorkers()
})

onUnmounted(() => {
  cleanupAudioUrls()
})
</script>

<style scoped>
.dispatch {
  padding: 20px;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.mb-4 {
  margin-bottom: 16px;
}

.pagination {
  display: flex;
  justify-content: flex-end;
}

.dialog-footer {
  display: flex;
  justify-content: flex-end;
}

.text-xs {
  font-size: 12px;
}

.text-gray-500 {
  color: #909399;
}

.el-table__row:hover {
  background-color: #f5f7fa;
}

.el-tag {
  margin-right: 0;
}

/* 优先级标签样式 */
.el-tag--danger {
  background-color: #fef0f0;
  border-color: #fbc4c4;
  color: #f56c6c;
}

.el-tag--warning {
  background-color: #fdf6ec;
  border-color: #f5d0a9;
  color: #e6a23c;
}

.el-tag--success {
  background-color: #f0f9eb;
  border-color: #b7eb8f;
  color: #67c23a;
}

/* 派单对话框样式 */
.el-dialog__body {
  max-height: 700px;
  overflow-y: auto;
}

.el-form-item {
  margin-bottom: 16px;
}

/* 时间轴样式 */
.timeline-container {
  padding: 20px 0;
}

.timeline-content {
  padding: 10px 0;
}

.timeline-title {
  font-size: 16px;
  font-weight: bold;
  margin-bottom: 8px;
  color: #303133;
}

.timeline-description {
  font-size: 14px;
  line-height: 1.5;
  color: #606266;
  margin-bottom: 8px;
}

.timeline-operator {
  font-size: 12px;
  color: #909399;
  margin: 0;
}

.empty-timeline {
  padding: 40px 0;
  text-align: center;
}

/* 媒体文件展示样式 */
.media-gallery {
  display: flex;
  flex-wrap: wrap;
  gap: 16px;
}

.media-item-wrapper {
  width: calc(33.33% - 12px);
  display: flex;
  flex-direction: column;
  align-items: center;
}

.media-image {
  width: 100%;
  height: 150px;
  object-fit: cover;
  border-radius: 8px;
  cursor: pointer;
}

.media-video {
  width: 100%;
  height: 150px;
  position: relative;
  border-radius: 8px;
  overflow: hidden;
}

.video-player {
  width: 100%;
  height: 100%;
  object-fit: cover;
}

.video-poster-overlay {
  position: absolute;
  top: 0;
  left: 0;
  width: 100%;
  height: 100%;
  display: flex;
  align-items: center;
  justify-content: center;
  background: rgba(0, 0, 0, 0.3);
}

.thumbnail-image {
  max-width: 100%;
  max-height: 100%;
  object-fit: cover;
}

.media-voice {
  width: 100%;
  display: flex;
  flex-direction: column;
  align-items: center;
  padding: 16px;
  background: #f5f7fa;
  border-radius: 8px;
}

.audio-player {
  width: 100%;
  max-width: 200px;
}

.voice-duration {
  margin-top: 8px;
  font-size: 12px;
  color: #909399;
}

.media-filename {
  margin-top: 8px;
  font-size: 12px;
  color: #606266;
  text-align: center;
  word-break: break-all;
  max-width: 100%;
}

/* 回复记录样式 */
.comments-list {
  padding: 10px 0;
}

.comment-item {
  padding: 16px;
  background: #fafafa;
  border-radius: 8px;
  margin-bottom: 12px;
}

.comment-item:last-child {
  margin-bottom: 0;
}

.comment-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 8px;
}

.comment-user {
  font-weight: bold;
  color: #303133;
}

.comment-time {
  font-size: 12px;
  color: #909399;
}

.comment-content {
  font-size: 14px;
  line-height: 1.6;
  color: #606266;
}

/* 工单详情弹窗样式 */
.el-dialog {
  border-radius: 8px;
  overflow: hidden;
}

.el-dialog__body {
  padding: 0 !important;
  max-height: 80vh;
  overflow: hidden;
}

/* 详情容器布局 */
.detail-container {
  display: flex;
  height: 75vh;
  overflow: hidden;
  position: relative;
}

.main-content {
  flex: 1;
  overflow-y: auto;
  padding: 15px;
  padding-right: 230px;
}

/* 视频预览弹窗 */
.video-modal-overlay {
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: rgba(0, 0, 0, 0.8);
  display: flex;
  align-items: center;
  justify-content: center;
  z-index: 9999;
}

.video-modal-content {
  position: relative;
  max-width: 90vw;
  max-height: 85vh;
  background: #000;
  border-radius: 8px;
  overflow: hidden;
}

.video-modal-close {
  position: absolute;
  top: 10px;
  right: 15px;
  width: 32px;
  height: 32px;
  border: none;
  background: rgba(0, 0, 0, 0.5);
  color: #fff;
  font-size: 24px;
  cursor: pointer;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  z-index: 10;
  transition: background 0.3s;
}

.video-modal-close:hover {
  background: rgba(255, 255, 255, 0.2);
}

.modal-video-player {
  width: 100%;
  height: 100%;
  max-height: 85vh;
  object-fit: contain;
}

/* 视频缩略图播放覆盖层 */
.video-overlay {
  position: absolute;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  display: flex;
  align-items: center;
  justify-content: center;
  background: rgba(0, 0, 0, 0.3);
  opacity: 0;
  transition: opacity 0.3s;
  cursor: pointer;
}

.attachment-video:hover .video-overlay {
  opacity: 1;
}

.play-icon {
  width: 40px;
  height: 40px;
  background: rgba(255, 255, 255, 0.9);
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  color: #409eff;
  font-size: 16px;
  margin-left: 5px;
}

/* 右上角附件侧边栏 */
.attachment-sidebar {
  position: absolute;
  top: 15px;
  right: 15px;
  width: 200px;
  background: #fafafa;
  border-radius: 8px;
  padding: 12px;
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.1);
  z-index: 10;
  max-height: calc(100% - 30px);
  overflow-y: auto;
}

.attachment-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 10px;
  padding-bottom: 8px;
  border-bottom: 1px solid #e4e7ed;
}

.attachment-title {
  font-weight: bold;
  font-size: 14px;
  color: #303133;
}

.attachment-count {
  font-size: 12px;
  color: #909399;
  background: #e4e7ed;
  padding: 2px 8px;
  border-radius: 10px;
}

.attachment-list {
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.attachment-item {
  display: flex;
  flex-direction: column;
  align-items: center;
  position: relative;
  z-index: 1;
}

.attachment-image {
  width: 100%;
  height: 140px;
  object-fit: cover;
  border-radius: 4px;
  cursor: pointer;
}

.attachment-video {
  width: 100%;
  height: 140px;
  background: #000;
  border-radius: 4px;
  overflow: hidden;
  display: flex;
  align-items: center;
  justify-content: center;
}

.video-thumb {
  width: 100%;
  height: 100%;
  object-fit: contain;
}

.attachment-voice {
  width: 100%;
  display: flex;
  flex-direction: column;
  align-items: center;
  padding: 8px;
  background: #f0f0f0;
  border-radius: 4px;
  position: relative;
  z-index: 1;
}

.audio-thumb {
  width: 100%;
  min-height: 30px;
  cursor: pointer;
  z-index: 2;
  position: relative;
  pointer-events: auto;
}

.audio-error {
  width: 100%;
  height: 80px;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  background: #fff3f0;
  border: 1px solid #ffccc7;
  border-radius: 4px;
}

.error-icon {
  font-size: 20px;
  margin-bottom: 4px;
}

.error-text {
  font-size: 12px;
  color: #ff4d4f;
}

.audio-duration {
  font-size: 11px;
  color: #909399;
  margin-top: 4px;
}

/* 维修结果样式 */
.repair-result {
  padding: 12px 0;
}

.solution-item {
  margin-bottom: 16px;
}

.solution-item label {
  display: block;
  font-size: 12px;
  color: #909399;
  margin-bottom: 8px;
}

.solution-content {
  font-size: 14px;
  color: #303133;
  line-height: 1.6;
  padding: 12px;
  background: #f8fafc;
  border-radius: 8px;
  border-left: 4px solid #67c23a;
}

.completed-time {
  display: flex;
  align-items: center;
  gap: 12px;
}

.completed-time label {
  font-size: 12px;
  color: #909399;
}

.completed-time span {
  font-size: 14px;
  color: #303133;
}

.attachment-name {
  font-size: 11px;
  color: #606266;
  margin-top: 6px;
  text-align: center;
  word-break: break-all;
}

/* 基本信息卡片 */
.info-card {
  margin-bottom: 15px !important;
}

.info-grid {
  display: grid;
  grid-template-columns: repeat(2, 1fr);
  gap: 12px;
}

.info-item {
  display: flex;
  flex-direction: column;
}

.info-item label {
  font-size: 12px;
  color: #909399;
  margin-bottom: 4px;
}

.info-item span {
  font-size: 14px;
  color: #303133;
}

.info-item .multi-line {
  white-space: pre-wrap;
  word-break: break-all;
  line-height: 1.5;
}

/* 横向时间轴样式 */
.timeline-card {
  margin-bottom: 15px !important;
  padding: 0 !important;
}

.timeline-card .el-card__body {
  padding: 15px 0 !important;
  margin: 0 !important;
}

.horizontal-timeline {
  display: flex;
  flex-wrap: nowrap;
  overflow-x: auto;
  padding: 0 15px;
  gap: 0;
  width: calc(100% + 30px);
  margin: 0 -15px;
}

.timeline-step {
  display: flex;
  flex-direction: column;
  align-items: center;
  flex: 1;
  min-width: 120px;
  position: relative;
  opacity: 0;
  animation: fadeInUp 0.5s ease forwards;
}

.timeline-step:nth-child(1) { animation-delay: 0.1s; }
.timeline-step:nth-child(2) { animation-delay: 0.2s; }
.timeline-step:nth-child(3) { animation-delay: 0.3s; }
.timeline-step:nth-child(4) { animation-delay: 0.4s; }
.timeline-step:nth-child(5) { animation-delay: 0.5s; }
.timeline-step:nth-child(6) { animation-delay: 0.6s; }

@keyframes fadeInUp {
  from {
    opacity: 0;
    transform: translateY(20px);
  }
  to {
    opacity: 1;
    transform: translateY(0);
  }
}

.step-dot {
  width: 48px;
  height: 48px;
  border-radius: 50%;
  background: #e4e7ed;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 20px;
  position: relative;
  z-index: 2;
  transition: all 0.4s cubic-bezier(0.4, 0, 0.2, 1);
}

.timeline-step.completed .step-dot {
  background: #67c23a;
  animation: pulse-green 0.6s ease;
}

@keyframes pulse-green {
  0% { box-shadow: 0 0 0 0 rgba(103, 194, 58, 0.4); }
  70% { box-shadow: 0 0 0 10px rgba(103, 194, 58, 0); }
  100% { box-shadow: 0 0 0 0 rgba(103, 194, 58, 0); }
}

.timeline-step.active .step-dot {
  background: #409eff;
  transform: scale(1.15);
  box-shadow: 0 0 16px rgba(64, 158, 255, 0.5);
  animation: active-pulse 1.5s ease-in-out infinite;
}

@keyframes active-pulse {
  0%, 100% {
    box-shadow: 0 0 16px rgba(64, 158, 255, 0.5);
  }
  50% {
    box-shadow: 0 0 24px rgba(64, 158, 255, 0.8);
  }
}

.dot-icon {
  font-size: 20px;
  transition: transform 0.3s ease;
}

.timeline-step.active .dot-icon {
  animation: icon-bounce 0.8s ease infinite;
}

@keyframes icon-bounce {
  0%, 100% { transform: translateY(0); }
  50% { transform: translateY(-3px); }
}

.step-content {
  text-align: center;
  margin-top: 12px;
  opacity: 0.7;
  transition: all 0.3s ease;
}

.timeline-step.completed .step-content,
.timeline-step.active .step-content {
  opacity: 1;
}

.step-title {
  font-size: 13px;
  font-weight: bold;
  color: #303133;
  margin-bottom: 4px;
  transition: color 0.3s ease;
}

.timeline-step.active .step-title {
  color: #409eff;
}

.step-time {
  font-size: 11px;
  color: #909399;
  margin-bottom: 4px;
}

.step-desc {
  font-size: 11px;
  color: #606266;
  line-height: 1.4;
  max-width: 120px;
  white-space: normal;
}

.step-line-wrapper {
  position: absolute;
  top: 23px;
  left: 50%;
  right: -50%;
  height: 3px;
  background: #e4e7ed;
  z-index: 1;
  overflow: hidden;
}

.step-line-progress {
  position: absolute;
  top: 0;
  left: 0;
  height: 100%;
  width: 0;
  background: #67c23a;
  transition: width 0.6s cubic-bezier(0.4, 0, 0.2, 1);
}

.timeline-step.completed .step-line-progress {
  width: 100%;
}

.timeline-step.completed .step-line-wrapper {
  background: #67c23a;
}

/* 回复记录卡片 */
.comments-card {
  margin-bottom: 0 !important;
}

.comments-list {
  padding: 8px 0;
}

.comment-item {
  padding: 12px;
  background: #fafafa;
  border-radius: 6px;
  margin-bottom: 8px;
}

.comment-item:last-child {
  margin-bottom: 0;
}

.comment-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 6px;
}

.comment-user {
  font-weight: bold;
  color: #303133;
  font-size: 13px;
}

.comment-time {
  font-size: 11px;
  color: #909399;
}

.comment-content {
  font-size: 13px;
  line-height: 1.5;
  color: #606266;
}

.el-card {
  margin-bottom: 12px !important;
}

.el-card__body {
  padding: 12px 15px !important;
}

.el-card__header {
  padding: 10px 15px !important;
}

.el-form-item {
  margin-bottom: 10px !important;
}

.el-form-item__label {
  padding-right: 8px !important;
  font-size: 13px !important;
}

.el-form-item__content {
  font-size: 13px !important;
}

.el-input {
  font-size: 13px !important;
}

.el-input__inner {
  padding: 6px 10px !important;
}

.el-textarea__inner {
  padding: 6px 10px !important;
  font-size: 13px !important;
}

/* 媒体文件展示样式 */
.media-gallery {
  display: flex;
  flex-wrap: wrap;
  gap: 12px;
}

.media-item-wrapper {
  width: calc(50% - 6px);
  display: flex;
  flex-direction: column;
  align-items: center;
}

.media-image {
  width: 100%;
  height: 120px;
  object-fit: cover;
  border-radius: 6px;
  cursor: pointer;
}

.media-video {
  width: 100%;
  height: 120px;
  position: relative;
  border-radius: 6px;
  overflow: hidden;
  background: #000;
}

.video-player {
  width: 100%;
  height: 100%;
  object-fit: cover;
}

.media-voice {
  width: 100%;
  display: flex;
  flex-direction: column;
  align-items: center;
  padding: 12px;
  background: #f5f7fa;
  border-radius: 6px;
}

.audio-player {
  width: 100%;
  max-width: 180px;
}

.voice-duration {
  margin-top: 6px;
  font-size: 12px;
  color: #909399;
}

.media-filename {
  margin-top: 6px;
  font-size: 12px;
  color: #606266;
  text-align: center;
  word-break: break-all;
  max-width: 100%;
}

/* 回复记录样式 */
.comments-list {
  padding: 8px 0;
}

.comment-item {
  padding: 12px;
  background: #fafafa;
  border-radius: 6px;
  margin-bottom: 8px;
}

.comment-item:last-child {
  margin-bottom: 0;
}

.comment-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 6px;
}

.comment-user {
  font-weight: bold;
  color: #303133;
  font-size: 13px;
}

.comment-time {
  font-size: 11px;
  color: #909399;
}

.comment-content {
  font-size: 13px;
  line-height: 1.5;
  color: #606266;
}

.el-dialog__header {
  background-color: #f5f7fa;
  border-bottom: 1px solid #e4e7ed;
}

.el-dialog__title {
  font-size: 18px;
  font-weight: bold;
}

/* 卡片样式 */
.el-card {
  margin-bottom: 20px;
}

.el-card__header {
  background-color: #fafafa;
  border-bottom: 1px solid #ebeef5;
}

/* 图片预览弹窗样式 - 调整为手机屏幕大小 */
.el-image-viewer {
  z-index: 9999;
}

.el-image-viewer .el-image-viewer__wrapper {
  max-width: 414px;
  max-height: 896px;
  margin: auto;
  background: #000;
  border-radius: 12px;
  overflow: hidden;
  box-shadow: 0 20px 60px rgba(0, 0, 0, 0.5);
}

.el-image-viewer .el-image-viewer__img {
  max-width: 100%;
  max-height: calc(100vh - 100px);
  object-fit: contain;
}

.el-image-viewer__actions {
  bottom: 20px !important;
}

.el-image-viewer__actions button {
  width: 44px;
  height: 44px;
  border-radius: 50%;
  background: rgba(0, 0, 0, 0.6);
  display: flex;
  align-items: center;
  justify-content: center;
}

/* 维修结果附件样式 */
.repair-attachments {
  margin-top: 16px;
  padding-top: 16px;
  border-top: 1px solid #e4e7ed;
}

.repair-attachments label {
  display: block;
  font-size: 12px;
  color: #909399;
  margin-bottom: 10px;
}

.attachments-grid {
  display: flex;
  flex-wrap: wrap;
  gap: 12px;
}

.attachment-item-wrapper {
  width: calc(33.33% - 8px);
  display: flex;
  flex-direction: column;
  align-items: center;
}

.attachment-image-small {
  width: 100%;
  height: 100px;
  object-fit: cover;
  border-radius: 6px;
  cursor: pointer;
}

.attachment-video-small {
  width: 100%;
  height: 100px;
  background: #000;
  border-radius: 6px;
  overflow: hidden;
  display: flex;
  align-items: center;
  justify-content: center;
  position: relative;
}

.video-thumb-small {
  width: 100%;
  height: 100%;
  object-fit: contain;
}

.video-overlay-small {
  position: absolute;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  display: flex;
  align-items: center;
  justify-content: center;
  background: rgba(0, 0, 0, 0.3);
  opacity: 0;
  transition: opacity 0.3s;
  cursor: pointer;
}

.attachment-video-small:hover .video-overlay-small {
  opacity: 1;
}

.play-icon-small {
  width: 32px;
  height: 32px;
  background: rgba(255, 255, 255, 0.9);
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  color: #409eff;
  font-size: 14px;
  margin-left: 4px;
}

.attachment-voice-small {
  width: 100%;
  display: flex;
  flex-direction: column;
  align-items: center;
  padding: 8px;
  background: #f0f0f0;
  border-radius: 6px;
}

.audio-thumb-small {
  width: 100%;
  min-height: 30px;
  cursor: pointer;
}

.attachment-name-small {
  font-size: 11px;
  color: #606266;
  margin-top: 4px;
  text-align: center;
  word-break: break-all;
}

/* 响应式设计 */
@media screen and (max-width: 768px) {
  .el-dialog {
    width: 95% !important;
    margin: 20px auto !important;
  }
  
  .el-table {
    font-size: 12px;
  }
  
  .el-table-column {
    width: auto !important;
  }
  
  .el-image-viewer .el-image-viewer__wrapper {
    max-width: 95vw;
    max-height: 90vh;
    border-radius: 8px;
  }
}
</style>
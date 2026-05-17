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
        <el-table-column label="操作" width="180">
          <template #default="{ row }">
            <el-button type="primary" size="small" @click="assignWorker(row)" :disabled="!canAssign(row.status)">
              派单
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
    
    <!-- 工单详情对话框 -->
    <el-dialog
      v-model="detailDialogVisible"
      title="工单详情"
      width="800px"
      destroy-on-close
      :close-on-click-modal="false"
    >
      <div v-loading="loadingDetail">
        <!-- 工单基本信息 -->
        <el-card shadow="hover" style="margin-bottom: 20px;">
          <template #header>
            <div class="card-header">
              <span>基本信息</span>
            </div>
          </template>
          <el-form :model="ticketDetail" label-width="100px">
            <el-form-item label="工单编号">
              <el-input v-model="ticketDetail.feedback_no" readonly />
            </el-form-item>
            <el-form-item label="工单标题">
              <el-input v-model="ticketDetail.title" readonly />
            </el-form-item>
            <el-form-item label="报修类型">
              <el-input v-model="ticketDetail.type_display" readonly />
            </el-form-item>
            <el-form-item label="详细位置">
          <el-input v-model="ticketDetail.location_display" readonly type="textarea" :rows="2" />
        </el-form-item>
        <el-form-item label="问题描述">
          <el-input v-model="ticketDetail.description" readonly type="textarea" :rows="3" />
        </el-form-item>
            <el-form-item label="联系电话">
              <el-input v-model="ticketDetail.contact_phone" readonly />
            </el-form-item>
            <el-form-item label="优先级">
              <el-tag :type="getPriorityType(ticketDetail.priority)">{{ getPriorityText(ticketDetail.priority) }}</el-tag>
            </el-form-item>
            <el-form-item label="状态">
              <el-tag :type="getStatusType(ticketDetail.status)">{{ ticketDetail.status_display }}</el-tag>
            </el-form-item>
            <el-form-item label="创建时间">
              <el-input v-model="ticketDetail.created_at_display" readonly />
            </el-form-item>
          </el-form>
        </el-card>
        
        <!-- 处理时间轴 -->
        <el-card shadow="hover">
          <template #header>
            <div class="card-header">
              <span>处理流程</span>
            </div>
          </template>
          <div class="timeline-container">
            <el-timeline>
              <el-timeline-item
                v-for="(item, index) in timelineData"
                :key="index"
                :timestamp="formatTime(item.timestamp)"
                :type="getTimelineType(item.status, ticketDetail.status)"
                :icon="getTimelineIcon(item.status, ticketDetail.status)"
              >
                <div class="timeline-content">
                  <h4 class="timeline-title">{{ item.title }}</h4>
                  <p class="timeline-description">{{ item.description }}</p>
                  <p v-if="item.operator" class="timeline-operator">处理人：{{ item.operator }}</p>
                </div>
              </el-timeline-item>
            </el-timeline>
            <div v-if="timelineData.length === 0" class="empty-timeline">
              <el-empty description="暂无处理记录" />
            </div>
          </div>
        </el-card>
      </div>
      <template #footer>
        <span class="dialog-footer">
          <el-button @click="detailDialogVisible = false">关闭</el-button>
        </span>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { Search } from '@element-plus/icons-vue'
import { ElMessage } from 'element-plus'
import { api } from '../utils/api'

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

const viewTicket = async (id) => {
  try {
    loadingDetail.value = true
    detailDialogVisible.value = true
    
    // 获取工单详情
    const ticket = tickets.value.find(t => t.id === id)
    if (ticket) {
      ticketDetail.value = ticket
    }
    
    // 获取时间轴数据
    const timelineResponse = await api.manager.getFeedbackTimeline(id)
    timelineData.value = timelineResponse.timeline || []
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

onMounted(() => {
  fetchTickets()
  fetchWorkers()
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

/* 工单详情弹窗样式 */
.el-dialog {
  border-radius: 8px;
  overflow: hidden;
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
}
</style>
<template>
  <div class="audit-log">
    <el-card shadow="hover" style="margin-bottom: 20px;">
      <template #header>
        <div class="card-header">
          <span>操作日志</span>
        </div>
      </template>
      <el-form :model="searchForm" :inline="true" class="mb-4">
        <el-form-item label="操作类型">
          <el-select v-model="searchForm.action" placeholder="请选择操作类型">
            <el-option label="全部" value="" />
            <el-option
              v-for="action in actions"
              :key="action.value"
              :label="action.label"
              :value="action.value"
            />
          </el-select>
        </el-form-item>
        <el-form-item label="资源类型">
          <el-select v-model="searchForm.resource_type" placeholder="请选择资源类型">
            <el-option label="全部" value="" />
            <el-option label="角色" value="role" />
            <el-option label="用户" value="user" />
            <el-option label="端口" value="port" />
          </el-select>
        </el-form-item>
        <el-form-item label="操作人">
          <el-input v-model="searchForm.username" placeholder="请输入操作人" />
        </el-form-item>
        <el-form-item>
          <el-button type="primary" @click="search">
            <el-icon><Search /></el-icon> 搜索
          </el-button>
          <el-button @click="reset">重置</el-button>
        </el-form-item>
      </el-form>
      <el-table :data="logs" style="width: 100%" v-loading="loading">
        <el-table-column prop="id" label="ID" width="80" />
        <el-table-column prop="username" label="操作人" width="120" />
        <el-table-column prop="action" label="操作类型" width="120">
          <template #default="{ row }">
            <el-tag :type="getActionType(row.action)">{{ getActionName(row.action) }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="resource_type" label="资源类型" width="100" />
        <el-table-column prop="resource_name" label="资源名称" />
        <el-table-column label="操作时间" width="180">
          <template #default="{ row }">
            {{ formatDateTime(row.created_at) }}
          </template>
        </el-table-column>
        <el-table-column label="操作" width="100">
          <template #default="{ row }">
            <el-button type="primary" size="small" @click="viewLogDetail(row)">
              详情
            </el-button>
          </template>
        </el-table-column>
      </el-table>
      <div class="pagination" style="margin-top: 20px;">
        <el-pagination
          v-model:current-page="currentPage"
          v-model:page-size="pageSize"
          :page-sizes="[10, 20, 50, 100]"
          layout="total, sizes, prev, pager, next, jumper"
          :total="total"
          @size-change="handleSizeChange"
          @current-change="handleCurrentChange"
        />
      </div>
    </el-card>
    <!-- 日志详情对话框 -->
    <el-dialog
      v-model="detailDialogVisible"
      title="操作日志详情"
      width="800px"
    >
      <el-descriptions :column="2" border>
        <el-descriptions-item label="操作人">{{ currentLog.username }}</el-descriptions-item>
        <el-descriptions-item label="操作类型">{{ getActionName(currentLog.action) }}</el-descriptions-item>
        <el-descriptions-item label="资源类型">{{ getResourceTypeName(currentLog.resource_type) }}</el-descriptions-item>
        <el-descriptions-item label="资源名称">{{ currentLog.resource_name }}</el-descriptions-item>
        <el-descriptions-item label="操作时间">{{ formatDateTime(currentLog.created_at) }}</el-descriptions-item>
        <el-descriptions-item label="IP地址">{{ currentLog.ip_address || '-' }}</el-descriptions-item>
        <el-descriptions-item label="用户代理" :span="2">{{ currentLog.user_agent || '-' }}</el-descriptions-item>
        <template v-if="currentLog.log_type === 'port_switch'">
          <el-descriptions-item label="切换状态" :span="2">
            <el-tag :type="currentLog.new_value?.success ? 'success' : 'danger'">
              {{ currentLog.new_value?.success ? '切换成功' : '切换失败' }}
            </el-tag>
            <span v-if="currentLog.new_value?.error_message" style="margin-left: 10px; color: #f56c6c;">
              {{ currentLog.new_value.error_message }}
            </span>
          </el-descriptions-item>
          <el-descriptions-item label="设备信息" :span="2">
            <pre style="white-space: pre-wrap; word-wrap: break-word; background-color: #f5f7fa; padding: 10px; border-radius: 4px;">{{ formatValue(currentLog.device_info) }}</pre>
          </el-descriptions-item>
        </template>
      </el-descriptions>
      <div v-if="currentLog.old_value || currentLog.new_value" style="margin-top: 20px;">
        <el-divider content-position="left">变更内容</el-divider>
        <el-tabs>
          <el-tab-pane label="变更前">
            <pre>{{ formatValue(currentLog.old_value) }}</pre>
          </el-tab-pane>
          <el-tab-pane label="变更后">
            <pre>{{ formatValue(currentLog.new_value) }}</pre>
          </el-tab-pane>
        </el-tabs>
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
  action: '',
  resource_type: '',
  username: ''
})

const logs = ref([])
const actions = ref([])
const loading = ref(false)
const currentPage = ref(1)
const pageSize = ref(10)
const total = ref(0)

const detailDialogVisible = ref(false)
const currentLog = ref({})

// 格式化日期时间（转换为北京时间）
const formatDateTime = (timeString) => {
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

const getActionType = (action) => {
  switch (action) {
    case 'CREATE':
      return 'success'
    case 'UPDATE':
      return 'warning'
    case 'DELETE':
      return 'danger'
    case 'PORT_SWITCH':
      return 'primary'
    default:
      return 'info'
  }
}

const getActionName = (action) => {
  if (!action) return ''
  const actionMap = {
    'CREATE': '创建',
    'UPDATE': '更新',
    'DELETE': '删除',
    'ASSIGN_ROLE': '分配角色',
    'CHANGE_ROLE': '变更角色',
    'LOGIN': '登录',
    'LOGOUT': '退出',
    'ACCESS': '访问',
    'PORT_SWITCH': '端口切换'
  }
  return actionMap[action] || action.replace(/_/g, ' ').replace(/\b\w/g, char => char.toUpperCase())
}

const getResourceTypeName = (resourceType) => {
  if (!resourceType) return '-'
  const typeMap = {
    'role': '角色',
    'user': '用户',
    'port': '端口',
    'menu': '菜单',
    'permission': '权限',
    'system': '系统'
  }
  return typeMap[resourceType] || resourceType
}

const formatValue = (value) => {
  if (!value) return '无'
  return JSON.stringify(value, null, 2)
}

const fetchLogs = async () => {
  try {
    loading.value = true
    const skip = (currentPage.value - 1) * pageSize.value
    const response = await api.auditLogs.getAuditLogs(
      searchForm.value.action,
      searchForm.value.resource_type,
      searchForm.value.username,
      undefined,
      undefined,
      skip,
      pageSize.value
    )
    logs.value = response.list
    total.value = response.total || 0
  } catch (error) {
    console.error('获取操作日志失败:', error)
    ElMessage.error('获取数据失败')
  } finally {
    loading.value = false
  }
}

const fetchActions = async () => {
  try {
    const response = await api.auditLogs.getActions()
    actions.value = response
  } catch (error) {
    console.error('获取操作类型列表失败:', error)
    ElMessage.error('获取操作类型失败')
  }
}

const search = () => {
  currentPage.value = 1
  fetchLogs()
}

const reset = () => {
  searchForm.value = {
    action: '',
    resource_type: '',
    username: ''
  }
  currentPage.value = 1
  fetchLogs()
}

const viewLogDetail = (log) => {
  currentLog.value = log
  detailDialogVisible.value = true
}

const handleSizeChange = (size) => {
  pageSize.value = size
  fetchLogs()
}

const handleCurrentChange = (current) => {
  currentPage.value = current
  fetchLogs()
}

onMounted(() => {
  fetchLogs()
  fetchActions()
})
</script>

<style scoped>
.audit-log {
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

pre {
  white-space: pre-wrap;
  word-wrap: break-word;
  background-color: #f5f7fa;
  padding: 10px;
  border-radius: 4px;
  font-family: Consolas, Monaco, 'Andale Mono', monospace;
  font-size: 14px;
  line-height: 1.5;
}
</style>
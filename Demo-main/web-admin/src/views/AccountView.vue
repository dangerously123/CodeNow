<template>
  <div class="account">
    <el-card shadow="hover" style="margin-bottom: 20px;">
      <template #header>
        <div class="card-header">
          <span>账号管理</span>
          <div style="display: flex; gap: 10px;">
            <el-button type="primary" @click="addAccount">
              <el-icon><plus /></el-icon> 添加账号
            </el-button>
            <el-button type="success" @click="importDialogVisible = true">
              <el-icon><Upload /></el-icon> 导入白名单
            </el-button>
          </div>
        </div>
      </template>
      <el-form :model="searchForm" :inline="true" class="mb-4">
        <el-form-item label="用户名">
          <el-input v-model="searchForm.username" placeholder="请输入用户名" />
        </el-form-item>
        <el-form-item label="角色">
          <el-select v-model="searchForm.role" placeholder="请选择角色">
            <el-option label="全部" value="" />
            <el-option label="管理员" value="admin" />
            <el-option label="工作人员（维修）" value="staff_maintenance" />
            <el-option label="工作人员（场馆）" value="staff_venue" />
            <el-option label="工作人员（餐厅）" value="staff_restaurant" />
            <el-option label="普通用户" value="resident" />
          </el-select>
        </el-form-item>
        <el-form-item>
          <el-button type="primary" @click="search">
            <el-icon><Search /></el-icon> 搜索
          </el-button>
        </el-form-item>
      </el-form>
      <el-table :data="accounts" style="width: 100%" v-loading="loading">
        <el-table-column prop="id" label="ID" width="80" />
        <el-table-column prop="nickname" label="用户名" />
        <el-table-column prop="phone" label="联系电话" />
        <el-table-column label="状态" width="100">
          <template #default="{ row }">
            <el-tag :type="getStatusType(row.status)">{{ getStatusText(row.status) }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="role" label="角色" width="130">
          <template #default="{ row }">
            <el-tag :type="getRoleType(row.role)">{{ getRoleName(row.role) }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column label="白名单" width="100">
          <template #default="{ row }">
            <el-tag :type="row.isWhitelist ? 'success' : 'warning'">
              {{ row.isWhitelist ? '已加入' : '未加入' }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column label="创建时间" width="180">
          <template #default="{ row }">
            {{ formatDateTime(row.createdAt) }}
          </template>
        </el-table-column>
        <el-table-column label="操作" width="320">
          <template #default="{ row }">
            <el-button type="primary" size="small" @click="editAccount(row)">
              编辑
            </el-button>
            <el-button type="success" size="small" @click="authorizeAccount(row)">
              授权
            </el-button>
            <el-button 
              :type="row.isWhitelist ? 'warning' : 'info'" 
              size="small" 
              @click="toggleWhitelist(row)"
              :disabled="row.role === 'admin'"
            >
              {{ row.isWhitelist ? '移出白名单' : '加入白名单' }}
            </el-button>
            <el-button type="danger" size="small" @click="deleteAccount(row.id)" :disabled="row.role === 'admin'">
              删除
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
    <!-- 添加/编辑账号对话框 -->
    <el-dialog
      v-model="accountDialogVisible"
      :title="isEdit ? '编辑账号' : '添加账号'"
      width="500px"
    >
      <el-form :model="accountForm" label-width="100px">
        <el-form-item label="用户名" required>
          <el-input v-model="accountForm.username" placeholder="请输入用户名" :disabled="isEdit" />
        </el-form-item>
        <el-form-item label="姓名" required>
          <el-input v-model="accountForm.name" placeholder="请输入姓名" />
        </el-form-item>
        <el-form-item label="密码" :required="!isEdit">
          <el-input
            v-model="accountForm.password"
            type="password"
            placeholder="请输入密码"
          />
        </el-form-item>
        <el-form-item label="角色" required>
          <el-select v-model="accountForm.role" placeholder="请选择角色">
            <el-option label="管理员" value="admin" />
            <el-option label="工作人员（维修）" value="staff_maintenance" />
            <el-option label="工作人员（场馆）" value="staff_venue" />
            <el-option label="工作人员（餐厅）" value="staff_restaurant" />
            <el-option label="普通用户" value="resident" />
          </el-select>
        </el-form-item>
      </el-form>
      <template #footer>
        <span class="dialog-footer">
          <el-button @click="accountDialogVisible = false">取消</el-button>
          <el-button type="primary" @click="confirmAccount" :loading="submitting">确定</el-button>
        </span>
      </template>
    </el-dialog>
    <!-- 账号授权对话框 -->
    <el-dialog
      v-model="authorizeDialogVisible"
      title="账号授权"
      width="800px"
    >
      <el-form :model="authorizeForm" label-width="100px">
        <el-form-item label="用户信息">
          <el-descriptions :column="2">
            <el-descriptions-item label="用户名">{{ authorizeForm.username }}</el-descriptions-item>
            <el-descriptions-item label="姓名">{{ authorizeForm.name }}</el-descriptions-item>
            <el-descriptions-item label="角色">{{ getRoleName(authorizeForm.role) }}</el-descriptions-item>
            <el-descriptions-item label="创建时间">{{ authorizeForm.createdAt }}</el-descriptions-item>
          </el-descriptions>
        </el-form-item>
        <el-form-item label="权限配置">
          <el-checkbox-group v-model="authorizeForm.permissions">
            <el-checkbox
              v-for="perm in permissions"
              :key="perm.value"
              :label="perm.value"
            >
              {{ perm.label }}
            </el-checkbox>
          </el-checkbox-group>
        </el-form-item>
        <el-form-item label="权限模板">
          <el-select v-model="selectedTemplate" placeholder="选择权限模板">
            <el-option label="无" value="" />
            <el-option label="管理员" value="admin" />
            <el-option label="工作人员" value="staff" />
            <el-option label="普通用户" value="resident" />
          </el-select>
          <el-button type="primary" size="small" @click="applyTemplate" style="margin-left: 10px;">
            应用模板
          </el-button>
        </el-form-item>
      </el-form>
      <template #footer>
        <span class="dialog-footer">
          <el-button @click="authorizeDialogVisible = false">取消</el-button>
          <el-button type="primary" @click="confirmAuthorize" :loading="submitting">确定</el-button>
        </span>
      </template>
    </el-dialog>
    
    <!-- 批量导入白名单弹窗 -->
    <el-dialog
      v-model="importDialogVisible"
      title="批量导入白名单"
      width="600px"
    >
      <div class="import-container">
        <div class="template-section" style="margin-bottom: 20px;">
          <el-button type="primary" @click="downloadTemplate">
            <el-icon><Download /></el-icon> 下载导入模板
          </el-button>
          <p style="color: #999; font-size: 14px; margin-top: 10px;">
            请按照模板格式填写手机号后上传
          </p>
        </div>
        
        <div class="upload-section">
          <el-upload
            class="upload-demo"
            drag
            action="/api/v1/permission/whitelist/import"
            :headers="uploadHeaders"
            :before-upload="beforeUpload"
            :on-success="onImportSuccess"
            :on-error="onImportError"
            :auto-upload="false"
            ref="uploadRef"
          >
            <el-icon class="el-icon--upload">
              <Upload />
            </el-icon>
            <div class="el-upload__text">
              将文件拖到此处，或<em>点击上传</em>
            </div>
            <div class="el-upload__tip">仅支持 .xlsx 和 .xls 格式文件</div>
          </el-upload>
        </div>
        
        <div v-if="importResult" class="result-section" style="margin-top: 20px;">
          <el-divider>导入结果</el-divider>
          <div class="result-stats">
            <el-tag type="success" style="margin-right: 10px;">成功: {{ importResult.success_count }} 条</el-tag>
            <el-tag type="danger">失败: {{ importResult.failed_count }} 条</el-tag>
          </div>
          
          <div v-if="importResult.failed_records && importResult.failed_records.length > 0" style="margin-top: 15px;">
            <p style="font-weight: 500; margin-bottom: 10px;">失败记录：</p>
            <el-table :data="importResult.failed_records" size="small">
              <el-table-column prop="row" label="行号" width="80" />
              <el-table-column prop="value" label="手机号" width="120" />
              <el-table-column prop="reason" label="原因" />
            </el-table>
          </div>
        </div>
      </div>
      
      <template #footer>
        <el-button @click="importDialogVisible = false">关闭</el-button>
        <el-button type="primary" @click="handleImport" :loading="importing">开始导入</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { Plus, Search, Upload, Download } from '@element-plus/icons-vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { api } from '../utils/api'

const searchForm = ref({
  username: '',
  role: ''
})

const accounts = ref([])
const loading = ref(false)
const submitting = ref(false)
const currentPage = ref(1)
const pageSize = ref(10)
const total = ref(0)

// 白名单记录映射 { user_id: { id, user_id, phone, ... } }
const whitelistMap = ref(new Map())

// 上传文件时使用的token
const uploadHeaders = ref({
  Authorization: `Bearer ${localStorage.getItem('token') || ''}`
})

const accountDialogVisible = ref(false)
const isEdit = ref(false)
const accountForm = ref({
  id: '',
  username: '',
  name: '',
  password: '',
  role: ''
})

// 授权相关
const authorizeDialogVisible = ref(false)
const permissions = ref([])
const selectedTemplate = ref('')
const authorizeForm = ref({
  id: '',
  username: '',
  name: '',
  role: '',
  createdAt: '',
  permissions: []
})

// 导入相关
const importDialogVisible = ref(false)
const importResult = ref(null)
const importing = ref(false)
const uploadRef = ref(null)

const getRoleType = (role) => {
  switch (role) {
    case 'admin':
      return 'danger'
    case 'staff':
    case 'staff_maintenance':
    case 'staff_venue':
    case 'staff_restaurant':
      return 'primary'
    case 'resident':
      return 'success'
    default:
      return ''
  }
}

const getRoleName = (role) => {
  switch (role) {
    case 'admin':
      return '管理员'
    case 'staff':
      return '工作人员'
    case 'staff_maintenance':
      return '工作人员（维修）'
    case 'staff_venue':
      return '工作人员（场馆）'
    case 'staff_restaurant':
      return '工作人员（餐厅）'
    case 'resident':
      return '普通用户'
    default:
      return role
  }
}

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

const getStatusType = (status) => {
  switch (status) {
    case 'active':
      return 'success'
    case 'inactive':
    case 'disabled':
      return 'warning'
    case 'locked':
      return 'danger'
    default:
      return ''
  }
}

const getStatusText = (status) => {
  switch (status) {
    case 'active':
      return '正常'
    case 'inactive':
    case 'disabled':
      return '禁用'
    case 'locked':
      return '锁定'
    default:
      return status
  }
}

// 获取白名单列表
const fetchWhitelist = async () => {
  try {
    const response = await api.whitelist.getWhitelist()
    console.log('白名单响应:', response)
    const whitelistData = response.data || response
    const items = whitelistData.items || (Array.isArray(whitelistData) ? whitelistData : [])
    console.log('白名单items:', items)
    
    const map = new Map()
    items.forEach(item => {
      const userId = parseInt(item.user_id)
      console.log('添加白名单用户:', item.user_id, '转为数字:', userId)
      map.set(userId, item)
    })
    whitelistMap.value = map
    console.log('白名单Map大小:', whitelistMap.value.size)
  } catch (error) {
    console.error('获取白名单列表失败:', error)
  }
}

const fetchUsers = async () => {
  try {
    loading.value = true
    // 先获取白名单列表
    await fetchWhitelist()
    
    const skip = (currentPage.value - 1) * pageSize.value
    const response = await api.users.getUsers(searchForm.value.username, searchForm.value.role || undefined, skip, pageSize.value)
    const userList = response.list || []
    console.log('用户列表:', userList)
    
    // 为每个用户添加白名单状态
    accounts.value = userList.map(user => {
      const userId = parseInt(user.id)
      const isInWhitelist = whitelistMap.value.has(userId)
      console.log('用户ID:', user.id, '转为数字:', userId, '是否在白名单:', isInWhitelist)
      return {
        ...user,
        isWhitelist: isInWhitelist
      }
    })
    total.value = response.total || 0
  } catch (error) {
    console.error('获取用户列表失败:', error)
    ElMessage.error('获取数据失败')
  } finally {
    loading.value = false
  }
}

// 切换白名单状态
const toggleWhitelist = async (row) => {
  const action = row.isWhitelist ? '移出' : '加入'
  const confirmText = row.isWhitelist ? '确定要将该用户移出白名单吗？' : '确定要将该用户加入白名单吗？'
  
  try {
    await ElMessageBox.confirm(confirmText, '确认操作', {
      confirmButtonText: '确定',
      cancelButtonText: '取消',
      type: row.isWhitelist ? 'warning' : 'info'
    })
    
    if (row.isWhitelist) {
      // 移出白名单
      const whitelistEntry = whitelistMap.value.get(row.id)
      if (whitelistEntry) {
        await api.whitelist.deleteWhitelist(whitelistEntry.id)
        whitelistMap.value.delete(row.id)
        ElMessage.success('移出白名单成功')
      } else {
        ElMessage.warning('白名单记录不存在')
      }
    } else {
      // 加入白名单
      const response = await api.whitelist.addWhitelist({ user_id: row.id, phone: row.phone })
      if (response.code === 201 || response.code === 200) {
        whitelistMap.value.set(row.id, { id: response.data?.id || row.id, user_id: row.id, phone: row.phone })
        ElMessage.success('加入白名单成功')
      } else {
        ElMessage.error('加入白名单失败')
      }
    }
    
    // 更新用户列表中的白名单状态
    const account = accounts.value.find(a => a.id === row.id)
    if (account) {
      account.isWhitelist = !account.isWhitelist
    }
  } catch (error) {
    if (error !== 'cancel') {
      console.error(`${action}白名单失败:`, error)
      ElMessage.error(`${action}白名单失败`)
    }
  }
}

const search = () => {
  currentPage.value = 1
  fetchUsers()
}

const addAccount = () => {
  isEdit.value = false
  accountForm.value = {
    id: '',
    username: '',
    name: '',
    password: '',
    role: 'resident'
  }
  accountDialogVisible.value = true
}

const editAccount = (account) => {
  isEdit.value = true
  accountForm.value = {
    ...account,
    password: ''
  }
  accountDialogVisible.value = true
}

const confirmAccount = async () => {
  // 表单验证
  if (!accountForm.value.username) {
    ElMessage.warning('请输入用户名')
    return
  }
  if (!accountForm.value.name) {
    ElMessage.warning('请输入姓名')
    return
  }
  if (!isEdit.value && !accountForm.value.password) {
    ElMessage.warning('请输入密码')
    return
  }
  if (!accountForm.value.role) {
    ElMessage.warning('请选择角色')
    return
  }
  
  try {
    submitting.value = true
    const userData = {
      username: accountForm.value.username,
      nickname: accountForm.value.name,
      role: accountForm.value.role,
      password: accountForm.value.password
    }
    
    if (isEdit.value) {
      // 更新用户
      await api.users.updateUser(accountForm.value.id, userData)
      ElMessage.success('编辑成功')
    } else {
      // 创建用户
      await api.users.createUser(userData)
      ElMessage.success('添加成功')
    }
    
    accountDialogVisible.value = false
    fetchUsers() // 重新获取用户列表
  } catch (error) {
    console.error(isEdit.value ? '编辑用户失败:' : '添加用户失败:', error)
    ElMessage.error(isEdit.value ? '编辑失败' : '添加失败')
  } finally {
    submitting.value = false
  }
}

const deleteAccount = async (id) => {
  try {
    await ElMessageBox.confirm('确定要删除这个账号吗？', '警告', {
      confirmButtonText: '确定',
      cancelButtonText: '取消',
      type: 'warning'
    })
    
    await api.users.deleteUser(id)
    ElMessage.success('删除成功')
    fetchUsers() // 重新获取用户列表
  } catch (error) {
    if (error !== 'cancel') {
      console.error('删除用户失败:', error)
      ElMessage.error('删除失败')
    }
  }
}

const handleSizeChange = (size) => {
  pageSize.value = size
  fetchUsers()
}

const handleCurrentChange = (current) => {
  currentPage.value = current
  fetchUsers()
}

// 获取权限列表
const fetchPermissions = async () => {
  try {
    const response = await api.roles.getPermissions()
    // 为每个权限添加中文标签
    permissions.value = response.map(perm => {
      const permissionLabels = {
        'system_manage': '系统管理',
        'user_manage': '用户管理',
        'role_manage': '角色管理',
        'ticket_view': '工单查看',
        'ticket_assign': '工单派单',
        'ticket_approve': '工单审批',
        'ticket_complete': '工单完成',
        'announcement_manage': '公告管理',
        'statistics_view': '统计查看'
      }
      return {
        ...perm,
        label: permissionLabels[perm.value] || perm.value
      }
    })
  } catch (error) {
    console.error('获取权限列表失败:', error)
    ElMessage.error('获取权限列表失败')
  }
}

// 打开授权对话框
const authorizeAccount = (account) => {
  authorizeForm.value = {
    id: account.id,
    username: account.username,
    name: account.name,
    role: account.role,
    createdAt: account.createdAt,
    permissions: account.permissions || []
  }
  selectedTemplate.value = ''
  authorizeDialogVisible.value = true
}

// 应用权限模板
const applyTemplate = () => {
  const templatePermissions = {
    'admin': ['system_manage', 'user_manage', 'role_manage', 'ticket_view', 'ticket_assign', 'ticket_approve', 'ticket_complete', 'announcement_manage', 'statistics_view'],
    'staff': ['ticket_view', 'ticket_complete'],
    'staff_maintenance': ['ticket_view', 'ticket_complete'],
    'staff_venue': ['ticket_view', 'ticket_complete'],
    'staff_restaurant': ['ticket_view', 'ticket_complete'],
    'resident': ['ticket_view']
  }
  
  if (selectedTemplate.value) {
    authorizeForm.value.permissions = templatePermissions[selectedTemplate.value] || []
  }
}

// 确认授权
const confirmAuthorize = async () => {
  try {
    submitting.value = true
    // 实际项目中需要调用后端API更新用户权限
    // 这里我们假设用户权限存储在用户对象中
    const userData = {
      permissions: authorizeForm.value.permissions
    }
    
    await api.users.updateUser(authorizeForm.value.id, userData)
    ElMessage.success('授权成功')
    authorizeDialogVisible.value = false
    fetchUsers() // 重新获取用户列表
  } catch (error) {
    console.error('授权失败:', error)
    ElMessage.error('授权失败')
  } finally {
    submitting.value = false
  }
}

// 下载导入模板
const downloadTemplate = () => {
  window.open(api.whitelist.downloadTemplate(), '_blank')
}

// 上传前验证
const beforeUpload = (file) => {
  const extension = file.name.split('.').pop().toLowerCase()
  if (!['xlsx', 'xls'].includes(extension)) {
    ElMessage.error('仅支持Excel文件(.xlsx, .xls)')
    return false
  }
  return true
}

// 开始导入
const handleImport = () => {
  if (uploadRef.value) {
    importing.value = true
    uploadRef.value.submit()
  }
}

// 导入成功
const onImportSuccess = (response) => {
  importing.value = false
  importResult.value = response.data
  fetchUsers()
  fetchWhitelist()
  ElMessage.success(`导入完成：成功${response.data.success_count}条`)
}

// 导入失败
const onImportError = (error) => {
  importing.value = false
  ElMessage.error('导入失败：' + error.message)
}

onMounted(() => {
  fetchUsers()
  fetchPermissions()
})
</script>

<style scoped>
.account {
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
</style>
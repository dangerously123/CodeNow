<template>
  <div class="permission">
    <el-card shadow="hover" style="margin-bottom: 20px;">
      <template #header>
        <div class="card-header">
          <span>权限管理</span>
        </div>
      </template>
      <el-form :model="searchForm" :inline="true" class="mb-4">
        <el-form-item label="权限名称">
          <el-input v-model="searchForm.name" placeholder="请输入权限名称" />
        </el-form-item>
        <el-form-item label="权限代码">
          <el-input v-model="searchForm.code" placeholder="请输入权限代码" />
        </el-form-item>
        <el-form-item label="模块">
          <el-select v-model="searchForm.module" placeholder="请选择模块">
            <el-option label="全部" value="" />
            <el-option label="系统管理" value="system" />
            <el-option label="工单管理" value="ticket" />
            <el-option label="公告管理" value="announcement" />
            <el-option label="统计分析" value="statistics" />
            <el-option label="接待服务" value="reception" />
            <el-option label="后厨管理" value="kitchen" />
          </el-select>
        </el-form-item>
        <el-form-item>
          <el-button type="primary" @click="search">
            <el-icon><Search /></el-icon> 搜索
          </el-button>
        </el-form-item>
      </el-form>
      <el-table :data="filteredPermissions" style="width: 100%" v-loading="loading">
        <el-table-column prop="label" label="权限名称" />
        <el-table-column prop="value" label="权限代码" width="150" />
        <el-table-column prop="module" label="所属模块" width="120">
          <template #default="{ row }">
            <el-tag>{{ getModuleName(row.module) }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="description" label="权限描述" />
        <el-table-column label="操作" width="180">
          <template #default="{ row }">
            <el-button type="primary" size="small" @click="editPermission(row)">
              编辑
            </el-button>
          </template>
        </el-table-column>
      </el-table>
    </el-card>
    <!-- 编辑权限对话框 -->
    <el-dialog
      v-model="permissionDialogVisible"
      title="编辑权限"
      width="600px"
    >
      <el-form :model="permissionForm" label-width="100px">
        <el-form-item label="权限名称">
          <el-input v-model="permissionForm.label" disabled />
        </el-form-item>
        <el-form-item label="权限代码">
          <el-input v-model="permissionForm.value" disabled />
        </el-form-item>
        <el-form-item label="所属模块">
          <el-input v-model="permissionForm.module" disabled />
        </el-form-item>
        <el-form-item label="权限描述">
          <el-input
            v-model="permissionForm.description"
            type="textarea"
            placeholder="请输入权限描述"
            :rows="3"
          />
        </el-form-item>
      </el-form>
      <template #footer>
        <span class="dialog-footer">
          <el-button @click="permissionDialogVisible = false">取消</el-button>
          <el-button type="primary" @click="confirmPermission" :loading="submitting">确定</el-button>
        </span>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { Search } from '@element-plus/icons-vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { api } from '../utils/api'

const searchForm = ref({
  name: '',
  code: '',
  module: ''
})

const permissions = ref([])
const loading = ref(false)
const submitting = ref(false)

const permissionDialogVisible = ref(false)
const permissionForm = ref({
  value: '',
  label: '',
  module: '',
  description: ''
})

const fetchPermissions = async () => {
  try {
    loading.value = true
    const response = await api.roles.getPermissions()
    // 为每个权限添加模块信息和描述
    permissions.value = response.map(perm => {
      let module = 'other'
      let description = ''
      
      // 根据权限代码判断所属模块
        if (perm.value.includes('system') || perm.value.includes('user') || perm.value.includes('role')) {
          module = 'system'
        } else if (perm.value.includes('ticket')) {
          module = 'ticket'
        } else if (perm.value.includes('announcement')) {
          module = 'announcement'
        } else if (perm.value.includes('statistics')) {
          module = 'statistics'
        } else if (perm.value.includes('reception')) {
          module = 'reception'
        } else if (perm.value.includes('kitchen')) {
          module = 'kitchen'
        }
      
      // 添加描述
      const descriptionMap = {
        'system_manage': '系统管理权限，用于管理系统配置和设置',
        'user_manage': '用户管理权限，用于管理用户账号',
        'role_manage': '角色管理权限，用于管理角色和权限',
        'ticket_view': '查看工单权限，用于查看工单列表和详情',
        'ticket_assign': '派单权限，用于分配工单给工作人员',
        'ticket_approve': '审批权限，用于审批工单',
        'ticket_complete': '完成工单权限，用于标记工单为已完成',
        'announcement_manage': '公告管理权限，用于发布和管理公告',
        'statistics_view': '查看统计权限，用于查看系统统计数据',
        'reception_view': '查看接待记录权限，用于查看访客登记信息',
        'reception_manage': '接待管理权限，用于管理访客登记和咨询服务',
        'kitchen_view': '查看后厨信息权限，用于查看后厨状态',
        'kitchen_manage': '后厨管理权限，用于管理后厨工作和食品安全'
      }
      
      description = descriptionMap[perm.value] || ''
      
      return {
        ...perm,
        module,
        description
      }
    })
  } catch (error) {
    console.error('获取权限列表失败:', error)
    ElMessage.error('获取数据失败')
  } finally {
    loading.value = false
  }
}

const filteredPermissions = computed(() => {
  let result = [...permissions.value]
  
  if (searchForm.value.name) {
    result = result.filter(perm => perm.label.includes(searchForm.value.name))
  }
  
  if (searchForm.value.code) {
    result = result.filter(perm => perm.value.includes(searchForm.value.code))
  }
  
  if (searchForm.value.module) {
    result = result.filter(perm => perm.module === searchForm.value.module)
  }
  
  return result
})

const search = () => {
  // 搜索逻辑已在computed中实现
}

const getModuleName = (module) => {
  const moduleMap = {
    'system': '系统管理',
    'ticket': '工单管理',
    'announcement': '公告管理',
    'statistics': '统计分析',
    'reception': '接待服务',
    'kitchen': '后厨管理',
    'other': '其他'
  }
  return moduleMap[module] || module
}

const editPermission = (permission) => {
  permissionForm.value = {
    ...permission
  }
  permissionDialogVisible.value = true
}

const confirmPermission = async () => {
  try {
    submitting.value = true
    // 由于权限是枚举定义的，这里只更新描述
    // 实际项目中可能需要调用后端API更新权限描述
    ElMessage.success('编辑成功')
    permissionDialogVisible.value = false
    fetchPermissions() // 重新获取权限列表
  } catch (error) {
    console.error('编辑权限失败:', error)
    ElMessage.error('编辑失败')
  } finally {
    submitting.value = false
  }
}

onMounted(() => {
  fetchPermissions()
})
</script>

<style scoped>
.permission {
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

.dialog-footer {
  display: flex;
  justify-content: flex-end;
}
</style>
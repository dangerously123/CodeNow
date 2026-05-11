<template>
  <div class="login">
    <el-card shadow="hover" class="login-card">
      <template #header>
        <div class="card-header">
          <span>后台管理系统登录</span>
        </div>
      </template>
      <el-form :model="loginForm" :rules="rules" ref="loginFormRef" label-width="80px">
        <el-form-item label="用户名" prop="username">
          <el-input v-model="loginForm.username" placeholder="请输入用户名" />
        </el-form-item>
        <el-form-item label="密码" prop="password">
          <el-input v-model="loginForm.password" type="password" placeholder="请输入密码" />
        </el-form-item>
        <el-form-item>
          <el-button type="primary" @click="login" :loading="loading">登录</el-button>
          <el-button @click="clearStorage" style="margin-left: 10px">清除存储</el-button>
        </el-form-item>
      </el-form>
    </el-card>
  </div>
</template>

<script setup>
import { ref, reactive } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { api } from '../utils/api'

const router = useRouter()
const loading = ref(false)
const loginFormRef = ref(null)
const loginForm = reactive({
  username: '',
  password: ''
})

const rules = {
  username: [
    { required: true, message: '请输入用户名', trigger: 'blur' }
  ],
  password: [
    { required: true, message: '请输入密码', trigger: 'blur' }
  ]
}

const getDefaultPermissionsByRole = (role) => {
  const permissions = {
    admin: [
      'dashboard_view', 'ticket_view', 'ticket_assign', 'ticket_track',
      'reservation_view', 'reservation_confirm', 'reservation_resource',
      'feedback_view', 'complaint_handle',
      'user_manage', 'permission_manage', 'whitelist_manage',
      'system_settings', 'announcement_manage', 'data_backup',
      'statistics_ticket', 'statistics_user', 'statistics_operation',
      'log_query', 'audit_track',
      'order_view', 'order_handle', 'order_statistics',
      'dish_manage', 'category_manage', 'price_adjust',
      'inventory_view', 'inventory_replenish', 'purchase_apply',
      'safety_inspection', 'sample_manage'
    ],
    reception: [
      'dashboard_view',
      'ticket_view', 'ticket_assign', 'ticket_track',
      'reservation_view', 'reservation_confirm', 'reservation_resource',
      'feedback_view', 'complaint_handle',
      'statistics_ticket'
    ],
    kitchen: [
      'dashboard_view',
      'order_view', 'order_handle', 'order_statistics',
      'dish_manage', 'category_manage', 'price_adjust',
      'inventory_view', 'inventory_replenish', 'purchase_apply',
      'safety_inspection', 'sample_manage'
    ]
  }
  return permissions[role] || []
}

const login = async () => {
  if (!loginFormRef.value) return
  
  try {
    await loginFormRef.value.validate()
    loading.value = true
    
    const response = await api.auth.login({
      username: loginForm.username,
      password: loginForm.password
    })
    
    const userRole = response.user.role
    
    const allowedRoles = ['admin', 'reception', 'kitchen']
    if (!allowedRoles.includes(userRole)) {
      ElMessage.error('该账号没有权限登录后台管理系统')
      return
    }
    
    localStorage.setItem('token', response.access_token)
    localStorage.setItem('userInfo', JSON.stringify(response.user))
    localStorage.setItem('role', userRole)
    
    const permissions = getDefaultPermissionsByRole(userRole)
    localStorage.setItem('permissions', JSON.stringify(permissions))
    
    ElMessage.success('登录成功')
    router.push('/')
  } catch (error) {
    console.error('登录失败:', error)
    ElMessage.error('登录失败，请检查用户名和密码')
  } finally {
    loading.value = false
  }
}

const clearStorage = () => {
  localStorage.clear()
  ElMessage.success('本地存储已清除')
  console.log('请使用管理员账号登录:');
  console.log('用户名: admin');
  console.log('密码: Admin123!');
}
</script>

<style scoped>
.login {
  min-height: 100vh;
  display: flex;
  align-items: center;
  justify-content: center;
  background-color: #f5f7fa;
}

.login-card {
  width: 400px;
  padding: 20px;
}

.card-header {
  text-align: center;
  font-size: 18px;
  font-weight: bold;
}
</style>
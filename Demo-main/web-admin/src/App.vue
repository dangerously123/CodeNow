<template>
  <div id="app">
    <!-- 登录页面不显示主布局 -->
    <router-view v-if="isLoginPage" />
    
    <!-- 其他页面显示主布局 -->
    <el-container v-else style="height: 100vh; border: 1px solid #eee;">
      <el-header style="background-color: #1890ff; color: white; font-size: 18px; padding: 0 20px;">
        <div style="display: flex; align-items: center; justify-content: space-between;">
          <span>工单管理系统 - 后台管理</span>
          <div style="display: flex; align-items: center; gap: 20px;">
            <NotificationPanel 
              @notification-click="handleNotificationClick"
              @view-all="handleViewAllNotifications"
            />
            <el-dropdown>
              <span class="el-dropdown-link">
                {{ currentUser.nickname || '用户' }} <el-icon class="el-icon--right"><arrow-down /></el-icon>
              </span>
              <template #dropdown>
                <el-dropdown-menu>
                  <el-dropdown-item>个人中心</el-dropdown-item>
                  <el-dropdown-item @click="handleLogout">退出登录</el-dropdown-item>
                </el-dropdown-menu>
              </template>
            </el-dropdown>
          </div>
        </div>
      </el-header>
      <el-container>
        <el-aside width="200px" style="background-color: #f0f2f5;">
          <el-menu
            :default-active="activeIndex"
            class="el-menu-vertical-demo"
            @select="handleSelect"
            background-color="#f0f2f5"
            text-color="#303133"
            active-text-color="#1890ff"
          >
            <template v-for="item in filteredMenu" :key="item.path">
              <el-sub-menu v-if="item.children && item.children.length > 0" :index="item.path">
                <template #title>
                  <el-icon><component :is="getIcon(item.icon)" /></el-icon>
                  <span>{{ item.name }}</span>
                </template>
                <el-menu-item 
                  v-for="child in item.children" 
                  :key="child.path" 
                  :index="child.path"
                  v-show="hasPermission(child.permission)"
                >
                  {{ child.name }}
                </el-menu-item>
              </el-sub-menu>
              <el-menu-item v-else :index="item.path">
                <el-icon><component :is="getIcon(item.icon)" /></el-icon>
                <span>{{ item.name }}</span>
              </el-menu-item>
            </template>
          </el-menu>
        </el-aside>
        <el-main>
          <router-view :key="route.fullPath" />
        </el-main>
      </el-container>
    </el-container>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, watch } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import { ArrowDown, House, Grid, User, Key, Document, Calendar, Message, Lock, TrendCharts, ShoppingCart, TakeawayBox, ShoppingBag, Setting } from '@element-plus/icons-vue'
import NotificationPanel from './components/NotificationPanel.vue'
import { notificationManager } from './utils/notification'
import { api } from './utils/api'
import { menuConfig, roleMenuConfig } from './config/menu'

const router = useRouter()
const route = useRoute()
const activeIndex = ref('/')
const permissions = ref([])
const currentUser = ref({})

const iconMap = {
  'House': House,
  'Grid': Grid,
  'Calendar': Calendar,
  'Message': Message,
  'User': User,
  'Key': Key,
  'Lock': Lock,
  'Document': Document,
  'BarChart': TrendCharts,
  'ShoppingCart': ShoppingCart,
  'Utensils': TakeawayBox,
  'Package': ShoppingBag,
  'Shield': Lock,
  'Settings': Setting
}

const getIcon = (iconName) => {
  return iconMap[iconName] || House
}

const hasPermission = (permission) => {
  if (!permission) return true
  return permissions.value.includes(permission)
}

const filteredMenu = computed(() => {
  const userRole = currentUser.value.role || 'admin'
  const allowedMenus = roleMenuConfig[userRole] || roleMenuConfig['admin']
  
  return menuConfig.filter(item => {
    if (!allowedMenus.includes(item.name)) return false
    if (!item.permission) return true
    return hasPermission(item.permission)
  }).map(item => ({
    ...item,
    children: item.children?.filter(child => {
      if (!child.permission) return true
      return hasPermission(child.permission)
    })
  }))
})

const isLoginPage = computed(() => {
  return route.path === '/login'
})

const handleSelect = (key) => {
  router.push(key)
}

const handleNotificationClick = (notification) => {
  console.log('Notification clicked:', notification)
  
  const businessType = notification.businessType || notification.business_type
  
  switch (businessType) {
    case 'feedback':
    case 'problem_feedback':
      router.push('/feedback')
      break
    case 'reservation':
      router.push('/reservations')
      break
    case 'restaurant_order':
      router.push('/orders')
      break
    case 'ticket':
      router.push('/tickets')
      break
    default:
      router.push('/feedback')
  }
}

const handleViewAllNotifications = () => {
  router.push('/feedback')
}

const handleLogout = () => {
  localStorage.removeItem('token')
  localStorage.removeItem('userInfo')
  localStorage.removeItem('role')
  localStorage.removeItem('permissions')
  notificationManager.disconnectWebSocket()
  router.push('/login')
}

const fetchUserInfo = () => {
  const userInfoStr = localStorage.getItem('userInfo')
  if (userInfoStr) {
    currentUser.value = JSON.parse(userInfoStr)
  }
}

const fetchPermissions = () => {
  const permissionsStr = localStorage.getItem('permissions')
  if (permissionsStr) {
    permissions.value = JSON.parse(permissionsStr)
  } else {
    permissions.value = []
  }
}

onMounted(() => {
  activeIndex.value = route.path
  fetchUserInfo()
  fetchPermissions()
  notificationManager.initializeAudioContext()
  notificationManager.initializeSpeechSynthesis()
  if (!isLoginPage.value) {
 notificationManager.connectWebSocket()
 notificationManager.fetchNotifications()
 }
})

watch(
  () => route.path,
  (newPath) => {
    activeIndex.value = newPath
    fetchUserInfo()
    fetchPermissions()
  }
)
</script>

<style>
* {
  margin: 0;
  padding: 0;
  box-sizing: border-box;
}

body {
  font-family: Arial, sans-serif;
}

#app {
  min-height: 100vh;
}

.el-header {
  display: flex;
  align-items: center;
}

.el-menu-vertical-demo:not(.el-menu--collapse) {
  width: 200px;
  min-height: 400px;
}

.el-menu-item.is-active {
  background-color: #e6f7ff !important;
  color: #1890ff !important;
  font-weight: 600 !important;
  border-right: 3px solid #1890ff !important;
  box-shadow: 0 2px 8px rgba(24, 144, 255, 0.1) !important;
  transition: all 0.3s ease !important;
}

.el-menu-item:hover {
  background-color: #f0f9ff !important;
  color: #1890ff !important;
  transition: all 0.3s ease !important;
}
</style>
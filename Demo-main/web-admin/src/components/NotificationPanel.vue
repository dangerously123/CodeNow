<template>
  <div class="notification-panel">
    <el-dropdown trigger="click" :hide-on-click="false" @visible-change="handleDropdownVisible">
      <span class="notification-trigger">
        <el-icon class="bell-icon" :class="{ 'bell-badge': unreadCount > 0 }">
          <Bell />
        </el-icon>
        <span v-if="unreadCount > 0" class="badge">{{ unreadCount }}</span>
      </span>
      <template #dropdown>
        <div class="notification-dropdown">
          <div class="dropdown-header">
            <span class="header-title">通知中心</span>
            <div class="header-actions">
              <button 
                v-if="unreadCount > 0" 
                class="mark-all-btn" 
                @click.stop="handleMarkAllRead"
              >
                全部已读
              </button>
              <el-switch 
                v-model="soundEnabled" 
                size="small" 
                @change="handleSoundToggle"
                active-text="提示音"
                inactive-text="静音"
              />
              <el-switch 
                v-model="voiceEnabled" 
                size="small" 
                @change="handleVoiceToggle"
                active-text="语音播报"
                inactive-text="静音"
              />
            </div>
          </div>
          
          <div class="notification-list">
            <div v-if="notifications.length === 0" class="empty-state">
              <el-icon class="empty-icon"><Bell /></el-icon>
              <p>暂无通知</p>
            </div>
            
            <div 
              v-for="notification in notifications" 
              :key="notification.id"
              class="notification-item"
              :class="{ 
                'is-unread': notification.status === 'unread',
                [`type-${notification.type}`]: true 
              }"
              @click="handleNotificationClick(notification)"
            >
              <div class="notification-icon">
                <el-icon v-if="notification.type === 'success'"><CircleCheck /></el-icon>
                <el-icon v-else-if="notification.type === 'warning'"><Warning /></el-icon>
                <el-icon v-else-if="notification.type === 'error'"><CircleClose /></el-icon>
                <el-icon v-else><InfoFilled /></el-icon>
              </div>
              <div class="notification-content">
                <h4 class="notification-title">{{ notification.title }}</h4>
                <p class="notification-body">{{ notification.content }}</p>
                <span class="notification-time">{{ formatTime(notification.createdAt) }}</span>
              </div>
              <div class="notification-status">
                <span v-if="notification.status === 'unread'" class="unread-dot"></span>
              </div>
            </div>
          </div>
          
          <div v-if="notifications.length > 0" class="dropdown-footer">
            <button class="view-all-btn" @click.stop="handleViewAll">查看全部</button>
          </div>
        </div>
      </template>
    </el-dropdown>
  </div>
</template>

<script setup>
import { ref, watch } from 'vue'
import { Bell, CircleCheck, Warning, CircleClose, InfoFilled } from '@element-plus/icons-vue'
import { notificationManager } from '../utils/notification'

const emit = defineEmits(['notification-click', 'view-all'])

const notifications = ref([])
const unreadCount = ref(0)
const soundEnabled = ref(true)
const voiceEnabled = ref(true)

watch(notificationManager.notifications, (newVal) => {
  notifications.value = newVal
}, { deep: true })

watch(notificationManager.unreadCount, (newVal) => {
  unreadCount.value = newVal
})

watch(notificationManager.isSoundEnabled, (newVal) => {
 soundEnabled.value = newVal
})

watch(notificationManager.isVoiceEnabled, (newVal) => {
 voiceEnabled.value = newVal
})

const handleDropdownVisible = (visible) => {
  if (visible) {
    notificationManager.connectWebSocket()
  }
}

const handleMarkAllRead = () => {
  notificationManager.markAllAsRead()
}

const handleSoundToggle = (enabled) => {
 notificationManager.setSoundEnabled(enabled)
}

const handleVoiceToggle = (enabled) => {
 notificationManager.setVoiceEnabled(enabled)
}

const handleNotificationClick = (notification) => {
  notificationManager.markAsRead(notification.id)
  emit('notification-click', notification)
}

const handleViewAll = () => {
  emit('view-all')
}

const formatTime = (timestamp) => {
  const date = new Date(timestamp)
  const now = new Date()
  const diff = now - date
  
  if (diff < 60000) {
    return '刚刚'
  } else if (diff < 3600000) {
    return `${Math.floor(diff / 60000)}分钟前`
  } else if (diff < 86400000) {
    return `${Math.floor(diff / 3600000)}小时前`
  } else if (diff < 604800000) {
    return `${Math.floor(diff / 86400000)}天前`
  } else {
    return date.toLocaleDateString('zh-CN')
  }
}
</script>

<style scoped>
.notification-panel {
  position: relative;
}

.notification-trigger {
  position: relative;
  display: inline-flex;
  align-items: center;
  padding: 8px;
  cursor: pointer;
  color: white;
  font-size: 20px;
  transition: all 0.3s ease;
}

.notification-trigger:hover {
  color: #e6f7ff;
  transform: scale(1.1);
}

.bell-icon {
  position: relative;
}

.bell-badge {
  animation: bell-ring 1s ease-in-out infinite;
}

@keyframes bell-ring {
  0%, 100% { transform: rotate(0deg); }
  25% { transform: rotate(-15deg); }
  75% { transform: rotate(15deg); }
}

.badge {
  position: absolute;
  top: 2px;
  right: 2px;
  min-width: 18px;
  height: 18px;
  padding: 0 5px;
  background: linear-gradient(135deg, #ff4d4f 0%, #ff7875 100%);
  border-radius: 9px;
  font-size: 12px;
  font-weight: 600;
  color: white;
  text-align: center;
  line-height: 18px;
  animation: badge-pulse 2s ease-in-out infinite;
}

@keyframes badge-pulse {
  0%, 100% { transform: scale(1); opacity: 1; }
  50% { transform: scale(1.1); opacity: 0.8; }
}

.notification-dropdown {
  width: 380px;
  max-height: 500px;
  overflow: hidden;
  display: flex;
  flex-direction: column;
  background: white;
  border-radius: 12px;
  box-shadow: 0 10px 40px rgba(0, 0, 0, 0.15);
}

.dropdown-header {
  padding: 16px 20px;
  border-bottom: 1px solid #f0f0f0;
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.header-title {
  font-size: 16px;
  font-weight: 600;
  color: #333;
}

.header-actions {
  display: flex;
  align-items: center;
  gap: 12px;
}

.mark-all-btn {
  padding: 4px 12px;
  font-size: 13px;
  color: #1890ff;
  background: transparent;
  border: none;
  border-radius: 4px;
  cursor: pointer;
  transition: all 0.3s ease;
}

.mark-all-btn:hover {
  background: #e6f7ff;
}

.notification-list {
  flex: 1;
  overflow-y: auto;
  max-height: 400px;
}

.empty-state {
  padding: 40px 20px;
  text-align: center;
  color: #999;
}

.empty-icon {
  font-size: 48px;
  margin-bottom: 12px;
  color: #d9d9d9;
}

.empty-state p {
  margin: 0;
  font-size: 14px;
}

.notification-item {
  display: flex;
  align-items: flex-start;
  padding: 14px 16px;
  cursor: pointer;
  transition: all 0.3s ease;
  border-bottom: 1px solid #fafafa;
}

.notification-item:hover {
  background: #fafafa;
}

.notification-item.is-unread {
  background: #fffbe6;
}

.notification-item.is-unread:hover {
  background: #fff7e6;
}

.notification-icon {
  margin-right: 12px;
  font-size: 18px;
  flex-shrink: 0;
}

.type-success .notification-icon {
  color: #52c41a;
}

.type-warning .notification-icon {
  color: #faad14;
}

.type-error .notification-icon {
  color: #ff4d4f;
}

.type-info .notification-icon {
  color: #1890ff;
}

.notification-content {
  flex: 1;
  min-width: 0;
}

.notification-title {
  font-size: 14px;
  font-weight: 600;
  color: #333;
  margin: 0 0 6px 0;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.notification-body {
  font-size: 13px;
  color: #666;
  margin: 0 0 8px 0;
  display: -webkit-box;
  -webkit-line-clamp: 2;
  -webkit-box-orient: vertical;
  overflow: hidden;
  line-height: 1.5;
}

.notification-time {
  font-size: 12px;
  color: #999;
}

.notification-status {
  margin-left: 8px;
}

.unread-dot {
  display: inline-block;
  width: 8px;
  height: 8px;
  background: #1890ff;
  border-radius: 50%;
  margin-top: 6px;
}

.dropdown-footer {
  padding: 12px 20px;
  border-top: 1px solid #f0f0f0;
  text-align: center;
}

.view-all-btn {
  padding: 6px 24px;
  font-size: 14px;
  color: #1890ff;
  background: transparent;
  border: 1px solid #1890ff;
  border-radius: 4px;
  cursor: pointer;
  transition: all 0.3s ease;
}

.view-all-btn:hover {
  background: #e6f7ff;
}

::-webkit-scrollbar {
  width: 6px;
}

::-webkit-scrollbar-track {
  background: #f1f1f1;
}

::-webkit-scrollbar-thumb {
  background: #c1c1c1;
  border-radius: 3px;
}

::-webkit-scrollbar-thumb:hover {
  background: #a8a8a8;
}
</style>
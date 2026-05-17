<template>
  <div class="system-settings-container">
    <div class="page-header">
      <h2>系统配置</h2>
      <p>管理系统参数和数据备份设置</p>
    </div>

    <div class="settings-tabs">
      <div 
        class="tab-item" 
        :class="{ active: activeTab === 'settings' }"
        @click="handleTabChange('settings')"
      >
        参数设置
      </div>
      <div 
        class="tab-item" 
        :class="{ active: activeTab === 'backup' }"
        @click="handleTabChange('backup')"
      >
        数据备份
      </div>
    </div>

    <div class="settings-content" v-if="activeTab === 'settings'">
      <div class="section-card">
        <div class="section-header">
          <h3>系统参数</h3>
        </div>
        <div class="form-group">
          <label>系统名称</label>
          <input 
            v-model="settings.systemName" 
            type="text" 
            class="form-input"
            placeholder="请输入系统名称"
          />
        </div>
        <div class="form-group">
          <label>系统版本</label>
          <input 
            v-model="settings.systemVersion" 
            type="text" 
            class="form-input"
            placeholder="请输入系统版本"
            readonly
          />
        </div>
        <div class="form-group">
          <label>联系方式</label>
          <input 
            v-model="settings.contactPhone" 
            type="text" 
            class="form-input"
            placeholder="请输入联系电话"
          />
        </div>
        <div class="form-group">
          <label>邮箱地址</label>
          <input 
            v-model="settings.contactEmail" 
            type="text" 
            class="form-input"
            placeholder="请输入邮箱地址"
          />
        </div>
        <div class="form-group">
          <label>系统公告</label>
          <textarea 
            v-model="settings.systemNotice" 
            class="form-textarea"
            placeholder="请输入系统公告内容"
            rows="4"
          ></textarea>
        </div>
        <div class="form-actions">
          <button class="btn btn-primary" @click="saveSettings">保存设置</button>
        </div>
      </div>
    </div>

    <div class="settings-content" v-else>
      <div class="section-card">
        <div class="section-header">
          <h3>数据备份</h3>
          <button class="btn btn-primary" @click="createBackup">
            创建备份
          </button>
        </div>
        <div class="backup-list">
          <div v-if="backupList.length === 0" class="empty-state">
            <p>暂无备份记录</p>
          </div>
          <div 
            v-for="backup in backupList" 
            :key="backup.id" 
            class="backup-item"
          >
            <div class="backup-info">
              <span class="backup-name">{{ backup.filename }}</span>
              <span class="backup-time">{{ backup.createdAt }}</span>
            </div>
            <div class="backup-size">{{ backup.size }}</div>
            <div class="backup-actions">
              <button class="btn btn-secondary" @click="downloadBackup(backup)">
                下载
              </button>
              <button 
                class="btn btn-danger" 
                @click="deleteBackup(backup)"
                v-if="backup.id !== 1"
              >
                删除
              </button>
            </div>
          </div>
        </div>
      </div>

      <div class="section-card">
        <div class="section-header">
          <h3>自动备份设置</h3>
        </div>
        <div class="form-group">
          <label class="checkbox-label">
            <input 
              v-model="settings.autoBackupEnabled" 
              type="checkbox" 
              class="form-checkbox"
            />
            启用自动备份
          </label>
        </div>
        <div class="form-group">
          <label>备份周期</label>
          <select v-model="settings.backupInterval" class="form-select">
            <option value="daily">每日</option>
            <option value="weekly">每周</option>
            <option value="monthly">每月</option>
          </select>
        </div>
        <div class="form-group">
          <label>备份时间</label>
          <input 
            v-model="settings.backupTime" 
            type="time" 
            class="form-input"
          />
        </div>
        <div class="form-group">
          <label>保留备份数量</label>
          <input 
            v-model.number="settings.backupRetention" 
            type="number" 
            class="form-input"
            placeholder="请输入保留备份数量"
          />
        </div>
        <div class="form-actions">
          <button class="btn btn-primary" @click="saveSettings">保存设置</button>
        </div>
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { useRoute } from 'vue-router'
import { api } from '../utils/api'

const route = useRoute()
const activeTab = ref('settings')
const loading = ref(false)

const handleTabChange = (tab) => {
  activeTab.value = tab
  if (tab === 'backup') {
    fetchBackupList()
  }
}

onMounted(() => {
  if (route.path === '/system/backup') {
    activeTab.value = 'backup'
  }
  fetchBackupList()
})

const settings = reactive({
  systemName: '工单管理系统',
  systemVersion: '1.0.0',
  contactPhone: '13800138000',
  contactEmail: 'admin@example.com',
  systemNotice: '系统正常运行中...',
  autoBackupEnabled: true,
  backupInterval: 'daily',
  backupTime: '02:00',
  backupRetention: 7
})

const backupList = ref([])

const fetchBackupList = async () => {
  try {
    loading.value = true
    const response = await api.backup.getBackupList()
    if (response.success && response.list) {
      backupList.value = response.list.map(item => ({
        id: item.id,
        filename: item.filename,
        createdAt: item.created_at,
        size: item.size
      }))
    }
  } catch (error) {
    console.error('获取备份列表失败:', error)
  } finally {
    loading.value = false
  }
}

const saveSettings = () => {
  alert('设置已保存')
}

const createBackup = async () => {
  try {
    loading.value = true
    const response = await api.backup.createBackup()
    if (response.success) {
      alert('备份创建成功')
      fetchBackupList()
    } else {
      alert('备份创建失败')
    }
  } catch (error) {
    console.error('创建备份失败:', error)
    alert('备份创建失败: ' + error.message)
  } finally {
    loading.value = false
  }
}

const downloadBackup = async (backup) => {
  try {
    loading.value = true
    const token = localStorage.getItem('token')
    const response = await fetch(`/api/v1/backup/download/${encodeURIComponent(backup.filename)}`, {
      method: 'GET',
      headers: {
        'Authorization': `Bearer ${token}`
      }
    })
    
    if (!response.ok) {
      throw new Error('下载失败')
    }
    
    const blob = await response.blob()
    const url = window.URL.createObjectURL(blob)
    const a = document.createElement('a')
    a.href = url
    a.download = backup.filename
    document.body.appendChild(a)
    a.click()
    window.URL.revokeObjectURL(url)
    document.body.removeChild(a)
  } catch (error) {
    console.error('下载备份失败:', error)
    alert('下载失败: ' + error.message)
  } finally {
    loading.value = false
  }
}

const deleteBackup = async (backup) => {
  if (confirm(`确定要删除备份 ${backup.filename} 吗？`)) {
    try {
      loading.value = true
      const response = await api.backup.deleteBackup(backup.filename)
      if (response.success) {
        alert('备份已删除')
        fetchBackupList()
      } else {
        alert('删除失败')
      }
    } catch (error) {
      console.error('删除备份失败:', error)
      alert('删除失败: ' + error.message)
    } finally {
      loading.value = false
    }
  }
}
</script>

<style scoped>
.system-settings-container {
  padding: 20px;
  background: #f5f7fa;
  min-height: calc(100vh - 60px);
}

.page-header {
  margin-bottom: 20px;
}

.page-header h2 {
  font-size: 24px;
  margin: 0 0 5px 0;
  color: #333;
}

.page-header p {
  margin: 0;
  color: #999;
}

.settings-tabs {
  display: flex;
  gap: 10px;
  margin-bottom: 20px;
}

.tab-item {
  padding: 10px 20px;
  background: #fff;
  border: 1px solid #e0e0e0;
  border-radius: 4px;
  cursor: pointer;
  transition: all 0.3s;
}

.tab-item:hover {
  background: #f0f0f0;
}

.tab-item.active {
  background: #409eff;
  color: #fff;
  border-color: #409eff;
}

.settings-content {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(400px, 1fr));
  gap: 20px;
}

.section-card {
  background: #fff;
  border-radius: 8px;
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.08);
  overflow: hidden;
}

.section-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  padding: 15px 20px;
  background: #fafafa;
  border-bottom: 1px solid #f0f0f0;
}

.section-header h3 {
  margin: 0;
  font-size: 16px;
  color: #333;
}

.form-group {
  padding: 15px 20px;
  border-bottom: 1px solid #f5f5f5;
}

.form-group:last-of-type {
  border-bottom: none;
}

.form-group label {
  display: block;
  margin-bottom: 8px;
  font-size: 14px;
  color: #666;
}

.checkbox-label {
  display: flex;
  align-items: center;
  gap: 8px;
  cursor: pointer;
}

.form-input,
.form-select,
.form-textarea {
  width: 100%;
  padding: 10px;
  border: 1px solid #e0e0e0;
  border-radius: 4px;
  font-size: 14px;
  box-sizing: border-box;
}

.form-textarea {
  resize: vertical;
}

.form-input:readonly {
  background: #fafafa;
  color: #999;
}

.form-actions {
  padding: 20px;
  text-align: right;
  border-top: 1px solid #f5f5f5;
}

.btn {
  padding: 8px 20px;
  border: none;
  border-radius: 4px;
  cursor: pointer;
  font-size: 14px;
  transition: all 0.3s;
}

.btn-primary {
  background: #409eff;
  color: #fff;
}

.btn-primary:hover {
  background: #66b1ff;
}

.btn-secondary {
  background: #e0e0e0;
  color: #666;
}

.btn-secondary:hover {
  background: #d0d0d0;
}

.btn-danger {
  background: #f56c6c;
  color: #fff;
}

.btn-danger:hover {
  background: #f78989;
}

.backup-list {
  padding: 15px;
}

.empty-state {
  padding: 40px;
  text-align: center;
  color: #999;
}

.backup-item {
  display: flex;
  align-items: center;
  padding: 15px;
  border-bottom: 1px solid #f5f5f5;
}

.backup-item:last-child {
  border-bottom: none;
}

.backup-info {
  flex: 1;
}

.backup-name {
  display: block;
  font-size: 14px;
  color: #333;
  margin-bottom: 5px;
}

.backup-time {
  font-size: 12px;
  color: #999;
}

.backup-size {
  margin-right: 20px;
  font-size: 14px;
  color: #666;
}

.backup-actions {
  display: flex;
  gap: 10px;
}
</style>
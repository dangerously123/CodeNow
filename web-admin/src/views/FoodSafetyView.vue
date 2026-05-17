<template>
  <div class="food-safety-container">
    <!-- 加载状态 -->
    <div v-if="loading" class="loading-overlay">
      <el-spinner size="large" />
      <span>加载中...</span>
    </div>

    <!-- 检测报告 -->
    <div v-if="currentModule === 'inspection'" class="report-management">
      <div class="search-bar">
        <el-input 
          v-model="reportKeyword" 
          placeholder="搜索报告名称"
          class="search-input"
          @keyup.enter="loadReports"
        />
        <el-button type="primary" @click="loadReports" :loading="loading">搜索</el-button>
        <el-button type="success" @click="openReportModal()">添加检测报告</el-button>
        <el-button type="info" @click="openImportModal('report')">导入Excel</el-button>
      </div>
      
      <div v-if="reportList.length === 0" class="empty-state">
        <el-empty description="暂无检测报告" />
      </div>
      <el-table v-else :data="reportList" border>
        <el-table-column prop="operator" label="操作人" />
        <el-table-column label="操作时间">
          <template #default="scope">
            {{ formatDateTime(scope.row.operation_time) }}
          </template>
        </el-table-column>
        <el-table-column prop="image" label="图片">
          <template #default="scope">
            <el-image 
              v-if="scope.row.image" 
              :src="scope.row.image" 
              :preview-src-list="[scope.row.image]"
              style="width: 60px; height: 60px; object-fit: cover; cursor: pointer;"
            />
            <span v-else>-</span>
          </template>
        </el-table-column>
        <el-table-column label="操作" width="180">
          <template #default="scope">
            <el-button size="small" @click="openReportModal(scope.row)">编辑</el-button>
            <el-button size="small" type="danger" @click="deleteReport(scope.row.id)">删除</el-button>
          </template>
        </el-table-column>
      </el-table>
    </div>
    
    <!-- 留样记录 -->
    <div v-else-if="currentModule === 'sample'" class="sample-management">
      <div class="search-bar">
        <el-input 
          v-model="sampleKeyword" 
          placeholder="搜索菜品名称"
          class="search-input"
          @keyup.enter="loadSamples"
        />
        <el-button type="primary" @click="loadSamples" :loading="loading">搜索</el-button>
        <el-button type="success" @click="openSampleModal()">添加留样记录</el-button>
        <el-button type="info" @click="openImportModal('sample')">导入Excel</el-button>
      </div>
      
      <div v-if="sampleList.length === 0" class="empty-state">
        <el-empty description="暂无留样记录" />
      </div>
      <el-table v-else :data="sampleList" border>
        <el-table-column prop="operator" label="操作人" />
        <el-table-column label="操作时间">
          <template #default="scope">
            {{ formatDateTime(scope.row.operation_time) }}
          </template>
        </el-table-column>
        <el-table-column prop="image" label="图片">
          <template #default="scope">
            <el-image 
              v-if="scope.row.image" 
              :src="scope.row.image" 
              :preview-src-list="[scope.row.image]"
              style="width: 60px; height: 60px; object-fit: cover; cursor: pointer;"
            />
            <span v-else>-</span>
          </template>
        </el-table-column>
        <el-table-column label="操作" width="180">
          <template #default="scope">
            <el-button size="small" @click="openSampleModal(scope.row)">编辑</el-button>
            <el-button size="small" type="danger" @click="deleteSample(scope.row.id)">删除</el-button>
          </template>
        </el-table-column>
      </el-table>
    </div>
    
    <!-- 食材溯源 -->
    <div v-else-if="currentModule === 'trace'" class="trace-management">
      <div class="search-bar">
        <el-input 
          v-model="traceKeyword" 
          placeholder="搜索食材名称"
          class="search-input"
          @keyup.enter="loadTraces"
        />
        <el-button type="primary" @click="loadTraces" :loading="loading">搜索</el-button>
        <el-button type="success" @click="openTraceModal()">添加食材溯源</el-button>
        <el-button type="info" @click="openImportModal('trace')">导入Excel</el-button>
      </div>
      
      <div v-if="traceList.length === 0" class="empty-state">
        <el-empty description="暂无食材溯源记录" />
      </div>
      <el-table v-else :data="traceList" border>
        <el-table-column prop="operator" label="操作人" />
        <el-table-column label="操作时间">
          <template #default="scope">
            {{ formatDateTime(scope.row.operation_time) }}
          </template>
        </el-table-column>
        <el-table-column prop="image" label="图片">
          <template #default="scope">
            <el-image 
              v-if="scope.row.image" 
              :src="scope.row.image" 
              :preview-src-list="[scope.row.image]"
              style="width: 60px; height: 60px; object-fit: cover; cursor: pointer;"
            />
            <span v-else>-</span>
          </template>
        </el-table-column>
        <el-table-column label="操作" width="180">
          <template #default="scope">
            <el-button size="small" @click="openTraceModal(scope.row)">编辑</el-button>
            <el-button size="small" type="danger" @click="deleteTrace(scope.row.id)">删除</el-button>
          </template>
        </el-table-column>
      </el-table>
    </div>
    
    <!-- 检测报告弹窗 -->
    <el-dialog 
      title="检测报告信息" 
      v-model="showReportModal"
      width="500px"
    >
      <el-form :model="reportForm" :rules="reportRules" ref="reportFormRef">
        <el-form-item label="操作人" prop="operator">
          <el-input v-model="reportForm.operator" />
        </el-form-item>
        <el-form-item label="操作时间" prop="operation_time">
          <el-date-picker v-model="reportForm.operation_time" type="datetime" />
        </el-form-item>
        <el-form-item label="图片上传">
          <el-upload
            class="upload-demo"
            :action="uploadUrl"
            :file-list="reportImageList"
            :on-success="handleReportImageSuccess"
            :on-remove="handleReportImageRemove"
            :before-upload="beforeUpload"
            accept="image/*"
            :limit="1"
            list-type="picture-card"
            :on-preview="previewImage"
          >
            <el-icon class="el-icon-plus avatar-uploader-icon" />
          </el-upload>
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="showReportModal = false">取消</el-button>
        <el-button type="primary" @click="saveReport">保存</el-button>
      </template>
    </el-dialog>
    
    <!-- 留样记录弹窗 -->
    <el-dialog 
      title="留样记录信息" 
      v-model="showSampleModal"
      width="500px"
    >
      <el-form :model="sampleForm" :rules="sampleRules" ref="sampleFormRef">
        <el-form-item label="操作人" prop="operator">
          <el-input v-model="sampleForm.operator" />
        </el-form-item>
        <el-form-item label="操作时间" prop="operation_time">
          <el-date-picker v-model="sampleForm.operation_time" type="datetime" />
        </el-form-item>
        <el-form-item label="图片上传">
          <el-upload
            class="upload-demo"
            :action="uploadUrl"
            :file-list="sampleImageList"
            :on-success="handleSampleImageSuccess"
            :on-remove="handleSampleImageRemove"
            :before-upload="beforeUpload"
            accept="image/*"
            :limit="1"
            list-type="picture-card"
            :on-preview="previewImage"
          >
            <el-icon class="el-icon-plus avatar-uploader-icon" />
          </el-upload>
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="showSampleModal = false">取消</el-button>
        <el-button type="primary" @click="saveSample">保存</el-button>
      </template>
    </el-dialog>
    
    <!-- 食材溯源弹窗 -->
    <el-dialog 
      title="食材溯源信息" 
      v-model="showTraceModal"
      width="500px"
    >
      <el-form :model="traceForm" :rules="traceRules" ref="traceFormRef">
        <el-form-item label="操作人" prop="operator">
          <el-input v-model="traceForm.operator" />
        </el-form-item>
        <el-form-item label="操作时间" prop="operation_time">
          <el-date-picker v-model="traceForm.operation_time" type="datetime" />
        </el-form-item>
        <el-form-item label="图片上传">
          <el-upload
            class="upload-demo"
            :action="uploadUrl"
            :file-list="traceImageList"
            :on-success="handleTraceImageSuccess"
            :on-remove="handleTraceImageRemove"
            :before-upload="beforeUpload"
            accept="image/*"
            :limit="1"
            list-type="picture-card"
            :on-preview="previewImage"
          >
            <el-icon class="el-icon-plus avatar-uploader-icon" />
          </el-upload>
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="showTraceModal = false">取消</el-button>
        <el-button type="primary" @click="saveTrace">保存</el-button>
      </template>
    </el-dialog>
    
    <!-- 图片预览弹窗 -->
    <el-dialog 
      title="图片预览" 
      v-model="showImagePreview"
      width="800px"
      :close-on-click-modal="true"
    >
      <img :src="previewImageUrl" style="width: 100%;" />
    </el-dialog>
    
    <!-- Excel导入弹窗 -->
    <el-dialog 
      :title="importModalTitle" 
      v-model="showImportModal"
      width="500px"
      :close-on-click-modal="false"
    >
      <div class="import-container">
        <div class="download-section">
          <el-button 
            type="primary" 
            icon="download" 
            @click="downloadTemplate"
            class="download-btn"
          >
            下载导入模板
          </el-button>
          <p class="download-hint">请按照模板格式填写数据后上传</p>
        </div>
        
        <div 
          class="upload-area"
          :class="{ 'drag-over': isDragOver }"
          @dragover.prevent="isDragOver = true"
          @dragleave="isDragOver = false"
          @drop.prevent="handleDrop"
          @click="triggerImportFileInput"
        >
          <input 
            ref="importFileInput" 
            type="file" 
            accept=".xlsx,.xls" 
            class="file-input"
            @change="handleImportFileChange"
          />
          <div class="upload-icon">
            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
              <path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4"></path>
              <polyline points="17 8 12 3 7 8"></polyline>
              <line x1="12" y1="3" x2="12" y2="15"></line>
            </svg>
          </div>
          <p class="upload-text">将文件拖到此处，或点击上传</p>
          <p class="upload-hint">仅支持 .xlsx 或 .xls 格式文件</p>
        </div>
        
        <div v-if="importFileName" class="file-info">
          <el-tag type="info">{{ importFileName }}</el-tag>
        </div>
      </div>
      
      <template #footer>
        <el-button @click="closeImportModal">关闭</el-button>
        <el-button 
          type="primary" 
          @click="startImport" 
          :loading="importLoading"
          :disabled="!importFile"
        >
          开始导入
        </el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted, computed, watch } from 'vue'
import { useRoute } from 'vue-router'
import { ElMessage, ElMessageBox } from 'element-plus'
import { api } from '../utils/api'
import * as XLSX from 'xlsx'

const route = useRoute()

const loading = ref(false)

const formatDate = (dateStr) => {
  if (!dateStr) return ''
  const date = new Date(dateStr)
  const year = date.getFullYear()
  const month = String(date.getMonth() + 1).padStart(2, '0')
  const day = String(date.getDate()).padStart(2, '0')
  return `${year}-${month}-${day}`
}

const formatDateTime = (dateStr) => {
  if (!dateStr) return ''
  try {
    const date = new Date(dateStr)
    if (isNaN(date.getTime())) {
      return dateStr.replace('T', ' ').replace(/\.\d+Z?$/, '')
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
    return dateStr.replace('T', ' ').replace(/\.\d+Z?$/, '')
  }
}

const currentModule = computed(() => {
  const path = route.path
  if (path.includes('/inspection')) return 'inspection'
  if (path.includes('/sample')) return 'sample'
  if (path.includes('/trace')) return 'trace'
  return 'inspection'
})

const reportKeyword = ref('')
const sampleKeyword = ref('')
const traceKeyword = ref('')

const reportList = ref([])
const showReportModal = ref(false)
const reportFormRef = ref(null)
const reportForm = reactive({
  id: null,
  operator: '',
  operation_time: '',
  image: ''
})
const reportRules = {
  operator: [{ required: true, message: '请输入操作人', trigger: 'blur' }],
  operation_time: [{ required: true, message: '请选择操作时间', trigger: 'change' }]
}
const reportImageList = ref([])
const reportImagePreviewList = ref([])

const sampleList = ref([])
const showSampleModal = ref(false)
const sampleFormRef = ref(null)
const sampleForm = reactive({
  id: null,
  operator: '',
  operation_time: '',
  image: ''
})
const sampleRules = {
  operator: [{ required: true, message: '请输入操作人', trigger: 'blur' }],
  operation_time: [{ required: true, message: '请选择操作时间', trigger: 'change' }]
}
const sampleImageList = ref([])
const sampleImagePreviewList = ref([])

const traceList = ref([])
const showTraceModal = ref(false)
const traceFormRef = ref(null)
const traceForm = reactive({
  id: null,
  operator: '',
  operation_time: '',
  image: ''
})
const traceRules = {
  operator: [{ required: true, message: '请输入操作人', trigger: 'blur' }],
  operation_time: [{ required: true, message: '请选择操作时间', trigger: 'change' }]
}
const traceImageList = ref([])
const traceImagePreviewList = ref([])

const showImagePreview = ref(false)
const previewImageUrl = ref('')

const loadReports = async () => {
  loading.value = true
  try {
    const response = await api.foodSafety.reports.getReports()
    console.log('检测报告API返回:', response)
    let data = []
    if (response && Array.isArray(response)) {
      data = response.map(item => ({
        id: item.id,
        operator: item.operator || '',
        operation_time: item.operation_time || item.created_at || '',
        image: item.image || ''
      }))
    }
    reportList.value = data
  } catch (error) {
    console.error('获取检测报告失败:', error)
    ElMessage.error('获取检测报告失败')
    reportList.value = []
  } finally {
    loading.value = false
  }
}

const loadSamples = async () => {
  loading.value = true
  try {
    const response = await api.foodSafety.samples.getSamples()
    console.log('留样记录API返回:', response)
    let data = []
    if (response && Array.isArray(response)) {
      data = response.map(item => ({
        id: item.id,
        operator: item.operator || '',
        operation_time: item.operation_time || item.created_at || '',
        image: item.image || ''
      }))
    }
    sampleList.value = data
  } catch (error) {
    console.error('获取留样记录失败:', error)
    ElMessage.error('获取留样记录失败')
    sampleList.value = []
  } finally {
    loading.value = false
  }
}

const loadTraces = async () => {
  loading.value = true
  try {
    const response = await api.foodSafety.traces.getTraces()
    console.log('食材溯源API返回:', response)
    let data = []
    if (response && Array.isArray(response)) {
      data = response.map(item => ({
        id: item.id,
        operator: item.operator || '',
        operation_time: item.operation_time || item.created_at || '',
        image: item.image || ''
      }))
    }
    traceList.value = data
  } catch (error) {
    console.error('获取食材溯源记录失败:', error)
    ElMessage.error('获取食材溯源记录失败')
    traceList.value = []
  } finally {
    loading.value = false
  }
}

const openReportModal = (report = null) => {
  resetReportForm()
  if (report) {
    Object.assign(reportForm, {
      id: report.id,
      operator: report.operator || '',
      operation_time: report.operation_time ? new Date(report.operation_time) : '',
      image: report.image || ''
    })
    if (report.image) {
      reportImageList.value = [{ url: report.image }]
    }
  }
  showReportModal.value = true
}

const saveReport = async () => {
  if (!reportFormRef.value) return
  
  try {
    await reportFormRef.value.validate()
    
    const data = {
      operator: reportForm.operator,
      operation_time: reportForm.operation_time instanceof Date ? reportForm.operation_time.toISOString() : reportForm.operation_time,
      image: reportForm.image
    }
    
    if (reportForm.id) {
      await api.foodSafety.reports.updateReport(reportForm.id, data)
      ElMessage.success('检测报告更新成功')
    } else {
      await api.foodSafety.reports.createReport(data)
      ElMessage.success('检测报告创建成功')
    }
    
    showReportModal.value = false
    resetReportForm()
    loadReports()
  } catch (error) {
    ElMessage.error('保存失败')
  }
}

const deleteReport = async (id) => {
  try {
    await ElMessageBox.confirm('确定要删除这个检测报告吗？')
    await api.foodSafety.reports.deleteReport(id)
    ElMessage.success('删除成功')
    loadReports()
  } catch (error) {
    ElMessage.info('已取消删除')
  }
}

const openSampleModal = (sample = null) => {
  resetSampleForm()
  if (sample) {
    Object.assign(sampleForm, {
      id: sample.id,
      operator: sample.operator || '',
      operation_time: sample.operation_time ? new Date(sample.operation_time) : '',
      image: sample.image || ''
    })
    if (sample.image) {
      sampleImageList.value = [{ url: sample.image }]
    }
  }
  showSampleModal.value = true
}

const saveSample = async () => {
  if (!sampleFormRef.value) return
  
  try {
    await sampleFormRef.value.validate()
    
    const data = {
      operator: sampleForm.operator,
      operation_time: sampleForm.operation_time instanceof Date ? sampleForm.operation_time.toISOString() : sampleForm.operation_time,
      image: sampleForm.image
    }
    
    if (sampleForm.id) {
      await api.foodSafety.samples.updateSample(sampleForm.id, data)
      ElMessage.success('留样记录更新成功')
    } else {
      await api.foodSafety.samples.createSample(data)
      ElMessage.success('留样记录创建成功')
    }
    
    showSampleModal.value = false
    resetSampleForm()
    loadSamples()
  } catch (error) {
    ElMessage.error('保存失败')
  }
}

const deleteSample = async (id) => {
  try {
    await ElMessageBox.confirm('确定要删除这个留样记录吗？')
    await api.foodSafety.samples.deleteSample(id)
    ElMessage.success('删除成功')
    loadSamples()
  } catch (error) {
    ElMessage.info('已取消删除')
  }
}

const openTraceModal = (trace = null) => {
  resetTraceForm()
  if (trace) {
    Object.assign(traceForm, {
      id: trace.id,
      operator: trace.operator || '',
      operation_time: trace.operation_time ? new Date(trace.operation_time) : '',
      image: trace.image || ''
    })
    if (trace.image) {
      traceImageList.value = [{ url: trace.image }]
    }
  }
  showTraceModal.value = true
}

const saveTrace = async () => {
  if (!traceFormRef.value) return
  
  try {
    await traceFormRef.value.validate()
    
    const data = {
      operator: traceForm.operator,
      operation_time: traceForm.operation_time instanceof Date ? traceForm.operation_time.toISOString() : traceForm.operation_time,
      image: traceForm.image
    }
    
    if (traceForm.id) {
      await api.foodSafety.traces.updateTrace(traceForm.id, data)
      ElMessage.success('食材溯源更新成功')
    } else {
      await api.foodSafety.traces.createTrace(data)
      ElMessage.success('食材溯源创建成功')
    }
    
    showTraceModal.value = false
    resetTraceForm()
    loadTraces()
  } catch (error) {
    ElMessage.error('保存失败')
  }
}

const deleteTrace = async (id) => {
  try {
    await ElMessageBox.confirm('确定要删除这个食材溯源记录吗？')
    await api.foodSafety.traces.deleteTrace(id)
    ElMessage.success('删除成功')
    loadTraces()
  } catch (error) {
    ElMessage.info('已取消删除')
  }
}

const resetReportForm = () => {
  reportForm.id = null
  reportForm.operator = ''
  reportForm.operation_time = ''
  reportForm.image = ''
  reportImageList.value = []
}

const resetSampleForm = () => {
  sampleForm.id = null
  sampleForm.operator = ''
  sampleForm.operation_time = ''
  sampleForm.image = ''
  sampleImageList.value = []
}

const resetTraceForm = () => {
  traceForm.id = null
  traceForm.operator = ''
  traceForm.operation_time = ''
  traceForm.image = ''
  traceImageList.value = []
}

onMounted(() => {
  loadCurrentModuleData()
})

watch(currentModule, (newModule) => {
  loadCurrentModuleData()
})

const loadCurrentModuleData = () => {
  if (currentModule.value === 'inspection') {
    loadReports()
  } else if (currentModule.value === 'sample') {
    loadSamples()
  } else if (currentModule.value === 'trace') {
    loadTraces()
  }
}

const uploadUrl = ref('http://localhost:8000/api/v1/upload/image')

const handleReportImageSuccess = (response) => {
  const url = response && response.data && response.data.url
  if (url) {
    reportForm.image = url
    reportImageList.value = [{ url: url }]
    reportImagePreviewList.value = [url]
  }
}

const handleReportImageRemove = () => {
  reportForm.image = ''
  reportImageList.value = []
  reportImagePreviewList.value = []
}

const handleSampleImageSuccess = (response) => {
  const url = response && response.data && response.data.url
  if (url) {
    sampleForm.image = url
    sampleImageList.value = [{ url: url }]
    sampleImagePreviewList.value = [url]
  }
}

const handleSampleImageRemove = () => {
  sampleForm.image = ''
  sampleImageList.value = []
  sampleImagePreviewList.value = []
}

const handleTraceImageSuccess = (response) => {
  const url = response && response.data && response.data.url
  if (url) {
    traceForm.image = url
    traceImageList.value = [{ url: url }]
    traceImagePreviewList.value = [url]
  }
}

const handleTraceImageRemove = () => {
  traceForm.image = ''
  traceImageList.value = []
  traceImagePreviewList.value = []
}

const previewImage = (file) => {
  const url = file.url || file.response?.data?.url || ''
  if (url) {
    previewImageUrl.value = url
    showImagePreview.value = true
  }
}

const beforeUpload = (file) => {
  const isImage = file.type.startsWith('image/')
  if (!isImage) {
    ElMessage.error('只能上传图片文件')
    return false
  }
  const isLt2M = file.size / 1024 / 1024 < 2
  if (!isLt2M) {
    ElMessage.error('图片大小不能超过 2MB')
    return false
  }
  return true
}

const showImportModal = ref(false)
const importType = ref('report')
const importFile = ref(null)
const importFileName = ref('')
const isDragOver = ref(false)
const importLoading = ref(false)
const importFileInput = ref(null)

const importModalTitle = computed(() => {
  const titles = {
    report: '批量导入检测报告',
    sample: '批量导入留样记录',
    trace: '批量导入食材溯源'
  }
  return titles[importType.value] || '批量导入数据'
})

const openImportModal = (type) => {
  importType.value = type
  importFile.value = null
  importFileName.value = ''
  showImportModal.value = true
}

const closeImportModal = () => {
  showImportModal.value = false
  importFile.value = null
  importFileName.value = ''
  if (importFileInput.value) {
    importFileInput.value.value = ''
  }
}

const downloadTemplate = () => {
  const templates = {
    report: {
      filename: '检测报告导入模板.xlsx',
      headers: ['报告标题', '检测日期', '检测状态', '检测项目'],
      rows: [
        ['2024年1月食品安全检测报告', '2024-01-15', '合格', '蔬菜农残检测,肉类检疫,食用油检测,餐具卫生'],
        ['2024年2月食品安全检测报告', '2024-02-20', '合格', '蔬菜农残检测,肉类检疫']
      ]
    },
    sample: {
      filename: '留样记录导入模板.xlsx',
      headers: ['食品名称', '留样时间', '存放位置', '有效期至', '操作人'],
      rows: [
        ['宫保鸡丁', '2024-01-15 12:00:00', '留样柜A区1号', '2024-01-18 12:00:00', '张三'],
        ['鱼香肉丝', '2024-01-15 12:30:00', '留样柜A区2号', '2024-01-18 12:30:00', '李四']
      ]
    },
    trace: {
      filename: '食材溯源导入模板.xlsx',
      headers: ['食材名称', '产地', '供应商', '批次号', '到货日期'],
      rows: [
        ['白菜', '山东省寿光市', '寿光蔬菜有限公司', 'BC202401001', '2024-01-10'],
        ['猪肉', '河南省郑州市', '郑州肉类加工厂', 'ZR202401002', '2024-01-12']
      ]
    }
  }
  
  const template = templates[importType.value]
  if (!template) return
  
  const worksheetData = [template.headers, ...template.rows]
  const worksheet = XLSX.utils.aoa_to_sheet(worksheetData)
  const workbook = XLSX.utils.book_new()
  XLSX.utils.book_append_sheet(workbook, worksheet, '导入数据')
  
  XLSX.writeFile(workbook, template.filename)
}

const triggerImportFileInput = () => {
  if (importFileInput.value) {
    importFileInput.value.click()
  }
}

const handleImportFileChange = (event) => {
  const file = event.target.files[0]
  if (file) {
    importFile.value = file
    importFileName.value = file.name
  }
}

const handleDrop = (event) => {
  isDragOver.value = false
  const file = event.dataTransfer.files[0]
  if (file && file.name.match(/\.(xlsx|xls)$/)) {
    importFile.value = file
    importFileName.value = file.name
  } else {
    ElMessage.error('请上传有效的Excel文件')
  }
}

const startImport = async () => {
  if (!importFile.value) return
  
  importLoading.value = true
  try {
    let response
    switch (importType.value) {
      case 'report':
        response = await api.foodSafety.reports.importReports(importFile.value)
        break
      case 'sample':
        response = await api.foodSafety.samples.importSamples(importFile.value)
        break
      case 'trace':
        response = await api.foodSafety.traces.importTraces(importFile.value)
        break
    }
    
    const successCount = response.success_count || response.count || 0
    const failedCount = response.failed_count || 0
    
    if (failedCount > 0) {
      ElMessage.warning(`成功导入 ${successCount} 条数据，失败 ${failedCount} 条`)
    } else {
      ElMessage.success(`成功导入 ${successCount} 条数据`)
    }
    
    loadCurrentModuleData()
    closeImportModal()
  } catch (error) {
    console.error('导入失败:', error)
    ElMessage.error(error.detail || error.message || '导入失败')
  } finally {
    importLoading.value = false
  }
}
</script>

<style scoped>
.food-safety-container {
  padding: 20px;
  position: relative;
  min-height: 400px;
}

.loading-overlay {
  position: absolute;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: rgba(255, 255, 255, 0.8);
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  z-index: 100;
  gap: 15px;
}

.search-bar {
  display: flex;
  gap: 10px;
  margin-bottom: 20px;
}

.search-input {
  width: 200px;
}

.report-management, .sample-management, .trace-management {
  background: #fff;
  padding: 20px;
  border-radius: 8px;
}

.empty-state {
  padding: 40px;
  text-align: center;
}

.file-input {
  display: none;
}

.import-container {
  padding: 20px 0;
}

.download-section {
  text-align: center;
  margin-bottom: 20px;
}

.download-btn {
  margin-bottom: 10px;
}

.download-hint {
  font-size: 12px;
  color: #999;
  margin: 0;
}

.upload-area {
  border: 2px dashed #d9d9d9;
  border-radius: 8px;
  padding: 40px 20px;
  text-align: center;
  cursor: pointer;
  transition: all 0.3s ease;
  background: #fafafa;
}

.upload-area:hover {
  border-color: #409eff;
  background: #f0f7ff;
}

.upload-area.drag-over {
  border-color: #409eff;
  background: #e6f7ff;
}

.upload-icon {
  width: 48px;
  height: 48px;
  margin: 0 auto 16px;
  color: #409eff;
}

.upload-icon svg {
  width: 100%;
  height: 100%;
}

.upload-text {
  font-size: 14px;
  color: #666;
  margin: 0 0 8px;
}

.upload-hint {
  font-size: 12px;
  color: #999;
  margin: 0;
}

.file-info {
  margin-top: 16px;
  text-align: center;
}
</style>
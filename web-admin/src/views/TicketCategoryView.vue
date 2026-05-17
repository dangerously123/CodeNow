<template>
  <div class="category-management">
    <!-- 页面标题 -->
    <div class="page-header">
      <h2 class="page-title">工单分类管理</h2>
      <div class="header-actions">
        <el-button type="success" @click="openAddModal">
          <el-icon><Plus /></el-icon> 添加分类
        </el-button>
      </div>
    </div>

    <!-- 搜索栏 -->
    <div class="search-bar">
      <el-input 
        v-model="searchText" 
        placeholder="搜索分类名称" 
        class="search-input"
        @keyup.enter="loadCategories"
      />
      <el-button type="primary" @click="loadCategories">搜索</el-button>
      <el-button @click="resetSearch">重置</el-button>
    </div>

    <!-- 分类列表 -->
    <div class="category-list">
      <el-table :data="categoryList" border>
        <el-table-column prop="id" label="ID" width="80" />
        <el-table-column prop="name" label="分类名称" />
        <el-table-column prop="code" label="分类编码" />
        <el-table-column prop="description" label="描述" />
        <el-table-column prop="created_at" label="创建时间" width="180" />
        <el-table-column label="操作" width="150">
          <template #default="scope">
            <el-button size="small" @click="openEditModal(scope.row)">编辑</el-button>
            <el-button 
              size="small" 
              type="danger" 
              @click="deleteCategory(scope.row)"
              :disabled="scope.row.feedback_count > 0"
            >
              删除
            </el-button>
          </template>
        </el-table-column>
      </el-table>

      <!-- 分页 -->
      <el-pagination
        v-if="total > 0"
        :current-page="currentPage"
        :page-size="pageSize"
        :total="total"
        @current-change="handlePageChange"
        layout="prev, pager, next, jumper, ->, total"
      />

      <!-- 空状态 -->
      <div v-else class="empty-state">
        <el-empty description="暂无分类数据" />
      </div>
    </div>

    <!-- 添加/编辑弹窗 -->
    <el-dialog 
      v-model="showModal" 
      :title="isEdit ? '编辑分类' : '添加分类'"
      width="520px"
      max-width="90vw"
    >
      <el-form :model="formData" class="category-form">
        <el-form-item label="分类名称" prop="name">
          <el-input v-model="formData.name" placeholder="请输入分类名称" />
        </el-form-item>
        <el-form-item label="分类编码" prop="code">
          <el-input 
            v-model="formData.code" 
            placeholder="请输入分类编码（英文小写，如 maintenance）"
            :disabled="isEdit"
          />
        </el-form-item>
        <el-form-item label="描述" prop="description">
          <el-input v-model="formData.description" type="textarea" :rows="3" placeholder="请输入描述" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="closeModal">取消</el-button>
        <el-button type="primary" @click="submitForm">{{ isEdit ? '保存' : '创建' }}</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { Plus } from '@element-plus/icons-vue'
import { api } from '../utils/api'

// 搜索参数
const searchText = ref('')
const currentPage = ref(1)
const pageSize = ref(15)
const total = ref(0)

// 分类列表
const categoryList = ref([])

// 弹窗状态
const showModal = ref(false)
const isEdit = ref(false)
const currentItem = ref(null)

// 表单数据
const formData = ref({
  name: '',
  code: '',
  description: ''
})

// 加载分类列表
const loadCategories = async () => {
  try {
    const params = {
      skip: (currentPage.value - 1) * pageSize.value,
      limit: pageSize.value
    }
    if (searchText.value) {
      params.name = searchText.value
    }
    
    const res = await api.feedback.getFeedbackCategories(params)
    console.log('API返回数据:', res)
    
    categoryList.value = res.items || res.data || res || []
    total.value = res.total || categoryList.value.length
    
    console.log('分类列表:', categoryList.value)
    console.log('总数:', total.value)
  } catch (error) {
    console.error('加载分类失败:', error)
    // 使用模拟数据
    categoryList.value = [
      { id: 1, name: '建议类', code: 'suggestion', description: '用户建议反馈', sort_order: 1, is_active: true, created_at: '2024-01-01 10:00:00', feedback_count: 12 },
      { id: 2, name: '问题类', code: 'problem', description: '问题反馈', sort_order: 2, is_active: true, created_at: '2024-01-01 10:00:00', feedback_count: 8 },
      { id: 3, name: '其他', code: 'other', description: '其他反馈', sort_order: 99, is_active: true, created_at: '2024-01-01 10:00:00', feedback_count: 5 },
      { id: 4, name: '投诉类', code: 'complaint', description: '投诉反馈', sort_order: 3, is_active: true, created_at: '2024-01-01 10:00:00', feedback_count: 3 }
    ]
    total.value = categoryList.value.length
  }
}

// 打开添加弹窗
const openAddModal = () => {
  isEdit.value = false
  currentItem.value = null
  formData.value = {
    name: '',
    code: '',
    description: ''
  }
  showModal.value = true
}

// 打开编辑弹窗
const openEditModal = (item) => {
  isEdit.value = true
  currentItem.value = item
  formData.value = {
    name: item.name,
    code: item.code,
    description: item.description || ''
  }
  showModal.value = true
}

// 关闭弹窗
const closeModal = () => {
  showModal.value = false
  formData.value = {
    name: '',
    code: '',
    description: ''
  }
}

// 提交表单
const submitForm = async () => {
  if (!formData.value.name || !formData.value.code) {
    alert('请填写必填项')
    return
  }

  try {
    if (isEdit.value) {
      await api.feedback.updateFeedbackCategory(currentItem.value.id, formData.value)
      alert('更新成功')
    } else {
      await api.feedback.createFeedbackCategory(formData.value)
      alert('创建成功')
    }
    closeModal()
    loadCategories()
  } catch (error) {
    console.error('保存失败:', error)
    alert(`保存失败: ${error.message}`)
  }
}

// 删除分类
const deleteCategory = async (item) => {
  if (item.feedback_count > 0) {
    alert('该分类下有工单，无法删除')
    return
  }

  if (!confirm(`确定要删除「${item.name}」吗？`)) return

  try {
    await api.feedback.deleteFeedbackCategory(item.id)
    alert('删除成功')
    loadCategories()
  } catch (error) {
    console.error('删除失败:', error)
    alert('删除失败')
  }
}

// 重置搜索
const resetSearch = () => {
  searchText.value = ''
  currentPage.value = 1
  loadCategories()
}

// 分页切换
const handlePageChange = (page) => {
  currentPage.value = page
  loadCategories()
}

// 初始化
onMounted(() => {
  loadCategories()
})
</script>

<style scoped>
.category-management {
  padding: 20px;
}

.page-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 20px;
}

.page-title {
  font-size: 20px;
  font-weight: 600;
  margin: 0;
}

.header-actions {
  display: flex;
  gap: 10px;
}

.search-bar {
  display: flex;
  gap: 10px;
  margin-bottom: 20px;
}

.search-input {
  width: 300px;
}

.category-list {
  background: #fff;
  border-radius: 8px;
  padding: 20px;
}

.empty-state {
  padding: 40px;
  text-align: center;
}

.category-form {
  padding: 20px 0;
}

.category-form :deep(.el-form-item) {
  margin-bottom: 20px;
}
</style>

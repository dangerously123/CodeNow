<template>
  <div class="restaurant-container">
    <!-- 菜品管理 -->
    <div v-if="currentModule === 'list'" class="dish-management">
      <div class="search-bar">
        <el-input 
          v-model="searchKeyword" 
          placeholder="搜索菜品名称"
          class="search-input"
          @keyup.enter="loadDishes"
        />
        <el-select 
          v-model="selectedCategory" 
          placeholder="选择分类"
          class="category-select"
        >
          <el-option label="全部" :value="0" />
          <el-option 
            v-for="cat in categories" 
            :key="cat.id" 
            :label="cat.name" 
            :value="cat.id" 
          />
        </el-select>
        <el-button type="primary" @click="loadDishes">搜索</el-button>
        <el-button type="success" @click="openDishModal()">新增菜品</el-button>
      </div>
      
      <el-table :data="dishList" border>
        <el-table-column prop="id" label="ID" width="60" />
        <el-table-column prop="image" label="图片" width="100">
          <template #default="scope">
            <img 
              v-if="scope.row.image" 
              :src="scope.row.image" 
              alt="菜品图片" 
              class="dish-image"
            />
            <span v-else class="no-image">暂无图片</span>
          </template>
        </el-table-column>
        <el-table-column prop="name" label="菜品名称" />
        <el-table-column prop="category_name" label="分类" />
        <el-table-column prop="price" label="价格">
          <template #default="scope">
            <el-input 
              v-model="scope.row.price" 
              type="number" 
              @blur="updateDishPrice(scope.row)"
              style="width: 100px;"
            />
          </template>
        </el-table-column>
        <el-table-column prop="description" label="描述" />
        <el-table-column prop="status" label="状态">
          <template #default="scope">
            <el-tag :type="scope.row.status === 'PUBLISHED' ? 'success' : 'danger'">
              {{ scope.row.status === 'PUBLISHED' ? '上架' : '下架' }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column label="操作" width="180">
          <template #default="scope">
            <el-button size="small" @click="openDishModal(scope.row)">编辑</el-button>
            <el-button size="small" type="danger" @click="deleteDish(scope.row.id)">删除</el-button>
          </template>
        </el-table-column>
      </el-table>
      
      <el-pagination
        :total="dishTotal"
        :page-size="pageSize"
        :current-page="dishPage"
        @current-change="(page) => { dishPage = page; loadDishes(); }"
      />
    </div>
    
    <!-- 分类管理 -->
    <div v-else-if="currentModule === 'category'" class="category-management">
      <div class="search-bar">
        <el-input 
          v-model="categoryKeyword" 
          placeholder="搜索分类名称"
          class="search-input"
          @keyup.enter="loadCategories"
        />
        <el-button type="primary" @click="loadCategories">搜索</el-button>
        <el-button type="success" @click="openCategoryModal()">新增分类</el-button>
      </div>
      
      <el-table :data="categoryList" border>
        <el-table-column prop="id" label="ID" width="60" />
        <el-table-column prop="name" label="分类名称" />
        <el-table-column prop="description" label="描述" />
        <el-table-column prop="sort_order" label="排序" width="80" />
        <el-table-column label="操作" width="180">
          <template #default="scope">
            <el-button size="small" @click="openCategoryModal(scope.row)">编辑</el-button>
            <el-button size="small" type="danger" @click="deleteCategory(scope.row.id)">删除</el-button>
          </template>
        </el-table-column>
      </el-table>
      
      <el-pagination
        :total="categoryTotal"
        :page-size="pageSize"
        :current-page="categoryPage"
        @current-change="(page) => { categoryPage = page; loadCategories(); }"
      />
    </div>
    
    <!-- 新增/编辑菜品弹窗 -->
    <el-dialog 
      title="菜品信息" 
      v-model="showDishModal"
      width="550px"
    >
      <el-form :model="dishForm" :rules="dishRules" ref="dishFormRef">
        <el-form-item label="菜品名称" prop="name">
          <el-input v-model="dishForm.name" />
        </el-form-item>
        <el-form-item label="菜品图片">
          <div class="image-upload">
            <el-upload
              class="upload-demo"
              action="http://localhost:8000/api/v1/restaurant/upload"
              :show-file-list="false"
              :on-success="handleImageUploadSuccess"
              :on-error="handleImageUploadError"
            >
              <img 
                v-if="dishForm.image" 
                :src="dishForm.image" 
                class="preview-image"
              />
              <div v-else class="upload-btn">
                <el-icon class="el-icon-plus" />
                <div>点击上传图片</div>
              </div>
            </el-upload>
          </div>
        </el-form-item>
        <el-form-item label="所属分类" prop="category_id">
          <el-select v-model="dishForm.category_id">
            <el-option label="请选择分类" :value="0" />
            <el-option 
              v-for="cat in categories" 
              :key="cat.id" 
              :label="cat.name" 
              :value="cat.id" 
            />
          </el-select>
        </el-form-item>
        <el-form-item label="价格" prop="price">
          <el-input v-model="dishForm.price" type="number" />
        </el-form-item>
        <el-form-item label="描述" prop="description">
          <el-textarea v-model="dishForm.description" rows="3" />
        </el-form-item>
        <el-form-item label="状态">
          <el-switch 
            v-model="dishForm.status" 
            active-value="PUBLISHED" 
            inactive-value="UNPUBLISHED"
            active-text="上架"
            inactive-text="下架"
          />
          <span class="status-tip">状态说明：上架表示菜品可在菜单中显示，下架表示菜品暂时不可用</span>
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="showDishModal = false">取消</el-button>
        <el-button type="primary" @click="saveDish">保存</el-button>
      </template>
    </el-dialog>
    
    <!-- 新增/编辑分类弹窗 -->
    <el-dialog 
      title="分类信息" 
      v-model="showCategoryModal"
      width="400px"
    >
      <el-form :model="categoryForm" :rules="categoryRules" ref="categoryFormRef">
        <el-form-item label="分类名称" prop="name">
          <el-input v-model="categoryForm.name" />
        </el-form-item>
        <el-form-item label="描述">
          <el-textarea v-model="categoryForm.description" rows="3" />
        </el-form-item>
        <el-form-item label="排序">
          <el-input v-model="categoryForm.sort_order" type="number" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="showCategoryModal = false">取消</el-button>
        <el-button type="primary" @click="saveCategory">保存</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted, computed, watch } from 'vue'
import { useRoute } from 'vue-router'
import { ElMessage, ElMessageBox } from 'element-plus'
import { api } from '../utils/api'

const route = useRoute()

// 根据路由路径确定当前模块
const currentModule = computed(() => {
  const path = route.path
  if (path.includes('/list')) return 'list'
  if (path.includes('/category')) return 'category'
  return 'list'
})

const pageSize = ref(10)

const dishList = ref([])
const dishTotal = ref(0)
const dishPage = ref(1)
const searchKeyword = ref('')
const selectedCategory = ref(0)
const showDishModal = ref(false)
const dishFormRef = ref(null)
const dishForm = reactive({
  id: null,
  name: '',
  category_id: 0,
  price: 0,
  description: '',
  status: 'PUBLISHED',
  image: ''
})
const dishRules = {
  name: [{ required: true, message: '请输入菜品名称', trigger: 'blur' }],
  category_id: [{ required: true, message: '请选择分类', trigger: 'change', validator: (rule, value) => value > 0 }],
  price: [{ required: true, message: '请输入价格', trigger: 'blur' }]
}

const categoryList = ref([])
const categoryTotal = ref(0)
const categoryPage = ref(1)
const categoryKeyword = ref('')
const showCategoryModal = ref(false)
const categoryFormRef = ref(null)
const categoryForm = reactive({
  id: null,
  name: '',
  description: '',
  sort_order: 0
})
const categoryRules = {
  name: [{ required: true, message: '请输入分类名称', trigger: 'blur' }]
}

const categories = ref([])

const loadCategories = async () => {
  try {
    const response = await api.restaurant.categories.getCategories(categoryPage.value, pageSize.value)
    let data = response.items || []
    if (categoryKeyword.value) {
      data = data.filter(item => item.name && item.name.includes(categoryKeyword.value))
    }
    categoryList.value = data
    categoryTotal.value = response.total || 0
  } catch (error) {
    ElMessage.error('获取分类列表失败')
  }
}

const loadAllCategories = async () => {
  try {
    const response = await api.restaurant.categories.getCategories(1, 100)
    categories.value = response.items || []
  } catch (error) {
    console.error('加载分类失败:', error)
  }
}

const loadDishes = async () => {
  try {
    const categoryId = selectedCategory.value > 0 ? selectedCategory.value : null
    const response = await api.restaurant.dishes.getDishes(dishPage.value, pageSize.value, categoryId, searchKeyword.value)
    dishList.value = response.items || []
    dishTotal.value = response.total || 0
  } catch (error) {
    ElMessage.error('获取菜品列表失败')
  }
}

const handleImageUploadSuccess = (response) => {
  if (response.code === 200 && response.data) {
    dishForm.image = response.data.url
    ElMessage.success('图片上传成功')
  }
}

const handleImageUploadError = () => {
  ElMessage.error('图片上传失败')
}

const openDishModal = (dish = null) => {
  resetDishForm()
  if (dish) {
    Object.assign(dishForm, {
      id: dish.id,
      name: dish.name,
      category_id: dish.category_id || 0,
      price: dish.price,
      description: dish.description || '',
      status: dish.status || 'PUBLISHED',
      image: dish.image || ''
    })
  }
  showDishModal.value = true
}

const saveDish = async () => {
  if (!dishFormRef.value) return
  
  try {
    await dishFormRef.value.validate()
    
    const data = {
      name: dishForm.name,
      category_id: dishForm.category_id,
      price: dishForm.price,
      description: dishForm.description,
      status: dishForm.status
    }
    if (dishForm.image) {
      data.image = dishForm.image
    }
    
    if (dishForm.id) {
      await api.restaurant.dishes.updateDish(dishForm.id, data)
      ElMessage.success('菜品更新成功')
    } else {
      await api.restaurant.dishes.createDish(data)
      ElMessage.success('菜品创建成功')
    }
    
    showDishModal.value = false
    resetDishForm()
    loadDishes()
  } catch (error) {
    ElMessage.error('保存失败')
  }
}

const deleteDish = async (id) => {
  try {
    await ElMessageBox.confirm('确定要删除这个菜品吗？')
    await api.restaurant.dishes.deleteDish(id)
    ElMessage.success('删除成功')
    loadDishes()
  } catch (error) {
    ElMessage.info('已取消删除')
  }
}

const updateDishPrice = async (dish) => {
  try {
    await api.restaurant.dishes.updateDish(dish.id, { price: dish.price })
    ElMessage.success('价格更新成功')
  } catch (error) {
    ElMessage.error('价格更新失败')
    loadDishes()
  }
}

const openCategoryModal = (category = null) => {
  resetCategoryForm()
  if (category) {
    Object.assign(categoryForm, {
      id: category.id,
      name: category.name,
      description: category.description || '',
      sort_order: category.sort_order || 0
    })
  }
  showCategoryModal.value = true
}

const saveCategory = async () => {
  if (!categoryFormRef.value) return
  
  try {
    await categoryFormRef.value.validate()
    
    if (categoryForm.id) {
      await api.restaurant.categories.updateCategory(categoryForm.id, categoryForm)
      ElMessage.success('分类更新成功')
    } else {
      await api.restaurant.categories.createCategory(categoryForm)
      ElMessage.success('分类创建成功')
    }
    
    showCategoryModal.value = false
    resetCategoryForm()
    loadCategories()
    loadAllCategories()
  } catch (error) {
    ElMessage.error('保存失败')
  }
}

const deleteCategory = async (id) => {
  try {
    await ElMessageBox.confirm('确定要删除这个分类吗？')
    await api.restaurant.categories.deleteCategory(id)
    ElMessage.success('删除成功')
    loadCategories()
    loadAllCategories()
  } catch (error) {
    ElMessage.info('已取消删除')
  }
}

const resetDishForm = () => {
  dishForm.id = null
  dishForm.name = ''
  dishForm.category_id = 0
  dishForm.price = 0
  dishForm.description = ''
  dishForm.status = 'PUBLISHED'
  dishForm.image = ''
}

const resetCategoryForm = () => {
  categoryForm.id = null
  categoryForm.name = ''
  categoryForm.description = ''
  categoryForm.sort_order = 0
}

// 初始化
onMounted(() => {
  loadAllCategories()
  loadCurrentModuleData()
})

// 监听模块切换，重新加载数据
watch(currentModule, (newModule) => {
  loadCurrentModuleData()
})

// 根据当前模块加载数据
const loadCurrentModuleData = () => {
  if (currentModule.value === 'list') {
    loadDishes()
  } else if (currentModule.value === 'category') {
    loadCategories()
  }
}
</script>

<style scoped>
.restaurant-container {
  padding: 20px;
}

.search-bar {
  display: flex;
  gap: 10px;
  margin-bottom: 20px;
}

.search-input {
  width: 200px;
}

.category-select {
  width: 150px;
}

.dish-management, .category-management {
  background: #fff;
  padding: 20px;
  border-radius: 8px;
}

.dish-image {
  width: 60px;
  height: 60px;
  object-fit: cover;
  border-radius: 4px;
}

.no-image {
  display: flex;
  align-items: center;
  justify-content: center;
  width: 60px;
  height: 60px;
  background: #f5f5f5;
  color: #999;
  font-size: 12px;
  border-radius: 4px;
}

.image-upload {
  display: flex;
  flex-direction: column;
  align-items: center;
}

.preview-image {
  width: 200px;
  height: 200px;
  object-fit: cover;
  border-radius: 8px;
}

.upload-btn {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  width: 200px;
  height: 200px;
  border: 2px dashed #ddd;
  border-radius: 8px;
  cursor: pointer;
  color: #999;
}

.upload-btn:hover {
  border-color: #409eff;
  color: #409eff;
}

.status-tip {
  margin-left: 10px;
  font-size: 12px;
  color: #999;
}
</style>
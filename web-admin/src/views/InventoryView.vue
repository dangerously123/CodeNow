<template>
  <div class="inventory-container">
    <!-- 加载状态 -->
    <div v-if="loading" class="loading-overlay">
      <el-spinner size="large" />
      <span>加载中...</span>
    </div>

    <!-- 库存查询 -->
    <div v-if="currentModule === 'list'" class="inventory-list">
      <div class="section-header">
        <h2>库存查询</h2>
        <el-button type="primary" size="small" @click="searchInventory" :loading="loading">
          <el-icon><Refresh /></el-icon> 刷新
        </el-button>
      </div>
      
      <!-- 搜索栏 -->
      <el-form :inline="true" class="search-form">
        <el-form-item label="商品名称">
          <el-input v-model="searchForm.name" placeholder="请输入商品名称" />
        </el-form-item>
        <el-form-item label="库存状态">
          <el-select v-model="searchForm.status" placeholder="请选择">
            <el-option label="全部" value="" />
            <el-option label="正常" value="normal" />
            <el-option label="预警" value="warning" />
            <el-option label="紧缺" value="low" />
          </el-select>
        </el-form-item>
        <el-form-item>
          <el-button type="primary" @click="searchInventory">搜索</el-button>
        </el-form-item>
      </div>
      
      <!-- 库存表格 -->
      <div v-if="inventoryList.length === 0" class="empty-state">
        <el-empty description="暂无库存数据" />
      </div>
      <el-table v-else :data="inventoryList" border>
        <el-table-column prop="id" label="ID" />
        <el-table-column prop="name" label="商品名称" />
        <el-table-column prop="category" label="分类" />
        <el-table-column prop="unit" label="单位" />
        <el-table-column prop="quantity" label="库存数量" />
        <el-table-column prop="minStock" label="最低库存" />
        <el-table-column prop="maxStock" label="最高库存" />
        <el-table-column prop="status" label="状态">
          <template #default="scope">
            <el-tag :type="getStockStatusType(scope.row)">
              {{ getStockStatusLabel(scope.row) }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="location" label="存放位置" />
        <el-table-column prop="lastUpdate" label="更新时间" />
        <el-table-column prop="actions" label="操作">
          <template #default="scope">
            <el-button size="small" @click="editInventory(scope.row)">编辑</el-button>
            <el-button size="small" type="warning" @click="replenishInventory(scope.row)">补货</el-button>
          </template>
        </el-table-column>
      </el-table>
      
      <!-- 分页 -->
      <el-pagination
        @size-change="handleSizeChange"
        @current-change="handleCurrentChange"
        :current-page="currentPage"
        :page-sizes="[10, 20, 50]"
        :page-size="pageSize"
        :total="total"
        layout="total, sizes, prev, pager, next, jumper"
      />
    </div>
    
    <!-- 补货提醒 -->
    <div v-else-if="currentModule === 'replenish'" class="replenish-list">
      <div class="section-header">
        <h2>补货提醒</h2>
        <el-button type="primary" size="small" @click="loadInventoryList" :loading="loading">
          <el-icon><Refresh /></el-icon> 刷新
        </el-button>
      </div>
      
      <!-- 统计卡片 -->
      <div class="stats-cards">
        <div class="stat-card warning">
          <div class="stat-value">{{ lowStockCount }}</div>
          <div class="stat-label">库存紧缺</div>
        </div>
        <div class="stat-card">
          <div class="stat-value">{{ warningCount }}</div>
          <div class="stat-label">库存预警</div>
        </div>
      </div>
      
      <!-- 库存预警列表 -->
      <div class="warning-section">
        <h3>库存紧缺商品</h3>
        <div v-if="lowStockItems.length === 0" class="empty-state">
          <el-empty description="暂无库存紧缺商品" />
        </div>
        <el-table v-else :data="lowStockItems" border>
          <el-table-column prop="name" label="商品名称" />
          <el-table-column prop="category" label="分类" />
          <el-table-column prop="quantity" label="当前库存" />
          <el-table-column prop="minStock" label="最低库存" />
          <el-table-column prop="unit" label="单位" />
          <el-table-column prop="actions" label="操作">
            <template #default="scope">
              <el-button type="primary" size="small" @click="createPurchaseOrder(scope.row)">生成采购单</el-button>
            </template>
          </el-table-column>
        </el-table>
      </div>
      
      <div class="warning-section">
        <h3>库存预警商品</h3>
        <div v-if="warningItems.length === 0" class="empty-state">
          <el-empty description="暂无库存预警商品" />
        </div>
        <el-table v-else :data="warningItems" border>
          <el-table-column prop="name" label="商品名称" />
          <el-table-column prop="category" label="分类" />
          <el-table-column prop="quantity" label="当前库存" />
          <el-table-column prop="minStock" label="最低库存" />
          <el-table-column prop="unit" label="单位" />
          <el-table-column prop="actions" label="操作">
            <template #default="scope">
              <el-button type="warning" size="small" @click="createPurchaseOrder(scope.row)">生成采购单</el-button>
            </template>
          </el-table-column>
        </el-table>
      </div>
    </div>
    
    <!-- 采购申请 -->
    <div v-else-if="currentModule === 'purchase'" class="purchase-list">
      <div class="section-header">
        <h2>采购申请</h2>
        <el-button type="primary" size="small" @click="loadPurchaseOrders" :loading="loading">
          <el-icon><Refresh /></el-icon> 刷新
        </el-button>
      </div>
      
      <!-- 新增采购申请按钮 -->
      <el-button type="primary" @click="showAddPurchaseModal = true" style="margin-bottom: 20px;">新增采购申请</el-button>
      
      <!-- 采购单列表 -->
      <div v-if="purchaseOrders.length === 0" class="empty-state">
        <el-empty description="暂无采购申请" />
      </div>
      <el-table v-else :data="purchaseOrders" border>
        <el-table-column prop="id" label="采购单号" />
        <el-table-column prop="items" label="采购商品">
          <template #default="scope">
            <ul>
              <li v-for="(item, index) in scope.row.items" :key="index">
                {{ item.name }} x {{ item.quantity }}{{ item.unit }}
              </li>
            </ul>
          </template>
        </el-table-column>
        <el-table-column prop="totalAmount" label="预估金额">
          <template #default="scope">¥{{ scope.row.totalAmount.toLocaleString() }}</template>
        </el-table-column>
        <el-table-column prop="status" label="状态">
          <template #default="scope">
            <el-tag :type="getPurchaseStatusType(scope.row.status)">
              {{ getPurchaseStatusLabel(scope.row.status) }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="createTime" label="申请时间" />
        <el-table-column prop="applicant" label="申请人" />
        <el-table-column prop="actions" label="操作">
          <template #default="scope">
            <el-button size="small" @click="viewPurchaseOrder(scope.row)">查看详情</el-button>
            <el-button v-if="scope.row.status === 'pending'" size="small" type="danger" @click="cancelPurchaseOrder(scope.row)">取消</el-button>
          </template>
        </el-table-column>
      </el-table>
    </div>
    
    <!-- 新增采购申请弹窗 -->
    <el-dialog title="新增采购申请" v-model="showAddPurchaseModal" width="600px">
      <el-form :model="purchaseForm" label-width="100px">
        <el-form-item label="采购商品">
          <el-select v-model="purchaseForm.itemId" placeholder="请选择商品">
            <el-option v-for="item in allLowStockItems" :key="item.id" :label="item.name" :value="item.id" />
          </el-select>
        </el-form-item>
        <el-form-item label="采购数量">
          <el-input-number v-model="purchaseForm.quantity" :min="1" />
        </el-form-item>
        <el-form-item label="预估单价">
          <el-input v-model="purchaseForm.unitPrice" type="number" prefix="¥" />
        </el-form-item>
        <el-form-item label="备注">
          <el-input v-model="purchaseForm.remark" type="textarea" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="showAddPurchaseModal = false">取消</el-button>
        <el-button type="primary" @click="submitPurchaseOrder">提交申请</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, computed, onMounted, watch } from 'vue'
import { useRoute } from 'vue-router'
import { ElMessage } from 'element-plus'
import { Refresh } from '@element-plus/icons-vue'
import { api } from '../utils/api'

const route = useRoute()

const loading = ref(false)

const currentModule = computed(() => {
  const path = route.path
  if (path.includes('/inventory/replenish')) return 'replenish'
  if (path.includes('/inventory/purchase')) return 'purchase'
  return 'list'
})

const searchForm = reactive({
  name: '',
  status: ''
})

const inventoryList = ref([])
const currentPage = ref(1)
const pageSize = ref(10)
const total = ref(0)

const lowStockItems = ref([])
const warningItems = ref([])
const lowStockCount = ref(0)
const warningCount = ref(0)

const purchaseOrders = ref([])
const showAddPurchaseModal = ref(false)
const purchaseForm = reactive({
  itemId: '',
  quantity: 1,
  unitPrice: 0,
  remark: ''
})

const allLowStockItems = computed(() => {
  return inventoryList.value.filter(item => item.quantity <= item.minStock * 1.5)
})

const getStockStatusType = (item) => {
  if (item.quantity <= item.minStock) return 'danger'
  if (item.quantity <= item.minStock * 1.5) return 'warning'
  return 'success'
}

const getStockStatusLabel = (item) => {
  if (item.quantity <= item.minStock) return '紧缺'
  if (item.quantity <= item.minStock * 1.5) return '预警'
  return '正常'
}

const purchaseStatusMap = {
  pending: '待审批',
  approved: '已批准',
  purchased: '已采购',
  completed: '已完成',
  cancelled: '已取消'
}

const purchaseStatusTypeMap = {
  pending: 'warning',
  approved: 'info',
  purchased: 'primary',
  completed: 'success',
  cancelled: 'danger'
}

const getPurchaseStatusLabel = (status) => purchaseStatusMap[status] || status
const getPurchaseStatusType = (status) => purchaseStatusTypeMap[status] || 'info'

const loadInventoryList = async () => {
  loading.value = true
  try {
    const response = await api.restaurant.inventory.getInventory(currentPage.value, pageSize.value, searchForm.name)
    console.log('库存列表API返回:', response)
    inventoryList.value = response.data || response.items || []
    total.value = response.total || inventoryList.value.length
  } catch (error) {
    console.error('获取库存列表失败:', error)
    ElMessage.error('获取库存列表失败')
    inventoryList.value = []
    total.value = 0
  } finally {
    loading.value = false
    if (currentModule.value === 'replenish') {
      loadReplenishData()
    }
  }
}

const loadReplenishData = () => {
  lowStockItems.value = inventoryList.value.filter(item => item.quantity <= item.minStock)
  warningItems.value = inventoryList.value.filter(item => item.quantity > item.minStock && item.quantity <= item.minStock * 1.5)
  lowStockCount.value = lowStockItems.value.length
  warningCount.value = warningItems.value.length
}

const loadPurchaseOrders = async () => {
  loading.value = true
  try {
    const response = await api.restaurant.inventory.getPurchaseOrders()
    console.log('采购订单API返回:', response)
    purchaseOrders.value = response.data || response.items || []
  } catch (error) {
    console.error('获取采购订单失败:', error)
    ElMessage.error('获取采购订单失败')
    purchaseOrders.value = []
  } finally {
    loading.value = false
  }
}

const searchInventory = () => {
  currentPage.value = 1
  loadInventoryList()
}

const handleSizeChange = (val) => {
  pageSize.value = val
  loadInventoryList()
}

const handleCurrentChange = (val) => {
  currentPage.value = val
  loadInventoryList()
}

const editInventory = (item) => {
  ElMessage.info(`编辑库存: ${item.name}`)
}

const replenishInventory = (item) => {
  ElMessage.info(`补货: ${item.name}`)
}

const createPurchaseOrder = (item) => {
  purchaseForm.itemId = item.id
  purchaseForm.quantity = Math.max(item.minStock * 2 - item.quantity, 10)
  purchaseForm.unitPrice = 0
  purchaseForm.remark = ''
  showAddPurchaseModal.value = true
}

const submitPurchaseOrder = () => {
  if (!purchaseForm.itemId) {
    ElMessage.warning('请选择采购商品')
    return
  }
  showAddPurchaseModal.value = false
  ElMessage.success('采购申请已提交')
  loadPurchaseOrders()
}

const viewPurchaseOrder = (order) => {
  ElMessage.info(`查看采购单: ${order.id}`)
}

const cancelPurchaseOrder = (order) => {
  order.status = 'cancelled'
  ElMessage.success('采购单已取消')
}

const loadCurrentModuleData = () => {
  if (currentModule.value === 'list') {
    loadInventoryList()
  } else if (currentModule.value === 'replenish') {
    loadInventoryList()
  } else if (currentModule.value === 'purchase') {
    loadPurchaseOrders()
  }
}

onMounted(() => {
  loadCurrentModuleData()
})

watch(currentModule, () => {
  loadCurrentModuleData()
})

watch(inventoryList, () => {
  if (currentModule.value === 'replenish') {
    loadReplenishData()
  }
})
</script>

<style scoped>
.inventory-container {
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

.section-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 20px;
}

.section-header h2 {
  margin: 0;
  font-size: 20px;
  color: #333;
}

h2 {
  margin-bottom: 20px;
  font-size: 20px;
  color: #333;
}

.search-form {
  margin-bottom: 20px;
}

.stats-cards {
  display: flex;
  gap: 20px;
  margin-bottom: 30px;
  flex-wrap: wrap;
}

.stat-card {
  flex: 1;
  min-width: 150px;
  background: #fff;
  padding: 20px;
  border-radius: 8px;
  text-align: center;
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.1);
  transition: all 0.3s ease;
}

.stat-card:hover {
  transform: translateY(-3px);
  box-shadow: 0 4px 16px rgba(0, 0, 0, 0.15);
}

.stat-card.warning {
  border-left: 4px solid #e6a23c;
}

.stat-value {
  font-size: 36px;
  font-weight: bold;
  color: #303133;
  margin-bottom: 8px;
}

.stat-label {
  font-size: 14px;
  color: #909399;
}

.warning-section {
  background: #fff;
  padding: 20px;
  border-radius: 8px;
  margin-bottom: 20px;
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.1);
}

.warning-section h3 {
  font-size: 16px;
  color: #606266;
  margin-bottom: 15px;
}

.empty-state {
  padding: 40px;
  text-align: center;
}

@media screen and (max-width: 768px) {
  .stats-cards {
    flex-direction: column;
  }
  
  .stat-card {
    min-width: auto;
  }
}
</style>
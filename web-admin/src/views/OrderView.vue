<template>
  <div class="order-container">
    <!-- 加载状态 -->
    <div v-if="loading" class="loading-overlay">
      <el-spinner size="large" />
      <span>加载中...</span>
    </div>

    <!-- 订单列表 -->
    <div v-if="currentModule === 'list'" class="order-list">
      <div class="section-header">
        <h2>订单列表</h2>
        <el-button type="primary" size="small" @click="searchOrders" :loading="loading">
          <el-icon><Refresh /></el-icon> 刷新
        </el-button>
      </div>
      
      <!-- 搜索栏 -->
      <el-form :inline="true" class="search-form">
        <el-form-item label="订单号">
          <el-input v-model="searchForm.orderNo" placeholder="请输入订单号" />
        </el-form-item>
        <el-form-item label="状态">
          <el-select v-model="searchForm.status" placeholder="请选择">
            <el-option label="全部" value="" />
            <el-option label="待处理" value="pending" />
            <el-option label="已接单" value="accepted" />
            <el-option label="制作中" value="cooking" />
            <el-option label="已完成" value="completed" />
            <el-option label="已取消" value="cancelled" />
          </el-select>
        </el-form-item>
        <el-form-item>
          <el-button type="primary" @click="searchOrders">搜索</el-button>
        </el-form-item>
      </el-form>
      
      <!-- 订单表格 -->
      <div v-if="orderList.length === 0" class="empty-state">
        <el-empty description="暂无订单数据" />
      </div>
      <el-table v-else :data="orderList" border>
        <el-table-column prop="id" label="订单号" />
        <el-table-column prop="customerName" label="顾客姓名" />
        <el-table-column prop="phone" label="联系电话" />
        <el-table-column prop="totalAmount" label="订单金额">
          <template #default="scope">¥{{ scope.row.totalAmount.toLocaleString() }}</template>
        </el-table-column>
        <el-table-column prop="status" label="状态">
          <template #default="scope">
            <el-tag :type="getStatusType(scope.row.status)">
              {{ getStatusLabel(scope.row.status) }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="createTime" label="下单时间" />
        <el-table-column prop="actions" label="操作">
          <template #default="scope">
            <el-button size="small" @click="viewOrder(scope.row)">查看</el-button>
            <el-button v-if="scope.row.status === 'pending'" size="small" type="primary" @click="acceptOrder(scope.row)">接单</el-button>
            <el-button v-if="scope.row.status === 'accepted'" size="small" type="success" @click="startCooking(scope.row)">开始制作</el-button>
            <el-button v-if="scope.row.status === 'cooking'" size="small" type="success" @click="completeOrder(scope.row)">完成</el-button>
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
    
    <!-- 订单处理 -->
    <div v-else-if="currentModule === 'handle'" class="order-handle">
      <div class="section-header">
        <h2>订单处理</h2>
        <el-button type="primary" size="small" @click="refreshHandleData" :loading="loading">
          <el-icon><Refresh /></el-icon> 刷新
        </el-button>
      </div>
      <div class="stats-cards">
        <div class="stat-card warning">
          <div class="stat-value">{{ pendingCount }}</div>
          <div class="stat-label">待处理订单</div>
        </div>
        <div class="stat-card">
          <div class="stat-value">{{ acceptedCount }}</div>
          <div class="stat-label">已接单</div>
        </div>
        <div class="stat-card">
          <div class="stat-value">{{ cookingCount }}</div>
          <div class="stat-label">制作中</div>
        </div>
        <div class="stat-card success">
          <div class="stat-value">{{ todayCompleted }}</div>
          <div class="stat-label">今日完成</div>
        </div>
      </div>
      
      <!-- 待处理订单列表 -->
      <div class="pending-section">
        <h3>待处理订单</h3>
        <div v-if="pendingOrders.length === 0" class="empty-state">
          <el-empty description="暂无待处理订单" />
        </div>
        <div v-else class="order-cards">
          <el-card v-for="order in pendingOrders" :key="order.id" class="order-card">
            <div class="order-header">
              <span class="order-no">订单号: {{ order.id }}</span>
              <el-tag type="warning">待处理</el-tag>
            </div>
            <div class="order-info">
              <p><span>顾客:</span> {{ order.customerName }}</p>
              <p><span>电话:</span> {{ order.phone }}</p>
              <p><span>金额:</span> ¥{{ order.totalAmount.toLocaleString() }}</p>
              <p><span>时间:</span> {{ order.createTime }}</p>
            </div>
            <div class="order-items">
              <p><span>菜品:</span></p>
              <ul>
                <li v-for="(item, index) in order.items" :key="index">
                  {{ item.name }} x {{ item.quantity }}
                </li>
              </ul>
            </div>
            <div class="order-actions">
              <el-button type="primary" @click="acceptOrder(order)">接单</el-button>
            </div>
          </el-card>
        </div>
      </div>
    </div>
    
    <!-- 订单统计 -->
    <div v-else-if="currentModule === 'statistics'" class="order-statistics">
      <div class="section-header">
        <h2>订单统计</h2>
        <el-button type="primary" size="small" @click="loadOrderStats" :loading="loading">
          <el-icon><Refresh /></el-icon> 刷新
        </el-button>
      </div>
      
      <!-- 统计卡片 -->
      <div class="stats-cards">
        <div class="stat-card">
          <div class="stat-value">{{ stats.totalOrders }}</div>
          <div class="stat-label">总订单数</div>
        </div>
        <div class="stat-card success">
          <div class="stat-value">¥{{ stats.totalRevenue.toLocaleString() }}</div>
          <div class="stat-label">总收入</div>
        </div>
        <div class="stat-card warning">
          <div class="stat-value">{{ stats.averageOrder }}</div>
          <div class="stat-label">客单价</div>
        </div>
        <div class="stat-card">
          <div class="stat-value">{{ stats.completionRate }}%</div>
          <div class="stat-label">完成率</div>
        </div>
      </div>
      
      <!-- 订单趋势 -->
      <div class="chart-section">
        <h3>近7日订单趋势</h3>
        <div v-if="orderTrend.length === 0" class="empty-state">
          <el-empty description="暂无数据" />
        </div>
        <el-table v-else :data="orderTrend" border>
          <el-table-column prop="date" label="日期" />
          <el-table-column prop="orders" label="订单数" />
          <el-table-column prop="revenue" label="收入(元)" />
        </el-table>
      </div>
      
      <!-- 菜品销量排行 -->
      <div class="chart-section">
        <h3>菜品销量排行</h3>
        <div v-if="dishSalesRank.length === 0" class="empty-state">
          <el-empty description="暂无数据" />
        </div>
        <el-table v-else :data="dishSalesRank" border>
          <el-table-column prop="rank" label="排名" />
          <el-table-column prop="name" label="菜品名称" />
          <el-table-column prop="sales" label="销量" />
          <el-table-column prop="revenue" label="收入(元)" />
        </el-table>
      </div>
    </div>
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
  if (path.includes('/orders/handle')) return 'handle'
  if (path.includes('/orders/statistics')) return 'statistics'
  return 'list'
})

const searchForm = reactive({
  orderNo: '',
  status: ''
})

const orderList = ref([])
const pendingOrders = ref([])
const currentPage = ref(1)
const pageSize = ref(10)
const total = ref(0)

const pendingCount = ref(0)
const acceptedCount = ref(0)
const cookingCount = ref(0)
const todayCompleted = ref(0)

const stats = reactive({
  totalOrders: 0,
  totalRevenue: 0,
  averageOrder: 0,
  completionRate: 0
})

const orderTrend = ref([])
const dishSalesRank = ref([])

const statusMap = {
  pending: '待处理',
  accepted: '已接单',
  cooking: '制作中',
  completed: '已完成',
  cancelled: '已取消'
}

const statusTypeMap = {
  pending: 'warning',
  accepted: 'info',
  cooking: 'primary',
  completed: 'success',
  cancelled: 'danger'
}

const getStatusLabel = (status) => statusMap[status] || status
const getStatusType = (status) => statusTypeMap[status] || 'info'

const loadOrderList = async () => {
  loading.value = true
  try {
    const response = await api.restaurant.orders.getOrders(currentPage.value, pageSize.value, searchForm.status, searchForm.orderNo)
    console.log('订单列表API返回:', response)
    orderList.value = response.data || response.items || []
    total.value = response.total || orderList.value.length
  } catch (error) {
    console.error('获取订单列表失败:', error)
    ElMessage.error('获取订单列表失败')
    orderList.value = []
    total.value = 0
  } finally {
    loading.value = false
    if (currentModule.value === 'handle') {
      loadStats()
    }
  }
}

const loadPendingOrders = async () => {
  try {
    const response = await api.restaurant.orders.getOrders(1, 50, 'pending')
    pendingOrders.value = response.data || response.items || []
  } catch (error) {
    console.error('获取待处理订单失败:', error)
    ElMessage.error('获取待处理订单失败')
    pendingOrders.value = []
  }
}

const loadOrderStats = async () => {
  loading.value = true
  try {
    const response = await api.statistics.getOperationStats()
    console.log('订单统计API返回:', response)
    stats.totalOrders = response.totalOrders || response.total_orders || 0
    stats.totalRevenue = response.totalRevenue || response.total_revenue || 0
    stats.averageOrder = response.averageOrder || response.average_order || (stats.totalOrders > 0 ? Math.round(stats.totalRevenue / stats.totalOrders) : 0)
    stats.completionRate = response.completionRate || response.conversion_rate || 0
    
    if (response.orderTrend && Array.isArray(response.orderTrend)) {
      orderTrend.value = response.orderTrend.map(item => ({
        date: item.date || item.day || '',
        orders: item.orders || item.count || 0,
        revenue: item.revenue || item.value || 0
      }))
    } else {
      orderTrend.value = []
    }
    
    if (response.dishSalesRank && Array.isArray(response.dishSalesRank)) {
      dishSalesRank.value = response.dishSalesRank.map((item, index) => ({
        rank: index + 1,
        name: item.name || item.dish_name || '未知',
        sales: item.sales || item.count || 0,
        revenue: item.revenue || item.value || 0
      }))
    } else {
      dishSalesRank.value = []
    }
  } catch (error) {
    console.error('获取订单统计失败:', error)
    ElMessage.error('获取订单统计失败')
    stats.totalOrders = 0
    stats.totalRevenue = 0
    stats.averageOrder = 0
    stats.completionRate = 0
    orderTrend.value = []
    dishSalesRank.value = []
  } finally {
    loading.value = false
  }
}

const loadStats = () => {
  pendingCount.value = pendingOrders.value.length
  acceptedCount.value = orderList.value.filter(o => o.status === 'accepted').length
  cookingCount.value = orderList.value.filter(o => o.status === 'cooking').length
  todayCompleted.value = orderList.value.filter(o => o.status === 'completed' && o.createTime.includes(new Date().toISOString().split('T')[0])).length
}

const searchOrders = () => {
  currentPage.value = 1
  loadOrderList()
}

const handleSizeChange = (val) => {
  pageSize.value = val
  loadOrderList()
}

const handleCurrentChange = (val) => {
  currentPage.value = val
  loadOrderList()
}

const viewOrder = (order) => {
  ElMessage.info(`查看订单: ${order.id}`)
}

const acceptOrder = (order) => {
  order.status = 'accepted'
  ElMessage.success('接单成功')
  loadPendingOrders()
  loadOrderList()
}

const startCooking = (order) => {
  order.status = 'cooking'
  ElMessage.success('开始制作')
  loadOrderList()
}

const completeOrder = (order) => {
  order.status = 'completed'
  ElMessage.success('订单完成')
  loadOrderList()
}

const refreshHandleData = () => {
  loadPendingOrders()
  loadOrderList()
}

const loadCurrentModuleData = () => {
  if (currentModule.value === 'list') {
    loadOrderList()
  } else if (currentModule.value === 'handle') {
    loadPendingOrders()
    loadOrderList()
  } else if (currentModule.value === 'statistics') {
    loadOrderStats()
  }
}

onMounted(() => {
  loadCurrentModuleData()
})

watch(currentModule, () => {
  loadCurrentModuleData()
})
</script>

<style scoped>
.order-container {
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

.stat-card.success {
  border-left: 4px solid #67c23a;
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

.order-cards {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(400px, 1fr));
  gap: 20px;
}

.order-card {
  margin-bottom: 0;
}

.order-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 15px;
}

.order-no {
  font-weight: bold;
  color: #303133;
}

.order-info p {
  margin-bottom: 8px;
  font-size: 14px;
}

.order-info span {
  color: #909399;
  margin-right: 8px;
}

.order-items {
  margin: 15px 0;
  padding-top: 15px;
  border-top: 1px solid #f0f0f0;
}

.order-items p {
  margin-bottom: 10px;
}

.order-items ul {
  list-style: none;
  padding: 0;
  margin: 0;
}

.order-items li {
  padding: 5px 0;
  border-bottom: 1px dashed #f0f0f0;
}

.order-actions {
  margin-top: 15px;
  text-align: right;
}

.chart-section {
  background: #fff;
  padding: 20px;
  border-radius: 8px;
  margin-bottom: 20px;
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.1);
}

.chart-section h3 {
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
  
  .order-cards {
    grid-template-columns: 1fr;
  }
}
</style>
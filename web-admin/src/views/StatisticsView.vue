<template>
  <div class="statistics-container">
    <!-- 加载状态 -->
    <div v-if="loading" class="loading-overlay">
      <el-spinner size="large" />
      <span>加载中...</span>
    </div>

    <!-- 工单统计 -->
    <div v-if="currentModule === 'ticket'" class="ticket-statistics">
      <div class="section-header">
        <h2>工单统计</h2>
        <div class="header-actions">
          <el-button type="primary" size="small" @click="refreshTicketStats" :loading="loading">
            <el-icon><Refresh /></el-icon> 刷新
          </el-button>
          <el-button type="success" size="small" @click="exportTicketStats" :loading="loading">
            <el-icon><Download /></el-icon> 导出Excel
          </el-button>
        </div>
      </div>
      
      <!-- 统计卡片 -->
      <div class="stats-cards">
        <div class="stat-card">
          <div class="stat-value">{{ ticketStats.total }}</div>
          <div class="stat-label">总工单数</div>
        </div>
        <div class="stat-card success">
          <div class="stat-value">{{ ticketStats.completed }}</div>
          <div class="stat-label">已完成</div>
        </div>
        <div class="stat-card warning">
          <div class="stat-value">{{ ticketStats.pending }}</div>
          <div class="stat-label">待处理</div>
        </div>
        <div class="stat-card">
          <div class="stat-value">{{ ticketStats.completionRate }}%</div>
          <div class="stat-label">完成率</div>
        </div>
      </div>
      
      <!-- 数据来源分布卡片 -->
      <div class="stats-cards">
        <div class="stat-card source-photo">
          <div class="stat-value">{{ ticketStats.photoReport || 0 }}</div>
          <div class="stat-label">随手拍数据</div>
        </div>
        <div class="stat-card source-reservation">
          <div class="stat-value">{{ ticketStats.reservation || 0 }}</div>
          <div class="stat-label">预约数据</div>
        </div>
        <div class="stat-card source-maintenance">
          <div class="stat-value">{{ ticketStats.maintenance || 0 }}</div>
          <div class="stat-label">物业维修数据</div>
        </div>
      </div>
      
      <!-- 工单类型分布 -->
      <div class="chart-section">
        <h3>工单类型分布</h3>
        <div v-if="ticketTypeStats.length === 0" class="empty-state">
          <el-empty description="暂无数据" />
        </div>
        <el-table v-else :data="ticketTypeStats" border>
          <el-table-column prop="type" label="工单类型" />
          <el-table-column prop="count" label="数量" />
          <el-table-column prop="percentage" label="占比" />
        </el-table>
      </div>
      
      <!-- 状态分布 -->
      <div class="chart-section">
        <h3>工单状态分布</h3>
        <div v-if="ticketStatusStats.length === 0" class="empty-state">
          <el-empty description="暂无数据" />
        </div>
        <el-table v-else :data="ticketStatusStats" border>
          <el-table-column prop="status" label="状态" />
          <el-table-column prop="count" label="数量" />
          <el-table-column prop="percentage" label="占比" />
        </el-table>
      </div>
      
      <!-- 数据来源分布 -->
      <div class="chart-section">
        <h3>数据来源分布</h3>
        <div v-if="ticketSourceStats.length === 0" class="empty-state">
          <el-empty description="暂无数据" />
        </div>
        <el-table v-else :data="ticketSourceStats" border>
          <el-table-column prop="source" label="数据来源" />
          <el-table-column prop="count" label="数量" />
          <el-table-column prop="percentage" label="占比" />
        </el-table>
      </div>
    </div>
    
    <!-- 用户统计 -->
    <div v-else-if="currentModule === 'user'" class="user-statistics">
      <div class="section-header">
        <h2>用户统计</h2>
        <div class="header-actions">
          <el-button type="primary" size="small" @click="refreshUserStats" :loading="loading">
            <el-icon><Refresh /></el-icon> 刷新
          </el-button>
          <el-button type="success" size="small" @click="exportUserStats" :loading="loading">
            <el-icon><Download /></el-icon> 导出Excel
          </el-button>
        </div>
      </div>
      
      <!-- 统计卡片 -->
      <div class="stats-cards">
        <div class="stat-card">
          <div class="stat-value">{{ userStats.total }}</div>
          <div class="stat-label">总用户数</div>
        </div>
        <div class="stat-card success">
          <div class="stat-value">{{ userStats.active }}</div>
          <div class="stat-label">活跃用户</div>
        </div>
        <div class="stat-card warning">
          <div class="stat-value">{{ userStats.newToday }}</div>
          <div class="stat-label">今日新增</div>
        </div>
        <div class="stat-card">
          <div class="stat-value">{{ userStats.activeRate }}%</div>
          <div class="stat-label">活跃率</div>
        </div>
      </div>
      
      <!-- 角色分布 -->
      <div class="chart-section">
        <h3>用户角色分布</h3>
        <div v-if="userRoleStats.length === 0" class="empty-state">
          <el-empty description="暂无数据" />
        </div>
        <el-table v-else :data="userRoleStats" border>
          <el-table-column prop="role" label="角色" />
          <el-table-column prop="count" label="数量" />
          <el-table-column prop="percentage" label="占比" />
        </el-table>
      </div>
      
      <!-- 注册趋势 -->
      <div class="chart-section">
        <h3>近7日注册趋势</h3>
        <div v-if="userRegisterTrend.length === 0" class="empty-state">
          <el-empty description="暂无数据" />
        </div>
        <el-table v-else :data="userRegisterTrend" border>
          <el-table-column prop="date" label="日期" />
          <el-table-column prop="count" label="注册人数" />
        </el-table>
      </div>
    </div>
    
    <!-- 运营报表 -->
    <div v-else-if="currentModule === 'operation'" class="operation-statistics">
      <div class="section-header">
        <h2>运营报表</h2>
        <div class="header-actions">
          <el-button type="primary" size="small" @click="refreshOperationStats" :loading="loading">
            <el-icon><Refresh /></el-icon> 刷新
          </el-button>
          <el-button type="success" size="small" @click="exportOperationStats" :loading="loading">
            <el-icon><Download /></el-icon> 导出Excel
          </el-button>
        </div>
      </div>
      
      <!-- 统计卡片 -->
      <div class="stats-cards">
        <div class="stat-card">
          <div class="stat-value">{{ operationStats.totalOrders }}</div>
          <div class="stat-label">总订单数</div>
        </div>
        <div class="stat-card success">
          <div class="stat-value">¥{{ formatNumber(operationStats.totalRevenue) }}</div>
          <div class="stat-label">总收入</div>
        </div>
        <div class="stat-card warning">
          <div class="stat-value">¥{{ formatNumber(operationStats.averageOrder) }}</div>
          <div class="stat-label">客单价</div>
        </div>
        <div class="stat-card">
          <div class="stat-value">{{ operationStats.conversionRate }}%</div>
          <div class="stat-label">转化率</div>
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

<script setup>import { ref, reactive, onMounted, computed, watch } from 'vue';
import { useRoute } from 'vue-router';
import { ElMessage } from 'element-plus';
import { Refresh, Download } from '@element-plus/icons-vue';
import { api } from '../utils/api';
import * as XLSX from 'xlsx';
import { saveAs } from 'file-saver';
const route = useRoute();
const loading = ref(false);
const currentModule = computed(() => {
 const path = route.path;
 if (path.includes('/ticket'))
 return 'ticket';
 if (path.includes('/user'))
 return 'user';
 if (path.includes('/operation'))
 return 'operation';
 return 'ticket';
});
const ticketStats = reactive({
 total: 0,
 completed: 0,
 pending: 0,
 completionRate: 0,
 photoReport: 0,
 reservation: 0,
 maintenance: 0
});
const ticketTypeStats = ref([]);
const ticketStatusStats = ref([]);
const ticketSourceStats = ref([]);
const userStats = reactive({
 total: 0,
 active: 0,
 newToday: 0,
 activeRate: 0
});
const userRoleStats = ref([]);
const userRegisterTrend = ref([]);
const operationStats = reactive({
 totalOrders: 0,
 totalRevenue: 0,
 averageOrder: 0,
 conversionRate: 0
});
const orderTrend = ref([]);
const dishSalesRank = ref([]);
const formatNumber = (num) => {
 if (typeof num === 'number') {
 return num.toLocaleString();
 }
 return num;
};
const typeMap = {
 water: '水管维修',
 electricity: '电路维修',
 internet: '网络维修',
 gas: '燃气维修',
 appliance: '家电维修',
 repair: '综合维修',
 sanitation: '公共卫生',
 safety: '安全隐患',
 road_safety: '道路安全',
 greening: '绿化养护',
 equipment: '设备故障',
 noise: '噪音扰民',
 feature: '功能建议',
 content: '内容错误',
 experience: '使用体验',
 suggestion: '建议',
 complaint: '投诉',
 question: '咨询',
 other: '其他'
};

const mapTicketStats = (response) => {
 if (!response)
 return;
 ticketStats.total = response.total ?? response.stats?.total ?? 0;
 ticketStats.completed = response.completed ?? response.stats?.completed ?? 0;
 ticketStats.pending = response.pending ?? response.stats?.pending ?? 0;
 ticketStats.completionRate = response.completionRate ?? Math.round((ticketStats.completed / Math.max(ticketStats.total, 1)) * 100);
 
 ticketStats.photoReport = response.photoReport ?? response.photo_report ?? 0;
 ticketStats.reservation = response.reservation ?? response.reservation_count ?? 0;
 ticketStats.maintenance = response.maintenance ?? response.maintenance_count ?? 0;
 
 if (response.typeStats && Array.isArray(response.typeStats)) {
 ticketTypeStats.value = response.typeStats.map(item => ({
 type: typeMap[item.type] || item.type || item.name || '未知',
 count: item.count || 0,
 percentage: item.percentage || `${Math.round((item.count / Math.max(ticketStats.total, 1)) * 100)}%`
 }));
 }
 else if (response.by_type && Array.isArray(response.by_type)) {
 ticketTypeStats.value = response.by_type.map(item => ({
 type: typeMap[item.type] || item.type || item.name || '未知',
 count: item.count || 0,
 percentage: `${Math.round((item.count / Math.max(ticketStats.total, 1)) * 100)}%`
 }));
 }
 else if (response.items && Array.isArray(response.items)) {
 const typeCounts = {};
 response.items.forEach(item => {
 const type = item.type || item.category || 'other';
 typeCounts[type] = (typeCounts[type] || 0) + 1;
 });
 ticketTypeStats.value = Object.entries(typeCounts).map(([type, count]) => ({
 type: typeMap[type] || type || '未知',
 count,
 percentage: `${Math.round((count / Math.max(ticketStats.total, 1)) * 100)}%`
 })).sort((a, b) => b.count - a.count);
 }
 
 if (response.statusStats && Array.isArray(response.statusStats)) {
 ticketStatusStats.value = response.statusStats.map(item => ({
 status: item.status === 'completed' ? '已完成' : item.status === 'pending' ? '待处理' : item.status === 'processing' ? '处理中' : item.status === 'assigned' ? '已分配' : item.status === 'rejected' ? '已驳回' : item.status === 'cancelled' ? '已取消' : item.status || item.name || '未知',
 count: item.count || 0,
 percentage: item.percentage || `${Math.round((item.count / Math.max(ticketStats.total, 1)) * 100)}%`
 }));
 }
 else if (response.by_status && Array.isArray(response.by_status)) {
 ticketStatusStats.value = response.by_status.map(item => ({
 status: item.status === 'completed' ? '已完成' : item.status === 'pending' ? '待处理' : item.status === 'processing' ? '处理中' : item.status === 'assigned' ? '已分配' : item.status === 'rejected' ? '已驳回' : item.status === 'cancelled' ? '已取消' : item.status,
 count: item.count || 0,
 percentage: `${Math.round((item.count / Math.max(ticketStats.total, 1)) * 100)}%`
 }));
 }
 else if (response.items && Array.isArray(response.items)) {
 const statusCounts = {};
 response.items.forEach(item => {
 const status = item.status || 'unknown';
 statusCounts[status] = (statusCounts[status] || 0) + 1;
 });
 ticketStatusStats.value = Object.entries(statusCounts).map(([status, count]) => ({
 status: status === 'completed' ? '已完成' : status === 'pending' ? '待处理' : status === 'processing' ? '处理中' : status === 'assigned' ? '已分配' : status === 'rejected' ? '已驳回' : status === 'cancelled' ? '已取消' : status || '未知',
 count,
 percentage: `${Math.round((count / Math.max(ticketStats.total, 1)) * 100)}%`
})).sort((a, b) => b.count - a.count);
 }
 
 ticketSourceStats.value = [
 {
 source: '随手拍数据',
 count: ticketStats.photoReport,
 percentage: `${Math.round((ticketStats.photoReport / Math.max(ticketStats.total, 1)) * 100)}%`
 },
 {
 source: '预约数据',
 count: ticketStats.reservation,
 percentage: `${Math.round((ticketStats.reservation / Math.max(ticketStats.total, 1)) * 100)}%`
 },
 {
 source: '物业维修数据',
 count: ticketStats.maintenance,
 percentage: `${Math.round((ticketStats.maintenance / Math.max(ticketStats.total, 1)) * 100)}%`
 }
 ].filter(item => item.count > 0);
};
const loadTicketStats = async (showError = true) => {
 loading.value = true;
 try {
 const [problemFeedbacksResponse, reservationsResponse, feedbacksResponse] = await Promise.all([
 api.problemFeedbacks.getProblemFeedbacks({ limit: 100 }).catch(err => {
 console.error('获取物业维修数据失败:', err);
 return { items: [] };
 }),
 api.reservations.getAllReservations({ limit: 100 }).catch(err => {
 console.error('获取预约数据失败:', err);
 return { items: [] };
 }),
 api.feedbacks.getFeedbacks({ limit: 100 }).catch(err => {
 console.error('获取随手拍数据失败:', err);
 return { items: [] };
 })
 ]);
 
 console.log('物业维修数据:', problemFeedbacksResponse);
 console.log('预约数据:', reservationsResponse);
 console.log('随手拍数据:', feedbacksResponse);
 console.log('随手拍数据类型:', typeof feedbacksResponse);
 console.log('随手拍数据是否是数组:', Array.isArray(feedbacksResponse));
 console.log('随手拍数据键名:', Object.keys(feedbacksResponse || {}));
 console.log('随手拍数据items:', feedbacksResponse?.items);
 console.log('随手拍数据list:', feedbacksResponse?.list);
 console.log('随手拍数据total:', feedbacksResponse?.total);
 console.log('随手拍数据count:', feedbacksResponse?.count);
 
 const problemItems = problemFeedbacksResponse.items || [];
 const totalMaintenance = problemItems.length;
 const completedMaintenance = problemItems.filter(f => f.status === 'resolved' || f.status === 'closed' || f.status === 'completed').length;
 
 const reservationItems = reservationsResponse.items || [];
 const totalReservation = reservationItems.length;
 const completedReservation = reservationItems.filter(r => r.status === 'completed').length;
 
 let feedbackItems = [];
 if (Array.isArray(feedbacksResponse)) {
 feedbackItems = feedbacksResponse;
 } else if (feedbacksResponse?.items) {
 feedbackItems = feedbacksResponse.items;
 } else if (feedbacksResponse?.list) {
 feedbackItems = feedbacksResponse.list;
 }
 const totalPhotoReport = feedbacksResponse?.total || feedbacksResponse?.count || feedbackItems.length;
 const completedPhotoReport = feedbackItems.filter(f => f.status === 'completed' || f.status === 'resolved').length;
 console.log('处理后的随手拍数据:', feedbackItems);
 console.log('随手拍总数量:', totalPhotoReport);
 console.log('随手拍已完成数量:', completedPhotoReport);
 
 ticketStats.maintenance = totalMaintenance;
 ticketStats.reservation = totalReservation;
 ticketStats.photoReport = totalPhotoReport;
 
 ticketStats.total = totalMaintenance + totalReservation + totalPhotoReport;
 ticketStats.completed = completedMaintenance + completedReservation + completedPhotoReport;
 ticketStats.pending = ticketStats.total - ticketStats.completed;
 ticketStats.completionRate = ticketStats.total > 0 ? Math.round((ticketStats.completed / ticketStats.total) * 100) : 0;
 
 ticketSourceStats.value = [
 {
 source: '随手拍数据',
 count: ticketStats.photoReport,
 percentage: `${Math.round((ticketStats.photoReport / Math.max(ticketStats.total, 1)) * 100)}%`
 },
 {
 source: '预约数据',
 count: ticketStats.reservation,
 percentage: `${Math.round((ticketStats.reservation / Math.max(ticketStats.total, 1)) * 100)}%`
 },
 {
 source: '物业维修数据',
 count: ticketStats.maintenance,
 percentage: `${Math.round((ticketStats.maintenance / Math.max(ticketStats.total, 1)) * 100)}%`
 }
 ].filter(item => item.count > 0);
 
 const typeCounts = {};
 const statusCounts = {};
 
 reservationItems.forEach(item => {
 typeCounts['预约'] = (typeCounts['预约'] || 0) + 1;
 const status = item.status === 'completed' ? '已完成' : item.status === 'pending' || item.status === 'waiting' ? '待处理' : item.status === 'confirmed' ? '已确认' : item.status === 'cancelled' ? '已取消' : item.status || '其他';
 statusCounts[status] = (statusCounts[status] || 0) + 1;
 });
 
 problemItems.forEach(item => {
 const type = item.type ? typeMap[item.type] || item.type : '物业维修';
 typeCounts[type] = (typeCounts[type] || 0) + 1;
 const status = item.status === 'completed' || item.status === 'resolved' ? '已完成' : item.status === 'pending' || item.status === 'submitted' ? '待处理' : item.status === 'processing' ? '处理中' : item.status === 'assigned' ? '已分配' : item.status === 'rejected' ? '已驳回' : item.status || '其他';
 statusCounts[status] = (statusCounts[status] || 0) + 1;
 });
 
 feedbackItems.forEach(item => {
 const type = item.feedback_type ? typeMap[item.feedback_type] || item.feedback_type : '随手拍';
 typeCounts[type] = (typeCounts[type] || 0) + 1;
 const status = item.status === 'completed' || item.status === 'resolved' ? '已完成' : item.status === 'pending' || item.status === 'submitted' ? '待处理' : item.status === 'processing' ? '处理中' : item.status === 'assigned' ? '已分配' : item.status || '其他';
 statusCounts[status] = (statusCounts[status] || 0) + 1;
 });
 
 ticketTypeStats.value = Object.entries(typeCounts).map(([type, count]) => ({
 type,
 count,
 percentage: `${Math.round((count / Math.max(ticketStats.total, 1)) * 100)}%`
 })).sort((a, b) => b.count - a.count);
 
 ticketStatusStats.value = Object.entries(statusCounts).map(([status, count]) => ({
 status,
 count,
 percentage: `${Math.round((count / Math.max(ticketStats.total, 1)) * 100)}%`
 })).sort((a, b) => b.count - a.count);
 }
 catch (error) {
 console.error('获取工单统计失败:', error);
 if (showError) {
 ElMessage.error('获取工单统计数据失败');
 }
 ticketStats.total = 0;
 ticketStats.completed = 0;
 ticketStats.pending = 0;
 ticketStats.completionRate = 0;
 ticketStats.photoReport = 0;
 ticketStats.reservation = 0;
 ticketStats.maintenance = 0;
 ticketTypeStats.value = [];
 ticketStatusStats.value = [];
 ticketSourceStats.value = [];
 }
 finally {
 loading.value = false;
 }
};
const mapUserStats = (response) => {
 if (!response)
 return;
 userStats.total = response.total ?? 0;
 userStats.active = response.active ?? 0;
 userStats.newToday = response.newToday ?? response.new_users_today ?? 0;
 userStats.activeRate = response.activeRate ?? Math.round((userStats.active / Math.max(userStats.total, 1)) * 100);
 if (response.roleStats && Array.isArray(response.roleStats)) {
 userRoleStats.value = response.roleStats.map(item => ({
 role: item.role || item.name || '未知',
 count: item.count || 0,
 percentage: item.percentage || `${((item.count / Math.max(userStats.total, 1)) * 100).toFixed(1)}%`
 }));
 }
 if (response.registerTrend && Array.isArray(response.registerTrend)) {
 userRegisterTrend.value = response.registerTrend.map(item => ({
 date: item.date || item.day || '',
 count: item.count || item.value || 0
 }));
 }
};
const loadUserStats = async (showError = true) => {
 loading.value = true;
 try {
 const response = await api.statistics.getUserStats();
 console.log('用户统计API返回:', response);
 mapUserStats(response);
 }
 catch (error) {
 console.error('获取用户统计失败:', error);
 if (showError) {
 ElMessage.error('获取用户统计数据失败');
 }
 userStats.total = 0;
 userStats.active = 0;
 userStats.newToday = 0;
 userStats.activeRate = 0;
 userRoleStats.value = [];
 userRegisterTrend.value = [];
 }
 finally {
 loading.value = false;
 }
};
const mapOperationStats = (response) => {
 if (!response)
 return;
 operationStats.totalOrders = response.totalOrders ?? response.total_orders ?? 0;
 operationStats.totalRevenue = response.totalRevenue ?? response.total_revenue ?? 0;
 operationStats.averageOrder = response.averageOrder ?? response.average_order ?? (operationStats.totalOrders > 0 ? Math.round(operationStats.totalRevenue / operationStats.totalOrders) : 0);
 operationStats.conversionRate = response.conversionRate ?? response.conversion_rate ?? 0;
 if (response.orderTrend && Array.isArray(response.orderTrend)) {
 orderTrend.value = response.orderTrend.map(item => ({
 date: item.date || item.day || '',
 orders: item.orders || item.count || 0,
 revenue: item.revenue || item.value || 0
 }));
 }
 if (response.dishSalesRank && Array.isArray(response.dishSalesRank)) {
 dishSalesRank.value = response.dishSalesRank.map((item, index) => ({
 rank: index + 1,
 name: item.name || item.dish_name || '未知',
 sales: item.sales || item.count || 0,
 revenue: item.revenue || item.value || 0
 }));
 }
};
const loadOperationStats = async (showError = true) => {
 loading.value = true;
 try {
 const response = await api.statistics.getOperationStats();
 console.log('运营报表API返回:', response);
 mapOperationStats(response);
 }
 catch (error) {
 console.error('获取运营报表失败:', error);
 if (showError) {
 ElMessage.error('获取运营报表数据失败');
 }
 operationStats.totalOrders = 0;
 operationStats.totalRevenue = 0;
 operationStats.averageOrder = 0;
 operationStats.conversionRate = 0;
 orderTrend.value = [];
 dishSalesRank.value = [];
 }
 finally {
 loading.value = false;
 }
};
const refreshTicketStats = () => {
 loadTicketStats();
};
const refreshUserStats = () => {
 loadUserStats();
};
const refreshOperationStats = () => {
 loadOperationStats();
};
onMounted(() => {
 loadCurrentModuleData();
});
watch(currentModule, () => {
 loadCurrentModuleData();
});
const loadCurrentModuleData = () => {
 if (currentModule.value === 'ticket') {
 loadTicketStats();
 }
 else if (currentModule.value === 'user') {
 loadUserStats();
 }
 else if (currentModule.value === 'operation') {
 loadOperationStats();
 }
};

const exportToExcel = (data, sheetName, fileName) => {
 const worksheet = XLSX.utils.json_to_sheet(data);
 const workbook = XLSX.utils.book_new();
 XLSX.utils.book_append_sheet(workbook, worksheet, sheetName);
 const excelBuffer = XLSX.write(workbook, { bookType: 'xlsx', type: 'array' });
 const blob = new Blob([excelBuffer], { type: 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet' });
 saveAs(blob, `${fileName}.xlsx`);
};

const exportTicketStats = () => {
 const summaryData = [
 { 指标: '总工单数', 值: ticketStats.total },
 { 指标: '已完成', 值: ticketStats.completed },
 { 指标: '待处理', 值: ticketStats.pending },
 { 指标: '完成率', 值: `${ticketStats.completionRate}%` },
 { 指标: '随手拍数据', 值: ticketStats.photoReport },
 { 指标: '预约数据', 值: ticketStats.reservation },
 { 指标: '物业维修数据', 值: ticketStats.maintenance }
 ];
 
 const typeData = [
 { '工单类型': '类型', '数量': '数量', '占比': '占比' },
 ...ticketTypeStats.value.map(item => ({ '工单类型': item.type, '数量': item.count, '占比': item.percentage }))
 ];
 
 const statusData = [
 { '状态': '状态', '数量': '数量', '占比': '占比' },
 ...ticketStatusStats.value.map(item => ({ '状态': item.status, '数量': item.count, '占比': item.percentage }))
 ];
 
 const sourceData = [
 { '数据来源': '数据来源', '数量': '数量', '占比': '占比' },
 ...ticketSourceStats.value.map(item => ({ '数据来源': item.source, '数量': item.count, '占比': item.percentage }))
 ];

 const workbook = XLSX.utils.book_new();
 XLSX.utils.book_append_sheet(workbook, XLSX.utils.json_to_sheet(summaryData), '统计摘要');
 XLSX.utils.book_append_sheet(workbook, XLSX.utils.json_to_sheet(typeData), '工单类型分布');
 XLSX.utils.book_append_sheet(workbook, XLSX.utils.json_to_sheet(statusData), '工单状态分布');
 XLSX.utils.book_append_sheet(workbook, XLSX.utils.json_to_sheet(sourceData), '数据来源分布');
 
 const excelBuffer = XLSX.write(workbook, { bookType: 'xlsx', type: 'array' });
 const blob = new Blob([excelBuffer], { type: 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet' });
 saveAs(blob, `工单统计_${new Date().toLocaleDateString('zh-CN').replace(/\//g, '-')}.xlsx`);
 ElMessage.success('工单统计数据导出成功');
};

const exportUserStats = () => {
 const summaryData = [
 { 指标: '总用户数', 值: userStats.total },
 { 指标: '活跃用户', 值: userStats.active },
 { 指标: '今日新增', 值: userStats.newToday },
 { 指标: '活跃率', 值: `${userStats.activeRate}%` }
 ];
 
 const roleData = [
 { '角色': '角色', '数量': '数量', '占比': '占比' },
 ...userRoleStats.value.map(item => ({ '角色': item.role, '数量': item.count, '占比': item.percentage }))
 ];
 
 const trendData = [
 { '日期': '日期', '注册人数': '注册人数' },
 ...userRegisterTrend.value.map(item => ({ '日期': item.date, '注册人数': item.count }))
 ];

 const workbook = XLSX.utils.book_new();
 XLSX.utils.book_append_sheet(workbook, XLSX.utils.json_to_sheet(summaryData), '统计摘要');
 XLSX.utils.book_append_sheet(workbook, XLSX.utils.json_to_sheet(roleData), '角色分布');
 XLSX.utils.book_append_sheet(workbook, XLSX.utils.json_to_sheet(trendData), '注册趋势');
 
 const excelBuffer = XLSX.write(workbook, { bookType: 'xlsx', type: 'array' });
 const blob = new Blob([excelBuffer], { type: 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet' });
 saveAs(blob, `用户统计_${new Date().toLocaleDateString('zh-CN').replace(/\//g, '-')}.xlsx`);
 ElMessage.success('用户统计数据导出成功');
};

const exportOperationStats = () => {
 const summaryData = [
 { 指标: '总订单数', 值: operationStats.totalOrders },
 { 指标: '总收入', 值: `¥${formatNumber(operationStats.totalRevenue)}` },
 { 指标: '客单价', 值: `¥${formatNumber(operationStats.averageOrder)}` },
 { 指标: '转化率', 值: `${operationStats.conversionRate}%` }
 ];
 
 const trendData = [
 { '日期': '日期', '订单数': '订单数', '收入(元)': '收入(元)' },
 ...orderTrend.value.map(item => ({ '日期': item.date, '订单数': item.orders, '收入(元)': item.revenue }))
 ];
 
 const salesData = [
 { '排名': '排名', '菜品名称': '菜品名称', '销量': '销量', '收入(元)': '收入(元)' },
 ...dishSalesRank.value.map(item => ({ '排名': item.rank, '菜品名称': item.name, '销量': item.sales, '收入(元)': item.revenue }))
 ];

 const workbook = XLSX.utils.book_new();
 XLSX.utils.book_append_sheet(workbook, XLSX.utils.json_to_sheet(summaryData), '统计摘要');
 XLSX.utils.book_append_sheet(workbook, XLSX.utils.json_to_sheet(trendData), '订单趋势');
 XLSX.utils.book_append_sheet(workbook, XLSX.utils.json_to_sheet(salesData), '菜品销量排行');
 
 const excelBuffer = XLSX.write(workbook, { bookType: 'xlsx', type: 'array' });
 const blob = new Blob([excelBuffer], { type: 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet' });
 saveAs(blob, `运营报表_${new Date().toLocaleDateString('zh-CN').replace(/\//g, '-')}.xlsx`);
 ElMessage.success('运营报表数据导出成功');
};
</script>

<style scoped>
.statistics-container {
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

.header-actions {
  display: flex;
  gap: 10px;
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

.stat-card.source-photo {
  border-left: 4px solid #409eff;
  background: linear-gradient(135deg, #e8f4fd 0%, #fff 100%);
}

.stat-card.source-reservation {
  border-left: 4px solid #67c23a;
  background: linear-gradient(135deg, #f0f9eb 0%, #fff 100%);
}

.stat-card.source-maintenance {
  border-left: 4px solid #e6a23c;
  background: linear-gradient(135deg, #fdf6ec 0%, #fff 100%);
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
  
  .section-header {
    flex-direction: column;
    align-items: flex-start;
    gap: 10px;
  }
}
</style>
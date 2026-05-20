<template>
  <div class="reservation-view">
    <div class="page-header">
      <h1>预约管理</h1>
      <div class="header-actions">
        <el-button type="primary" @click="refreshData">
          <el-icon><Refresh /></el-icon>
          刷新
        </el-button>
      </div>
    </div>

    <div class="filter-section">
      <el-form :inline="true" :model="filterForm" class="filter-form">
        <el-form-item label="服务类型">
          <el-select v-model="filterForm.service_type" placeholder="选择服务类型">
            <el-option label="全部" value="" />
            <el-option label="乒乓球场" value="pingpong" />
            <el-option label="羽毛球场" value="badminton" />
            <el-option label="理发店" value="barber" />
          </el-select>
        </el-form-item>
        <el-form-item label="预约状态">
          <el-select v-model="filterForm.status" placeholder="选择预约状态">
            <el-option label="全部" value="" />
            <el-option label="待确认" value="pending" />
            <el-option label="已确认" value="confirmed" />
            <el-option label="已完成" value="completed" />
            <el-option label="已取消" value="cancelled" />
          </el-select>
        </el-form-item>
        <el-form-item label="预约日期">
          <el-date-picker
            v-model="filterForm.date"
            type="date"
            placeholder="选择日期"
            style="width: 180px"
          />
        </el-form-item>
        <el-form-item>
          <el-button type="primary" @click="search">查询</el-button>
          <el-button @click="resetFilter">重置</el-button>
        </el-form-item>
      </el-form>
    </div>

    <div class="table-section">
      <el-table
        :data="reservations"
        style="width: 100%"
        border
      >
        <el-table-column prop="id" label="预约ID" width="80" />
        <el-table-column prop="user_name" label="用户姓名" />
        <el-table-column prop="contact_phone" label="联系方式" />
        <el-table-column prop="service_name" label="服务名称" />
        <el-table-column label="预约日期">
          <template #default="scope">
            {{ formatDate(scope.row.reservation_date) }}
          </template>
        </el-table-column>
        <el-table-column prop="reservation_time" label="预约时间" />
        <el-table-column prop="service_duration" label="服务时长(小时)" />
        <el-table-column prop="status" label="状态">
          <template #default="scope">
            <el-tag :type="getStatusType(scope.row.status)">
              {{ getStatusText(scope.row.status) }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column label="创建时间">
          <template #default="scope">
            {{ formatDateTime(scope.row.created_at) }}
          </template>
        </el-table-column>
        <el-table-column label="操作" width="200">
          <template #default="scope">
            <el-button
              size="small"
              type="primary"
              @click="updateStatus(scope.row, 'confirmed')"
              v-if="scope.row.status === 'pending'"
            >
              确认
            </el-button>
            <el-button
              size="small"
              type="danger"
              @click="updateStatus(scope.row, 'cancelled')"
              v-if="scope.row.status === 'pending'"
            >
              取消
            </el-button>
            <el-button
              size="small"
              type="success"
              @click="updateStatus(scope.row, 'completed')"
              v-if="scope.row.status === 'confirmed'"
            >
              完成
            </el-button>
          </template>
        </el-table-column>
      </el-table>
    </div>

    <div class="pagination-section">
      <el-pagination
        v-model:current-page="currentPage"
        v-model:page-size="pageSize"
        layout="total, prev, pager, next, jumper"
        :total="total"
        @current-change="handleCurrentChange"
      />
    </div>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue';
import { Refresh } from '@element-plus/icons-vue';
import { ElMessage } from 'element-plus';
import { api } from '../utils/api';

const formatDateTime = (dateTimeStr) => {
  if (!dateTimeStr) return '';
  try {
    const date = new Date(dateTimeStr);
    if (isNaN(date.getTime())) return dateTimeStr.replace('T', ' ').replace(/\.\d+Z?$/, '');
    return date.toLocaleString('zh-CN', {
      year: 'numeric',
      month: '2-digit',
      day: '2-digit',
      hour: '2-digit',
      minute: '2-digit',
      second: '2-digit',
      hour12: false,
      timeZone: 'Asia/Shanghai'
    }).replace(/\//g, '-');
  } catch {
    return dateTimeStr.replace('T', ' ').replace(/\.\d+Z?$/, '');
  }
};

const formatDate = (dateStr) => {
  if (!dateStr) return '';
  const date = new Date(dateStr);
  if (isNaN(date.getTime())) return dateStr;
  return date.toLocaleDateString('zh-CN', {
    year: 'numeric',
    month: '2-digit',
    day: '2-digit'
  });
};

const getStatusType = (status) => {
  switch (status) {
    case 'pending':
      return 'warning';
    case 'confirmed':
      return 'primary';
    case 'completed':
      return 'success';
    case 'cancelled':
      return 'danger';
    default:
      return '';
  }
};

const getStatusText = (status) => {
  switch (status) {
    case 'pending':
      return '待确认';
    case 'confirmed':
      return '已确认';
    case 'completed':
      return '已完成';
    case 'cancelled':
      return '已取消';
    default:
      return status;
  }
};

// 数据
const reservations = ref([]);
const total = ref(0);
const currentPage = ref(1);
const pageSize = ref(15);
const loading = ref(false);

// 过滤条件
const filterForm = ref({
  service_type: '',
  status: '',
  date: ''
});

// 加载预约数据
const loadReservations = async () => {
  loading.value = true;
  try {
    const params = {
      skip: (currentPage.value - 1) * pageSize.value,
      limit: pageSize.value
    };
    
    if (filterForm.value.service_type) {
      params.service_type = filterForm.value.service_type;
    }
    if (filterForm.value.status) {
      params.status = filterForm.value.status;
    }
    if (filterForm.value.date) {
      params.start_date = filterForm.value.date;
      params.end_date = filterForm.value.date;
    }
    
    const response = await api.reservations.getAllReservations(params);
    // 处理后端返回的数据格式
    reservations.value = response.items || response || [];
    // 使用后端返回的total值
    total.value = response.total || reservations.value.length;
  } catch (error) {
    console.error('加载预约数据失败:', error);
    ElMessage.error('加载预约数据失败');
  } finally {
    loading.value = false;
  }
};

// 刷新数据
const refreshData = () => {
  currentPage.value = 1;
  loadReservations();
};

// 查询
const search = () => {
  currentPage.value = 1;
  loadReservations();
};

// 重置过滤条件
const resetFilter = () => {
  filterForm.value = {
    service_type: '',
    status: '',
    date: ''
  };
  currentPage.value = 1;
  loadReservations();
};

// 页数变化
const handleCurrentChange = (current) => {
  currentPage.value = current;
  loadReservations();
};

// 更新预约状态
const updateStatus = async (reservation, status) => {
  try {
    await api.reservations.updateReservation(reservation.id, { status });
    ElMessage.success('操作成功');
    loadReservations();
  } catch (error) {
    console.error('更新预约状态失败:', error);
    ElMessage.error('操作失败');
  }
};

// 生命周期
onMounted(() => {
  loadReservations();
});
</script>

<style scoped>
.reservation-view {
  padding: 20px;
}

.page-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 20px;
}

.filter-section {
  margin-bottom: 20px;
}

.table-section {
  margin-bottom: 20px;
}

.pagination-section {
  display: flex;
  justify-content: flex-end;
}
</style>
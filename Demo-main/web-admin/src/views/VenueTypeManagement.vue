<template>
  <div class="venue-type-management">
    <div class="page-header">
      <h1>场馆类型管理</h1>
    </div>

    <div class="search-bar">
      <el-input 
        v-model="searchText" 
        placeholder="搜索类型名称" 
        style="width: 200px;"
        @keyup.enter="loadTypes"
      />
      <el-button type="primary" @click="loadTypes" style="margin-left: 10px;">搜索</el-button>
      <el-button type="success" @click="openAddModal" style="margin-left: 10px;">
        <el-icon><Plus /></el-icon>
        添加类型
      </el-button>
    </div>

    <div class="table-section">
      <el-table :data="typeList" border>
        <el-table-column prop="type_code" label="类型编码" />
        <el-table-column prop="name" label="类型名称" />
        <el-table-column prop="icon" label="图标" width="80">
          <template #default="scope">{{ scope.row.icon || '-' }}</template>
        </el-table-column>
        <el-table-column prop="description" label="描述" show-overflow-tooltip />
        <el-table-column prop="time_interval" label="时间间隔(分钟)" width="120">
          <template #default="scope">{{ scope.row.time_interval || '-' }}</template>
        </el-table-column>
        <el-table-column prop="capacity" label="容量" width="80">
          <template #default="scope">{{ scope.row.capacity || '-' }}</template>
        </el-table-column>
        <el-table-column label="操作" width="150">
          <template #default="scope">
            <el-button size="small" @click="openEditModal(scope.row)">编辑</el-button>
            <el-button size="small" type="danger" @click="deleteType(scope.row)" style="margin-left: 8px;">删除</el-button>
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

    <el-dialog 
      v-model="showModal" 
      :title="isEdit ? '编辑类型' : '添加类型'"
      width="500px"
    >
      <el-form :model="formData" label-width="100px">
        <el-form-item label="类型编码" required>
          <el-input 
            v-model="formData.type_code" 
            :disabled="isEdit"
            placeholder="请输入类型编码（如 pingpong）" 
          />
          <span v-if="isEdit" class="el-form-item__error" style="margin-left: 10px;">编码不可修改</span>
        </el-form-item>
        <el-form-item label="类型名称" required>
          <el-input v-model="formData.name" placeholder="请输入类型名称" />
        </el-form-item>
        <el-form-item label="图标">
          <el-input v-model="formData.icon" placeholder="输入emoji图标，如 🏓" />
        </el-form-item>
        <el-form-item label="描述">
          <el-textarea v-model="formData.description" :rows="3" placeholder="请输入类型描述" />
        </el-form-item>
        <el-form-item label="时间间隔(分钟)">
          <el-input-number v-model="formData.time_interval" :min="1" :max="120" placeholder="预约时间间隔" />
        </el-form-item>
        <el-form-item label="容量">
          <el-input-number v-model="formData.capacity" :min="1" :max="1000" placeholder="场馆容量" />
        </el-form-item>
        <el-form-item label="开始时间">
          <el-time-picker 
            v-model="formData.start_hour" 
            format="HH:mm" 
            placeholder="开始时间"
          />
        </el-form-item>
        <el-form-item label="结束时间">
          <el-time-picker 
            v-model="formData.end_hour" 
            format="HH:mm" 
            placeholder="结束时间"
          />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="showModal = false">取消</el-button>
        <el-button type="primary" @click="submitForm">{{ isEdit ? '保存修改' : '创建类型' }}</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue';
import { Plus } from '@element-plus/icons-vue';
import { ElMessage } from 'element-plus';
import { api } from '../utils/api';

const typeList = ref([]);
const searchText = ref('');
const currentPage = ref(1);
const pageSize = ref(15);
const total = ref(0);
const loading = ref(false);
const showModal = ref(false);
const isEdit = ref(false);
const currentItem = ref(null);
const formData = ref({
  type_code: '',
  name: '',
  icon: '',
  description: '',
  time_interval: 60,
  capacity: 10,
  start_hour: null,
  end_hour: null
});

const loadTypes = async () => {
  loading.value = true;
  try {
    const params = {};
    if (searchText.value) params.name = searchText.value;
    
    const response = await api.venue.getVenueTypes(params);
    typeList.value = response.items || response || [];
    total.value = response.total || typeList.value.length;
  } catch (error) {
    console.error('加载场馆类型失败:', error);
    ElMessage.error('加载场馆类型失败');
    loadMockTypes();
  } finally {
    loading.value = false;
  }
};

const loadMockTypes = () => {
  typeList.value = [
    { type_code: 'pingpong', name: '乒乓球场', icon: '🏓', description: '室内乒乓球运动场地', time_interval: 60, capacity: 10, start_hour: '08:00', end_hour: '22:00' },
    { type_code: 'badminton', name: '羽毛球场', icon: '🏸', description: '室内羽毛球运动场地', time_interval: 60, capacity: 8, start_hour: '08:00', end_hour: '22:00' },
    { type_code: 'basketball', name: '篮球场', icon: '🏀', description: '室内/室外篮球运动场地', time_interval: 90, capacity: 50, start_hour: '08:00', end_hour: '21:00' },
    { type_code: 'football', name: '足球场', icon: '⚽', description: '室外足球运动场地', time_interval: 90, capacity: 22, start_hour: '08:00', end_hour: '20:00' },
    { type_code: 'swimming', name: '游泳馆', icon: '🏊', description: '室内恒温游泳池', time_interval: 60, capacity: 100, start_hour: '06:00', end_hour: '22:00' },
    { type_code: 'gym', name: '健身房', icon: '💪', description: '综合健身中心', time_interval: 30, capacity: 50, start_hour: '06:00', end_hour: '23:00' },
    { type_code: 'tennis', name: '网球场', icon: '🎾', description: '室内/室外网球运动场地', time_interval: 60, capacity: 4, start_hour: '08:00', end_hour: '21:00' },
    { type_code: 'meeting', name: '会议室', icon: '🏢', description: '多功能会议室', time_interval: 30, capacity: 20, start_hour: '08:00', end_hour: '20:00' }
  ];
  total.value = typeList.value.length;
};

const openAddModal = () => {
  isEdit.value = false;
  currentItem.value = null;
  formData.value = {
    type_code: '',
    name: '',
    icon: '',
    description: '',
    time_interval: 60,
    capacity: 10,
    start_hour: null,
    end_hour: null
  };
  showModal.value = true;
};

const openEditModal = (item) => {
  isEdit.value = true;
  currentItem.value = item;
  formData.value = {
    type_code: item.type_code || '',
    name: item.name || '',
    icon: item.icon || '',
    description: item.description || '',
    time_interval: item.time_interval || 60,
    capacity: item.capacity || 10,
    start_hour: item.start_hour ? stringToDate(item.start_hour) : null,
    end_hour: item.end_hour ? stringToDate(item.end_hour) : null
  };
  showModal.value = true;
};

const stringToDate = (timeValue) => {
  if (!timeValue && timeValue !== 0) return null;
  
  let hours = 0;
  let minutes = 0;
  
  if (typeof timeValue === 'number') {
    // 如果是数字（小时数，可能是浮点数）
    hours = Math.floor(timeValue);
    minutes = Math.round((timeValue - hours) * 60);
  } else if (typeof timeValue === 'string') {
    // 如果是字符串（时间格式）
    const parts = timeValue.split(':');
    hours = parseInt(parts[0], 10) || 0;
    minutes = parseInt(parts[1], 10) || 0;
  }
  
  const date = new Date();
  date.setHours(hours, minutes, 0, 0);
  return date;
};

const dateToString = (date) => {
  if (!date) return null;
  const hours = date.getHours().toString().padStart(2, '0');
  const minutes = date.getMinutes().toString().padStart(2, '0');
  return `${hours}:${minutes}`;
};

const dateToMinutes = (date) => {
  if (!date) return null;
  // 转换为小时数（0-24），如 08:30 = 8.5, 23:10 = 23.1667
  return date.getHours() + date.getMinutes() / 60;
};

const submitForm = async () => {
  if (!formData.value.type_code || !formData.value.name) {
    ElMessage.warning('请填写必填项');
    return;
  }

  const timeInterval = parseInt(formData.value.time_interval, 10);
  const capacity = parseInt(formData.value.capacity, 10);
  
  const submitData = {
    type_code: formData.value.type_code,
    name: formData.value.name,
    icon: formData.value.icon || null,
    description: formData.value.description || null,
    time_interval: isNaN(timeInterval) ? 60 : timeInterval,
    capacity: isNaN(capacity) ? 10 : capacity,
    start_hour: dateToMinutes(formData.value.start_hour),
    end_hour: dateToMinutes(formData.value.end_hour)
  };

  console.log('提交数据:', submitData);
  console.log('time_interval类型:', typeof submitData.time_interval);
  console.log('capacity类型:', typeof submitData.capacity);

  try {
    if (isEdit.value) {
      await api.venue.updateVenueType(currentItem.value.type_code, submitData);
      ElMessage.success('更新成功');
    } else {
      await api.venue.createVenueType(submitData);
      ElMessage.success('创建成功');
    }
    showModal.value = false;
    loadTypes();
  } catch (error) {
    console.error('保存失败:', error);
    ElMessage.error(`保存失败: ${error.message || '未知错误'}`);
  }
};

const deleteType = (item) => {
  ElMessage.confirm(
    `确定要删除「${item.name}」吗？删除后关联的场馆类型将变为未分类。`,
    '确认删除',
    {
      confirmButtonText: '确定',
      cancelButtonText: '取消',
      type: 'warning'
    }
  ).then(async () => {
    try {
      await api.venue.deleteVenueType(item.type_code);
      ElMessage.success('删除成功');
      loadTypes();
    } catch (error) {
      console.error('删除失败:', error);
      ElMessage.error('删除失败');
    }
  }).catch(() => {
    ElMessage.info('已取消删除');
  });
};

const handleCurrentChange = (page) => {
  currentPage.value = page;
  loadTypes();
};

onMounted(() => {
  loadTypes();
});
</script>

<style scoped>
.venue-type-management {
  padding: 20px;
}

.page-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 20px;
}

.page-header h1 {
  font-size: 24px;
  font-weight: 600;
  color: #1f2937;
}

.search-bar {
  display: flex;
  align-items: center;
  margin-bottom: 20px;
  padding: 15px 20px;
  background: #f8fafc;
  border-radius: 8px;
}

.table-section {
  margin-bottom: 20px;
}

.pagination-section {
  display: flex;
  justify-content: flex-end;
}
</style>
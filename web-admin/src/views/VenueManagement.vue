<template>
  <div class="venue-management">
    <div class="page-header">
      <h1>场馆管理</h1>
    </div>

    <div class="search-bar">
      <el-input 
        v-model="searchText" 
        placeholder="搜索场馆名称" 
        style="width: 200px;"
        @keyup.enter="loadVenues"
      />
      <el-select 
        v-model="selectedType" 
        placeholder="选择类型"
        style="width: 150px; margin-left: 10px;"
      >
        <el-option label="全部" value="" />
        <el-option 
          v-for="type in venueTypes" 
          :key="type.type_code" 
          :label="type.name" 
          :value="type.type_code" 
        />
      </el-select>
      <el-button type="primary" @click="loadVenues" style="margin-left: 10px;">搜索</el-button>
      <el-button type="success" @click="openAddModal" style="margin-left: 10px;">
        <el-icon><Plus /></el-icon>
        添加场馆
      </el-button>
    </div>

    <div class="table-section">
      <el-table :data="venueList" border>
        <el-table-column prop="id" label="ID" width="60" />
        <el-table-column prop="name" label="场馆名称" />
        <el-table-column prop="venue_type" label="场馆类型">
          <template #default="scope">{{ getTypeName(scope.row.venue_type) }}</template>
        </el-table-column>
        <el-table-column prop="address" label="地址" />
        <el-table-column prop="phone" label="联系电话" />
        <el-table-column prop="capacity" label="容量" width="80" />
        <el-table-column prop="description" label="描述" show-overflow-tooltip />
        <el-table-column label="已授权人员" width="120">
          <template #default="scope">
            <span v-if="(scope.row.staff_list || scope.row.assignedStaff) && (scope.row.staff_list || scope.row.assignedStaff).length > 0">
              {{ (scope.row.staff_list || scope.row.assignedStaff).length }}人
            </span>
            <span v-else style="color: #999;">未授权</span>
          </template>
        </el-table-column>
        <el-table-column label="操作" width="200">
          <template #default="scope">
            <el-button size="small" @click="openEditModal(scope.row)">编辑</el-button>
            <el-button size="small" type="primary" @click="openAssignModal(scope.row)" style="margin-left: 8px;">授权</el-button>
            <el-button size="small" type="danger" @click="deleteVenue(scope.row)" style="margin-left: 8px;">删除</el-button>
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
      :title="isEdit ? '编辑场馆' : '添加场馆'"
      width="500px"
    >
      <el-form :model="formData" label-width="100px">
        <el-form-item label="场馆名称" required>
          <el-input v-model="formData.name" placeholder="请输入场馆名称" />
        </el-form-item>
        <el-form-item label="场馆类型" required>
          <el-select v-model="formData.venue_type" placeholder="请选择场馆类型">
            <el-option 
              v-for="type in venueTypes" 
              :key="type.type_code" 
              :label="type.name" 
              :value="type.type_code" 
            />
          </el-select>
        </el-form-item>
        <el-form-item label="地址">
          <el-input v-model="formData.address" placeholder="请输入地址" />
        </el-form-item>
        <el-form-item label="联系电话">
          <el-input v-model="formData.phone" placeholder="请输入联系电话" />
        </el-form-item>
        <el-form-item label="容量">
          <el-input-number v-model="formData.capacity" :min="1" :max="1000" />
        </el-form-item>
        <el-form-item label="描述">
          <el-textarea v-model="formData.description" :rows="3" placeholder="请输入场馆描述" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="showModal = false">取消</el-button>
        <el-button type="primary" @click="submitForm">{{ isEdit ? '保存修改' : '创建场馆' }}</el-button>
      </template>
    </el-dialog>

    <el-dialog 
      v-model="showAssignModal" 
      title="授权工作人员"
      width="500px"
    >
      <div class="assign-modal">
        <div class="venue-info">
          <span class="label">场馆名称：</span>
          <span class="value">{{ currentVenueForAssign?.name || '-' }}</span>
        </div>
        
        <div class="staff-list">
          <div class="list-header">
            <span>选择工作人员（可多选）</span>
          </div>
          <el-checkbox-group v-model="selectedStaffIds">
            <el-checkbox 
              v-for="staff in venueStaffList" 
              :key="staff.id" 
              :label="staff.id"
              :disabled="staff.status !== 'active'"
            >
              <span :class="{ 'inactive': staff.status !== 'active' }">
                {{ staff.name }} ({{ staff.username }})
                <span v-if="staff.phone"> - {{ staff.phone }}</span>
                <span v-if="staff.status !== 'active'" class="status-tag">已禁用</span>
              </span>
            </el-checkbox>
          </el-checkbox-group>
        </div>
        
        <div class="tip">
          <el-icon><InfoFilled /></el-icon>
          <span>授权后，选中的工作人员将可以管理该场馆的预约和相关事务</span>
        </div>
      </div>
      
      <template #footer>
        <el-button @click="showAssignModal = false">取消</el-button>
        <el-button type="primary" @click="submitAssign">确认授权</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue';
import { Plus, InfoFilled } from '@element-plus/icons-vue';
import { ElMessage } from 'element-plus';
import { api } from '../utils/api';

const venueList = ref([]);
const venueTypes = ref([]);
const venueStaffList = ref([]);
const searchText = ref('');
const selectedType = ref('');
const currentPage = ref(1);
const pageSize = ref(15);
const total = ref(0);
const loading = ref(false);
const showModal = ref(false);
const showAssignModal = ref(false);
const isEdit = ref(false);
const currentItem = ref(null);
const currentVenueForAssign = ref(null);
const selectedStaffIds = ref([]);
const formData = ref({
  name: '',
  venue_type: '',
  address: '',
  phone: '',
  capacity: 1,
  description: ''
});

const loadVenues = async () => {
  loading.value = true;
  try {
    const params = {
      skip: (currentPage.value - 1) * pageSize.value,
      limit: pageSize.value
    };
    if (searchText.value) params.name = searchText.value;
    if (selectedType.value) params.venue_type = selectedType.value;
    
    const response = await api.venue.getVenues(params);
    venueList.value = response.items || response || [];
    total.value = response.total || venueList.value.length;
  } catch (error) {
    console.error('加载场馆列表失败:', error);
    ElMessage.error('加载场馆列表失败');
    loadMockVenues();
  } finally {
    loading.value = false;
  }
};

const loadMockVenues = () => {
  venueList.value = [
    { id: 1, name: '乒乓球馆A', venue_type: 'pingpong', address: '一号楼负一层', phone: '13800138001', capacity: 10, description: '室内乒乓球场馆', staff_list: [{ id: 1, name: '张管理员', phone: '13800138001' }, { id: 2, name: '李场馆', phone: '13800138002' }] },
    { id: 2, name: '羽毛球馆', venue_type: 'badminton', address: '二号楼一层', phone: '13800138002', capacity: 8, description: '室内羽毛球场馆', staff_list: [{ id: 1, name: '张管理员', phone: '13800138001' }] },
    { id: 3, name: '健身房', venue_type: 'gym', address: '三号楼二层', phone: '13800138003', capacity: 50, description: '综合健身中心', staff_list: [] },
    { id: 4, name: '游泳馆', venue_type: 'swimming', address: '四号楼一层', phone: '13800138004', capacity: 100, description: '室内恒温游泳馆', staff_list: [{ id: 2, name: '李场馆', phone: '13800138002' }, { id: 3, name: '王经理', phone: '13800138003' }] },
    { id: 5, name: '篮球场', venue_type: 'basketball', address: '室外运动场', phone: '13800138005', capacity: 50, description: '室外篮球场', staff_list: [] }
  ];
  total.value = venueList.value.length;
};

const loadVenueTypes = async () => {
  try {
    const response = await api.venue.getVenueTypes();
    venueTypes.value = response.items || response || [];
    if (venueTypes.value.length === 0) {
      loadMockTypes();
    }
  } catch (error) {
    console.error('加载场馆类型失败:', error);
    loadMockTypes();
  }
};

const loadMockTypes = () => {
  venueTypes.value = [
    { type_code: 'pingpong', name: '乒乓球场', icon: '🏓' },
    { type_code: 'badminton', name: '羽毛球场', icon: '🏸' },
    { type_code: 'basketball', name: '篮球场', icon: '🏀' },
    { type_code: 'football', name: '足球场', icon: '⚽' },
    { type_code: 'swimming', name: '游泳馆', icon: '🏊' },
    { type_code: 'gym', name: '健身房', icon: '💪' },
    { type_code: 'tennis', name: '网球场', icon: '🎾' },
    { type_code: 'meeting', name: '会议室', icon: '🏢' }
  ];
};

const getTypeName = (typeCode) => {
  if (!typeCode) return '未分类';
  const venue = venueTypes.value.find(v => v.type_code === typeCode);
  if (venue) return venue.name;
  const typeMap = {
    'pingpong': '乒乓球场',
    'badminton': '羽毛球场',
    'basketball': '篮球场',
    'football': '足球场',
    'swimming': '游泳馆',
    'gym': '健身房',
    'tennis': '网球场',
    'meeting': '会议室'
  };
  return typeMap[typeCode] || typeCode || '未分类';
};

const openAddModal = () => {
  isEdit.value = false;
  currentItem.value = null;
  formData.value = {
    name: '',
    venue_type: '',
    address: '',
    phone: '',
    capacity: 1,
    description: ''
  };
  showModal.value = true;
};

const openEditModal = (item) => {
  isEdit.value = true;
  currentItem.value = item;
  formData.value = {
    name: item.name || '',
    venue_type: item.venue_type || '',
    address: item.address || '',
    phone: item.phone || '',
    capacity: item.capacity || 1,
    description: item.description || ''
  };
  showModal.value = true;
};

const submitForm = async () => {
  if (!formData.value.name || !formData.value.venue_type) {
    ElMessage.warning('请填写必填项');
    return;
  }

  try {
    if (isEdit.value) {
      await api.venue.updateVenue(currentItem.value.id, formData.value);
      ElMessage.success('更新成功');
    } else {
      await api.venue.createVenue(formData.value);
      ElMessage.success('创建成功');
    }
    showModal.value = false;
    loadVenues();
  } catch (error) {
    console.error('保存失败:', error);
    ElMessage.error('保存失败');
  }
};

const deleteVenue = (item) => {
  ElMessage.confirm(
    `确定要删除「${item.name}」吗？`,
    '确认删除',
    {
      confirmButtonText: '确定',
      cancelButtonText: '取消',
      type: 'warning'
    }
  ).then(async () => {
    try {
      await api.venue.deleteVenue(item.id);
      ElMessage.success('删除成功');
      loadVenues();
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
  loadVenues();
};

const loadVenueStaff = async () => {
  try {
    const response = await api.venue.getVenueStaff();
    venueStaffList.value = response || [];
  } catch (error) {
    console.error('加载场馆工作人员失败:', error);
    venueStaffList.value = [
      { id: 1, name: '张管理员', username: 'zhangguanli', phone: '13800138001', status: 'active' },
      { id: 2, name: '李场馆', username: 'lichangguan', phone: '13800138002', status: 'active' },
      { id: 3, name: '王经理', username: 'wangjingli', phone: '13800138003', status: 'inactive' },
    ];
  }
};

const openAssignModal = (venue) => {
  currentVenueForAssign.value = venue;
  const staffList = venue.staff_list || venue.assignedStaff || [];
  selectedStaffIds.value = staffList.map(s => s.id);
  showAssignModal.value = true;
};

const submitAssign = async () => {
  if (!currentVenueForAssign.value) return;
  
  try {
    await api.venue.assignVenueStaff(currentVenueForAssign.value.id, selectedStaffIds.value);
    ElMessage.success('授权成功');
    showAssignModal.value = false;
    loadVenues();
  } catch (error) {
    console.error('授权失败:', error);
    ElMessage.error('授权失败');
  }
};

onMounted(() => {
  loadVenues();
  loadVenueTypes();
  loadVenueStaff();
});
</script>

<style scoped>
.venue-management {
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

.assign-modal {
  padding: 10px;
}

.venue-info {
  margin-bottom: 20px;
  padding: 12px 16px;
  background: #f8fafc;
  border-radius: 8px;
}

.venue-info .label {
  font-weight: 600;
  color: #6b7280;
}

.venue-info .value {
  font-weight: 600;
  color: #1f2937;
}

.staff-list {
  max-height: 300px;
  overflow-y: auto;
  margin-bottom: 16px;
}

.staff-list .list-header {
  margin-bottom: 12px;
  font-weight: 600;
  color: #374151;
}

.staff-list .el-checkbox {
  display: block;
  margin-bottom: 8px;
  padding: 8px;
  border-radius: 6px;
  transition: background-color 0.2s;
}

.staff-list .el-checkbox:hover {
  background-color: #f3f4f6;
}

.staff-list .el-checkbox:last-child {
  margin-bottom: 0;
}

.staff-list .inactive {
  color: #9ca3af;
}

.status-tag {
  display: inline-block;
  margin-left: 8px;
  padding: 2px 6px;
  font-size: 12px;
  color: #fff;
  background-color: #9ca3af;
  border-radius: 4px;
}

.tip {
  display: flex;
  align-items: flex-start;
  padding: 12px 16px;
  background: #eff6ff;
  border-radius: 8px;
  color: #3b82f6;
  font-size: 14px;
}

.tip el-icon {
  margin-right: 8px;
  margin-top: 2px;
}
</style>
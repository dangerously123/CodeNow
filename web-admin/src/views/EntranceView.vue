<template>
  <div class="entrance-view">
    <div class="view-header">
      <h2>入口管理</h2>
      <el-button type="primary" @click="openAddDialog">
        <el-icon><Plus /></el-icon> 添加入口
      </el-button>
    </div>

    <div class="search-bar">
      <el-input 
        v-model="searchKeyword" 
        placeholder="搜索入口名称" 
        class="search-input"
        @keyup.enter="handleSearch"
      >
        <template #append>
          <el-button @click="handleSearch">
            <el-icon><Search /></el-icon>
          </el-button>
        </template>
      </el-input>
      <el-select v-model="typeFilter" placeholder="类型筛选" class="type-select">
        <el-option label="全部" value="" />
        <el-option label="大门" value="gate" />
        <el-option label="单元门" value="unit" />
        <el-option label="其他" value="other" />
      </el-select>
    </div>

    <el-table 
      :data="entrances" 
      style="width: 100%" 
      v-loading="loading"
      border
    >
      <el-table-column prop="name" label="入口名称" />
      <el-table-column prop="code" label="编码" />
      <el-table-column prop="type" label="类型" width="100">
        <template #default="{ row }">
          <el-tag :type="getTypeTagType(row.type)">
            {{ getTypeLabel(row.type) }}
          </el-tag>
        </template>
      </el-table-column>
      <el-table-column prop="sort_order" label="排序" width="80" />
      <el-table-column prop="description" label="描述" show-overflow-tooltip />
      <el-table-column prop="created_at" label="创建时间" width="180" />
      <el-table-column label="操作" width="180">
        <template #default="{ row }">
          <el-button 
            type="text" 
            size="small" 
            @click="openEditDialog(row)"
          >
            <el-icon><Edit /></el-icon> 编辑
          </el-button>
          <el-button 
            type="text" 
            size="small" 
            @click="deleteEntrance(row)"
          >
            <el-icon><Delete /></el-icon> 删除
          </el-button>
        </template>
      </el-table-column>
    </el-table>

    <div class="pagination">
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

    <el-dialog
      v-model="dialogVisible"
      :title="isEdit ? '编辑入口' : '添加入口'"
      width="500px"
      :close-on-click-modal="false"
    >
      <el-form :model="formData" label-width="80px">
        <el-form-item label="名称" required>
          <el-input v-model="formData.name" placeholder="请输入入口名称" />
        </el-form-item>
        <el-form-item label="编码" required>
          <el-input v-model="formData.code" placeholder="请输入入口编码（唯一）" />
        </el-form-item>
        <el-form-item label="类型" required>
          <el-select v-model="formData.type">
            <el-option label="大门" value="gate" />
            <el-option label="单元门" value="unit" />
            <el-option label="其他" value="other" />
          </el-select>
        </el-form-item>
        <el-form-item label="排序">
          <el-input v-model.number="formData.sort_order" type="number" placeholder="排序序号" />
        </el-form-item>
        <el-form-item label="描述">
          <el-input 
            v-model="formData.description" 
            type="textarea" 
            :rows="3"
            placeholder="请输入入口描述" 
          />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="dialogVisible = false">取消</el-button>
        <el-button type="primary" @click="saveEntrance">保存</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue';
import { Plus, Search, Edit, Delete } from '@element-plus/icons-vue';
import { ElMessage, ElMessageBox } from 'element-plus';
import { api } from '../utils/api';

const loading = ref(false);
const entrances = ref([]);
const total = ref(0);
const currentPage = ref(1);
const pageSize = ref(10);
const searchKeyword = ref('');
const typeFilter = ref('');

const dialogVisible = ref(false);
const isEdit = ref(false);
const formData = ref({
  name: '',
  code: '',
  type: 'gate',
  sort_order: 0,
  description: ''
});
const editId = ref(null);

const typeLabels = {
  gate: '大门',
  unit: '单元门',
  other: '其他'
};

const getTypeLabel = (type) => {
  return typeLabels[type] || type;
};

const getTypeTagType = (type) => {
  switch (type) {
    case 'gate':
      return 'primary';
    case 'unit':
      return 'success';
    case 'other':
      return 'warning';
    default:
      return '';
  }
};

const loadEntrances = async () => {
  loading.value = true;
  try {
    const params = {
      page: currentPage.value,
      page_size: pageSize.value
    };
    if (searchKeyword.value) {
      params.keyword = searchKeyword.value;
    }
    if (typeFilter.value) {
      params.type = typeFilter.value;
    }
    const res = await api.manager.getEntrances(currentPage.value, pageSize.value, searchKeyword.value, typeFilter.value);
    entrances.value = res.items || [];
    total.value = res.total || 0;
  } catch (error) {
    console.error('加载入口列表失败:', error);
    ElMessage.error('加载入口列表失败');
  } finally {
    loading.value = false;
  }
};

const handleSearch = () => {
  currentPage.value = 1;
  loadEntrances();
};

const handleSizeChange = (val) => {
  pageSize.value = val;
  loadEntrances();
};

const handleCurrentChange = (val) => {
  currentPage.value = val;
  loadEntrances();
};

const openAddDialog = () => {
  isEdit.value = false;
  editId.value = null;
  formData.value = {
    name: '',
    code: '',
    type: 'gate',
    sort_order: 0,
    description: ''
  };
  dialogVisible.value = true;
};

const openEditDialog = (row) => {
  isEdit.value = true;
  editId.value = row.id;
  formData.value = {
    name: row.name,
    code: row.code,
    type: row.type,
    sort_order: row.sort_order || 0,
    description: row.description || ''
  };
  dialogVisible.value = true;
};

const saveEntrance = async () => {
  if (!formData.value.name.trim()) {
    ElMessage.warning('请输入入口名称');
    return;
  }
  if (!formData.value.code.trim()) {
    ElMessage.warning('请输入入口编码');
    return;
  }

  try {
    if (isEdit.value) {
      await api.manager.updateEntrance(editId.value, formData.value);
      ElMessage.success('入口更新成功');
    } else {
      await api.manager.createEntrance(formData.value);
      ElMessage.success('入口创建成功');
    }
    dialogVisible.value = false;
    loadEntrances();
  } catch (error) {
    console.error('保存入口失败:', error);
    ElMessage.error('保存入口失败');
  }
};

const deleteEntrance = async (row) => {
  try {
    await ElMessageBox.confirm(
      '确定删除此入口？',
      '删除确认',
      {
        confirmButtonText: '确定',
        cancelButtonText: '取消',
        type: 'warning',
        confirmButtonClass: 'el-button--danger'
      }
    );
    await api.manager.deleteEntrance(row.id);
    ElMessage.success('入口删除成功');
    loadEntrances();
  } catch (error) {
    if (error !== 'cancel') {
      console.error('删除入口失败:', error);
      ElMessage.error('删除入口失败');
    }
  }
};

onMounted(() => {
  loadEntrances();
});
</script>

<style scoped>
.entrance-view {
  padding: 20px;
}

.view-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 20px;
}

.view-header h2 {
  font-size: 18px;
  font-weight: bold;
  display: flex;
  align-items: center;
  gap: 8px;
}

.view-icon {
  color: #409eff;
}

.search-bar {
  display: flex;
  gap: 16px;
  margin-bottom: 20px;
}

.search-input {
  width: 300px;
}

.type-select {
  width: 150px;
}

.pagination {
  margin-top: 20px;
  text-align: right;
}
</style>

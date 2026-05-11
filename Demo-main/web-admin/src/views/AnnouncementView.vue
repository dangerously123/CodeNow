<template>
  <div class="announcement-view">
    <div class="view-header">
      <h2>
        <el-icon class="view-icon"><Message /></el-icon>
        公告管理
      </h2>
      <el-button type="primary" @click="openAddDialog">
        <el-icon><Plus /></el-icon> 新增公告
      </el-button>
    </div>

    <div class="search-bar">
      <el-input 
        v-model="searchKeyword" 
        placeholder="搜索公告标题" 
        class="search-input"
        @keyup.enter="handleSearch"
      >
        <template #append>
          <el-button @click="handleSearch">
            <el-icon><Search /></el-icon>
          </el-button>
        </template>
      </el-input>
      <el-select v-model="statusFilter" placeholder="状态筛选" class="status-select">
        <el-option label="全部" value="" />
        <el-option label="已发布" value="published" />
        <el-option label="草稿" value="draft" />
      </el-select>
    </div>

    <el-table 
      :data="announcements" 
      style="width: 100%" 
      v-loading="loading"
      border
    >
      <el-table-column prop="title" label="标题" />
      <el-table-column prop="content" label="内容" show-overflow-tooltip />
      <el-table-column prop="status" label="状态" width="100">
        <template #default="{ row }">
          <el-tag :type="row.status === 'published' ? 'success' : 'warning'">
            {{ row.status === 'published' ? '已发布' : '草稿' }}
          </el-tag>
        </template>
      </el-table-column>
      <el-table-column prop="created_at" label="创建时间" width="180" />
      <el-table-column prop="updated_at" label="更新时间" width="180" />
      <el-table-column label="操作" width="200">
        <template #default="{ row }">
          <el-button 
            type="text" 
            size="small" 
            @click="viewDetail(row)"
          >
            <el-icon><View /></el-icon> 查看
          </el-button>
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
            @click="deleteAnnouncement(row)"
            :disabled="row.status === 'published'"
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
      :title="isEdit ? '编辑公告' : '新增公告'"
      width="500px"
      :close-on-click-modal="false"
    >
      <el-form :model="formData" label-width="80px">
        <el-form-item label="标题" required>
          <el-input v-model="formData.title" placeholder="请输入公告标题" />
        </el-form-item>
        <el-form-item label="内容" required>
          <el-textarea 
            v-model="formData.content" 
            placeholder="请输入公告内容" 
            :rows="4"
          />
        </el-form-item>
        <el-form-item label="状态">
          <el-select v-model="formData.status">
            <el-option label="草稿" value="draft" />
            <el-option label="已发布" value="published" />
          </el-select>
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="dialogVisible = false">取消</el-button>
        <el-button type="primary" @click="saveAnnouncement">保存</el-button>
      </template>
    </el-dialog>

    <el-dialog
      v-model="detailVisible"
      title="公告详情"
      width="500px"
    >
      <div class="detail-content">
        <div class="detail-item">
          <label>标题</label>
          <span>{{ detailData.title }}</span>
        </div>
        <div class="detail-item">
          <label>内容</label>
          <span class="text-content">{{ detailData.content }}</span>
        </div>
        <div class="detail-item">
          <label>状态</label>
          <el-tag :type="detailData.status === 'published' ? 'success' : 'warning'">
            {{ detailData.status === 'published' ? '已发布' : '草稿' }}
          </el-tag>
        </div>
        <div class="detail-item">
          <label>创建时间</label>
          <span>{{ detailData.created_at }}</span>
        </div>
        <div class="detail-item">
          <label>更新时间</label>
          <span>{{ detailData.updated_at }}</span>
        </div>
      </div>
      <template #footer>
        <el-button @click="detailVisible = false">关闭</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue';
import { Message, Plus, Search, View, Edit, Delete } from '@element-plus/icons-vue';
import { ElMessage } from 'element-plus';
import { api } from '../utils/api';

const loading = ref(false);
const announcements = ref([]);
const total = ref(0);
const currentPage = ref(1);
const pageSize = ref(10);
const searchKeyword = ref('');
const statusFilter = ref('');

const dialogVisible = ref(false);
const detailVisible = ref(false);
const isEdit = ref(false);
const formData = ref({
  title: '',
  content: '',
  status: 'draft'
});
const detailData = ref({});
const editId = ref(null);

const loadAnnouncements = async () => {
  loading.value = true;
  try {
    const params = {
      page: currentPage.value,
      page_size: pageSize.value
    };
    if (searchKeyword.value) {
      params.keyword = searchKeyword.value;
    }
    if (statusFilter.value) {
      params.status = statusFilter.value;
    }
    const res = await api.announcements.getAllAnnouncements(params);
    announcements.value = res.items || [];
    total.value = res.total || 0;
  } catch (error) {
    console.error('加载公告列表失败:', error);
    ElMessage.error('加载公告列表失败');
  } finally {
    loading.value = false;
  }
};

const handleSearch = () => {
  currentPage.value = 1;
  loadAnnouncements();
};

const handleSizeChange = (val) => {
  pageSize.value = val;
  loadAnnouncements();
};

const handleCurrentChange = (val) => {
  currentPage.value = val;
  loadAnnouncements();
};

const openAddDialog = () => {
  isEdit.value = false;
  editId.value = null;
  formData.value = {
    title: '',
    content: '',
    status: 'draft'
  };
  dialogVisible.value = true;
};

const openEditDialog = (row) => {
  isEdit.value = true;
  editId.value = row.id;
  formData.value = {
    title: row.title,
    content: row.content,
    status: row.status
  };
  dialogVisible.value = true;
};

const viewDetail = (row) => {
  detailData.value = row;
  detailVisible.value = true;
};

const saveAnnouncement = async () => {
  if (!formData.value.title.trim()) {
    ElMessage.warning('请输入公告标题');
    return;
  }
  if (!formData.value.content.trim()) {
    ElMessage.warning('请输入公告内容');
    return;
  }

  try {
    if (isEdit.value) {
      await api.announcements.updateAnnouncement(editId.value, formData.value);
      ElMessage.success('公告更新成功');
    } else {
      await api.announcements.createAnnouncement(formData.value);
      ElMessage.success('公告创建成功');
    }
    dialogVisible.value = false;
    loadAnnouncements();
  } catch (error) {
    console.error('保存公告失败:', error);
    ElMessage.error('保存公告失败');
  }
};

const deleteAnnouncement = async (row) => {
  try {
    await api.announcements.deleteAnnouncement(row.id);
    ElMessage.success('公告删除成功');
    loadAnnouncements();
  } catch (error) {
    console.error('删除公告失败:', error);
    ElMessage.error('删除公告失败');
  }
};

onMounted(() => {
  loadAnnouncements();
});
</script>

<style scoped>
.announcement-view {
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

.status-select {
  width: 150px;
}

.pagination {
  margin-top: 20px;
  text-align: right;
}

.detail-content {
  padding: 10px;
}

.detail-item {
  display: flex;
  margin-bottom: 16px;
}

.detail-item label {
  width: 80px;
  font-weight: bold;
  color: #666;
}

.detail-item span {
  flex: 1;
}

.text-content {
  white-space: pre-wrap;
  word-break: break-all;
}
</style>

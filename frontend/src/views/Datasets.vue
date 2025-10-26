<template>
  <div class="datasets">
    <el-card>
      <template #header>
        <div class="card-header">
          <span>数据集管理</span>
          <el-button type="primary" @click="showCreateForm">
            <el-icon><Plus /></el-icon>
            创建数据集
          </el-button>
        </div>
      </template>

      <!-- 搜索和筛选 -->
      <div class="filter-section">
        <el-row :gutter="20">
          <el-col :span="8">
            <el-input
              v-model="searchName"
              placeholder="搜索数据集名称"
              @input="handleSearch"
              clearable
            >
              <template #prefix>
                <el-icon><Search /></el-icon>
              </template>
            </el-input>
          </el-col>
          <el-col :span="4">
            <el-button @click="loadDatasets">
              <el-icon><Refresh /></el-icon>
              刷新
            </el-button>
          </el-col>
        </el-row>
      </div>

      <!-- 数据集列表 -->
      <div class="datasets-grid" v-loading="loading">
        <el-row :gutter="20">
          <el-col :span="8" v-for="dataset in datasets" :key="dataset.id">
            <el-card class="dataset-card" @click="viewDataset(dataset)">
              <div class="dataset-preview">
                <div class="dataset-icon">
                  <el-icon size="40" color="#409eff">
                    <DataBoard />
                  </el-icon>
                </div>
                <div class="dataset-info">
                  <h3>{{ dataset.name }}</h3>
                  <p>{{ dataset.description || '暂无描述' }}</p>
                  <el-tag type="info" size="small">
                    {{ dataset.fields_info?.fields?.length || 0 }} 个字段
                  </el-tag>
                </div>
              </div>
              <div class="dataset-actions">
                <el-button size="small" @click.stop="testDataset(dataset)">
                  <el-icon><Connection /></el-icon>
                  测试
                </el-button>
                <el-button size="small" @click.stop="previewDataset(dataset)">
                  <el-icon><View /></el-icon>
                  预览
                </el-button>
                <el-button size="small" type="danger" @click.stop="deleteDataset(dataset)">
                  <el-icon><Delete /></el-icon>
                  删除
                </el-button>
              </div>
            </el-card>
          </el-col>
        </el-row>

        <el-empty v-if="!loading && datasets.length === 0" description="暂无数据集" />
      </div>
    </el-card>

    <!-- 创建数据集对话框 -->
    <el-dialog
      v-model="createDialogVisible"
      title="创建数据集"
      width="60%"
      :before-close="handleCreateDialogClose"
    >
      <el-form
        ref="createFormRef"
        :model="createForm"
        :rules="createRules"
        label-width="120px"
      >
        <el-form-item label="数据集名称" prop="name">
          <el-input v-model="createForm.name" placeholder="请输入数据集名称" />
        </el-form-item>
        
        <el-form-item label="数据集描述">
          <el-input
            v-model="createForm.description"
            type="textarea"
            :rows="3"
            placeholder="请输入数据集描述"
          />
        </el-form-item>
        
        <el-form-item label="数据接口URL" prop="data_source.url">
          <el-input v-model="createForm.data_source.url" placeholder="请输入数据接口URL" />
        </el-form-item>
        
        <el-row :gutter="20">
          <el-col :span="12">
            <el-form-item label="请求方法">
              <el-select v-model="createForm.data_source.method">
                <el-option label="GET" value="GET" />
                <el-option label="POST" value="POST" />
                <el-option label="PUT" value="PUT" />
              </el-select>
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="数据路径">
              <el-input
                v-model="createForm.data_source.data_path"
                placeholder="如: data.items"
              />
            </el-form-item>
          </el-col>
        </el-row>
        
        <el-form-item label="请求头">
          <el-input
            v-model="createForm.data_source.headers"
            type="textarea"
            :rows="2"
            placeholder='{"Authorization": "Bearer token"}'
          />
        </el-form-item>
      </el-form>
      
      <template #footer>
        <el-button @click="createDialogVisible = false">取消</el-button>
        <el-button type="primary" @click="handleCreateDataset" :loading="creating">
          创建数据集
        </el-button>
      </template>
    </el-dialog>

    <!-- 数据集详情对话框 -->
    <el-dialog
      v-model="detailDialogVisible"
      :title="currentDataset?.name"
      width="80%"
      :before-close="handleDetailDialogClose"
    >
      <div v-if="currentDataset" class="dataset-detail">
        <el-descriptions :column="2" border>
          <el-descriptions-item label="数据集名称">
            {{ currentDataset.name }}
          </el-descriptions-item>
          <el-descriptions-item label="创建时间">
            {{ formatDate(currentDataset.created_at) }}
          </el-descriptions-item>
          <el-descriptions-item label="更新时间">
            {{ formatDate(currentDataset.updated_at) }}
          </el-descriptions-item>
          <el-descriptions-item label="数据源URL">
            {{ currentDataset.data_source.url }}
          </el-descriptions-item>
          <el-descriptions-item label="字段数量">
            {{ currentDataset.fields_info?.fields?.length || 0 }}
          </el-descriptions-item>
          <el-descriptions-item label="示例数据条数">
            {{ currentDataset.sample_data?.length || 0 }}
          </el-descriptions-item>
        </el-descriptions>
        
        <el-divider />
        
        <div class="fields-section">
          <h4>字段列表</h4>
          <el-tag
            v-for="field in currentDataset.fields_info?.fields || []"
            :key="field"
            class="field-tag"
          >
            {{ field }}
          </el-tag>
        </div>
        
        <el-divider />
        
        <div class="sample-data-section">
          <h4>示例数据</h4>
          <el-table
            :data="currentDataset.sample_data || []"
            size="small"
            max-height="300"
            v-loading="detailLoading"
          >
            <el-table-column
              v-for="field in currentDataset.fields_info?.fields || []"
              :key="field"
              :prop="field"
              :label="field"
              show-overflow-tooltip
            />
          </el-table>
        </div>
      </div>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { Plus, Search, Refresh, DataBoard, Connection, View, Delete } from '@element-plus/icons-vue'
import { datasetApi } from '../api/dataset'

const datasets = ref([])
const loading = ref(false)
const searchName = ref('')
const createDialogVisible = ref(false)
const detailDialogVisible = ref(false)
const currentDataset = ref(null)
const detailLoading = ref(false)
const creating = ref(false)

// 创建表单
const createFormRef = ref()
const createForm = reactive({
  name: '',
  description: '',
  data_source: {
    url: '',
    method: 'GET',
    data_path: '',
    headers: ''
  }
})

// 表单验证规则
const createRules = {
  name: [
    { required: true, message: '请输入数据集名称', trigger: 'blur' }
  ],
  'data_source.url': [
    { required: true, message: '请输入数据接口URL', trigger: 'blur' }
  ]
}

onMounted(() => {
  loadDatasets()
})

// 加载数据集列表
const loadDatasets = async () => {
  loading.value = true
  try {
    const params = {}
    if (searchName.value) params.name = searchName.value
    
    const data = await datasetApi.getDatasets(params)
    datasets.value = data
  } catch (error) {
    ElMessage.error('加载数据集列表失败')
    console.error(error)
  } finally {
    loading.value = false
  }
}

// 搜索处理
const handleSearch = () => {
  loadDatasets()
}

// 显示创建表单
const showCreateForm = () => {
  createDialogVisible.value = true
  resetCreateForm()
}

// 重置创建表单
const resetCreateForm = () => {
  createForm.name = ''
  createForm.description = ''
  createForm.data_source = {
    url: '',
    method: 'GET',
    data_path: '',
    headers: ''
  }
  if (createFormRef.value) {
    createFormRef.value.resetFields()
  }
}

// 创建数据集
const handleCreateDataset = async () => {
  if (!createFormRef.value) return

  try {
    await createFormRef.value.validate()
    
    creating.value = true

    // 处理数据格式
    const submitData = {
      ...createForm,
      data_source: {
        ...createForm.data_source,
        headers: createForm.data_source.headers ? JSON.parse(createForm.data_source.headers) : {}
      }
    }

    await datasetApi.createDataset(submitData)
    
    ElMessage.success('数据集创建成功')
    createDialogVisible.value = false
    loadDatasets()
  } catch (error) {
    if (error !== false) { // 不是表单验证错误
      ElMessage.error('创建数据集失败')
      console.error(error)
    }
  } finally {
    creating.value = false
  }
}

// 查看数据集
const viewDataset = (dataset) => {
  currentDataset.value = dataset
  detailDialogVisible.value = true
}

// 测试数据集
const testDataset = async (dataset) => {
  try {
    const result = await datasetApi.testDataset(dataset.id)
    
    if (result.success) {
      ElMessage.success(`测试成功！获取到 ${result.data_count} 条数据，${result.fields.length} 个字段`)
      loadDatasets() // 刷新列表以更新字段信息
    } else {
      ElMessage.error(`测试失败: ${result.message}`)
    }
  } catch (error) {
    ElMessage.error('测试数据集失败')
    console.error(error)
  }
}

// 预览数据集
const previewDataset = (dataset) => {
  currentDataset.value = dataset
  detailDialogVisible.value = true
}

// 删除数据集
const deleteDataset = async (dataset) => {
  try {
    await ElMessageBox.confirm(
      `确定要删除数据集"${dataset.name}"吗？`,
      '确认删除',
      {
        confirmButtonText: '确定',
        cancelButtonText: '取消',
        type: 'warning'
      }
    )
    
    await datasetApi.deleteDataset(dataset.id)
    ElMessage.success('删除成功')
    loadDatasets()
  } catch (error) {
    if (error !== 'cancel') {
      ElMessage.error('删除失败')
      console.error(error)
    }
  }
}

// 关闭创建对话框
const handleCreateDialogClose = () => {
  createDialogVisible.value = false
  resetCreateForm()
}

// 关闭详情对话框
const handleDetailDialogClose = () => {
  detailDialogVisible.value = false
  currentDataset.value = null
}

// 格式化日期
const formatDate = (dateString) => {
  return new Date(dateString).toLocaleString('zh-CN')
}
</script>

<style scoped>
.datasets {
  padding: 20px;
}

.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.filter-section {
  margin-bottom: 20px;
}

.datasets-grid {
  min-height: 400px;
}

.dataset-card {
  margin-bottom: 20px;
  cursor: pointer;
  transition: all 0.3s;
}

.dataset-card:hover {
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.1);
}

.dataset-preview {
  display: flex;
  align-items: center;
  margin-bottom: 15px;
}

.dataset-icon {
  margin-right: 15px;
}

.dataset-info h3 {
  margin: 0 0 5px 0;
  color: #303133;
}

.dataset-info p {
  margin: 0 0 10px 0;
  color: #606266;
  font-size: 14px;
}

.dataset-actions {
  display: flex;
  justify-content: flex-end;
  gap: 10px;
}

.dataset-detail {
  padding: 20px 0;
}

.fields-section h4,
.sample-data-section h4 {
  margin-bottom: 15px;
  color: #303133;
}

.field-tag {
  margin: 5px;
}

.sample-data-section {
  margin-top: 20px;
}
</style>

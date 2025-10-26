<template>
  <div class="create-chart">
    <el-page-header @back="goBack" content="创建图表">
      <template #extra>
        <el-button type="primary" @click="submitForm" :loading="submitting">
          <el-icon><Loading v-if="submitting" /></el-icon>
          创建图表
        </el-button>
      </template>
    </el-page-header>

    <el-form
      ref="formRef"
      :model="form"
      :rules="rules"
      label-width="120px"
      class="chart-form"
    >
      <!-- 基础信息 -->
      <el-card class="form-section">
        <template #header>
          <span>基础信息</span>
        </template>
        
        <el-row :gutter="20">
          <el-col :span="12">
            <el-form-item label="图表名称" prop="name" required>
              <el-input v-model="form.name" placeholder="请输入图表名称" />
            </el-form-item>
          </el-col>
          <el-col :span="12">
            <el-form-item label="图表类型" prop="chart_type" required>
              <el-select v-model="form.chart_type" placeholder="请选择图表类型" @change="handleChartTypeChange">
                <el-option label="折线图" value="line" />
                <el-option label="柱状图" value="bar" />
                <el-option label="饼图" value="pie" />
                <el-option label="表格" value="table" />
              </el-select>
            </el-form-item>
          </el-col>
        </el-row>
        
        <el-form-item label="图表描述">
          <el-input
            v-model="form.description"
            type="textarea"
            :rows="3"
            placeholder="请输入图表描述"
          />
        </el-form-item>
      </el-card>

      <!-- 数据源配置 -->
      <el-card class="form-section">
        <template #header>
          <div class="section-header">
            <span>数据源配置</span>
            <el-button size="small" @click="testDataSource" v-if="!form.dataset_id">
              <el-icon><Connection /></el-icon>
              测试连接
            </el-button>
          </div>
        </template>
        
        <el-form-item label="数据源类型">
          <el-radio-group v-model="dataSourceType" @change="handleDataSourceTypeChange">
            <el-radio label="dataset">使用数据集</el-radio>
            <el-radio label="direct">直接配置</el-radio>
          </el-radio-group>
        </el-form-item>
        
        <!-- 数据集选择 -->
        <div v-if="dataSourceType === 'dataset'">
          <el-form-item label="选择数据集" prop="dataset_id" required>
            <el-select
              v-model="form.dataset_id"
              placeholder="请选择数据集"
              @change="handleDatasetChange"
              clearable
              filterable
            >
              <el-option
                v-for="dataset in availableDatasets"
                :key="dataset.id"
                :label="dataset.name"
                :value="dataset.id"
              >
                <span>{{ dataset.name }}</span>
                <span style="float: right; color: #8492a6; font-size: 13px">
                  {{ dataset.fields_info?.fields?.length || 0 }} 个字段
                </span>
              </el-option>
            </el-select>
          </el-form-item>
          
          <div v-if="selectedDataset" class="dataset-info">
            <el-alert
              :title="`数据集: ${selectedDataset.name}`"
              type="info"
              :closable="false"
              show-icon
            >
              <template #default>
                <p>{{ selectedDataset.description || '暂无描述' }}</p>
                <p>字段数量: {{ selectedDataset.fields_info?.fields?.length || 0 }}</p>
                <p>数据源: {{ selectedDataset.data_source.url }}</p>
              </template>
            </el-alert>
          </div>
        </div>
        
        <!-- 直接配置数据源 -->
        <div v-if="dataSourceType === 'direct'">
          <el-row :gutter="20">
            <el-col :span="16">
              <el-form-item label="数据接口URL" prop="data_source.url" required>
                <el-input v-model="form.data_source.url" placeholder="请输入数据接口URL" />
              </el-form-item>
            </el-col>
            <el-col :span="8">
              <el-form-item label="请求方法">
                <el-select v-model="form.data_source.method">
                  <el-option label="GET" value="GET" />
                  <el-option label="POST" value="POST" />
                  <el-option label="PUT" value="PUT" />
                </el-select>
              </el-form-item>
            </el-col>
          </el-row>
          
          <el-row :gutter="20">
            <el-col :span="12">
              <el-form-item label="数据路径">
                <el-input
                  v-model="form.data_source.data_path"
                  placeholder="如: data.items"
                />
                <div class="form-tip">指定数据在响应中的路径，如 data.items</div>
              </el-form-item>
            </el-col>
            <el-col :span="12">
              <el-form-item label="请求头">
                <el-input
                  v-model="form.data_source.headers"
                  type="textarea"
                  :rows="2"
                  placeholder='{"Authorization": "Bearer token"}'
                />
                <div class="form-tip">JSON格式的请求头配置</div>
              </el-form-item>
            </el-col>
          </el-row>
        </div>
      </el-card>

      <!-- 字段映射配置 -->
      <el-card class="form-section">
        <template #header>
          <div class="section-header">
            <span>字段映射配置</span>
            <el-button size="small" @click="getAvailableFields">
              <el-icon><List /></el-icon>
              获取字段
            </el-button>
          </div>
        </template>
        
        <!-- 根据图表类型显示不同的字段配置 -->
        <div v-if="form.chart_type === 'line' || form.chart_type === 'bar'">
          <!-- 折线图和柱状图配置 -->
          <el-row :gutter="20">
            <el-col :span="12">
              <el-form-item label="X轴字段" prop="field_mapping.x_axis" required>
                <el-select v-model="form.field_mapping.x_axis" placeholder="请选择X轴字段" clearable>
                  <el-option
                    v-for="field in availableFields"
                    :key="field"
                    :label="field"
                    :value="field"
                  />
                </el-select>
                <!-- X轴字段操作配置 -->
                <div v-if="form.field_mapping.x_axis" class="field-operation">
                  <el-form-item label="X轴字段操作">
                    <el-select v-model="form.field_mapping.x_axis_operation.string_operation.operation" placeholder="选择操作类型" clearable>
                      <el-option label="截取字符串" value="substring" />
                      <el-option label="替换字符串" value="replace" />
                      <el-option label="去除空格" value="trim" />
                      <el-option label="转大写" value="upper" />
                      <el-option label="转小写" value="lower" />
                    </el-select>
                  </el-form-item>
                  <div v-if="form.field_mapping.x_axis_operation.string_operation.operation === 'substring'" class="operation-params">
                    <el-input-number v-model="form.field_mapping.x_axis_operation.string_operation.start" placeholder="开始位置" :min="0" />
                    <el-input-number v-model="form.field_mapping.x_axis_operation.string_operation.length" placeholder="截取长度" :min="1" />
                  </div>
                  <div v-if="form.field_mapping.x_axis_operation.string_operation.operation === 'replace'" class="operation-params">
                    <el-input v-model="form.field_mapping.x_axis_operation.string_operation.old_str" placeholder="要替换的字符串" />
                    <el-input v-model="form.field_mapping.x_axis_operation.string_operation.new_str" placeholder="替换后的字符串" />
                  </div>
                </div>
              </el-form-item>
            </el-col>
            <el-col :span="12">
              <el-form-item label="Y轴字段" prop="field_mapping.y_axis" required>
                <el-select v-model="form.field_mapping.y_axis" placeholder="请选择Y轴字段" clearable>
                  <el-option
                    v-for="field in availableFields"
                    :key="field"
                    :label="field"
                    :value="field"
                  />
                </el-select>
              </el-form-item>
            </el-col>
          </el-row>
          
          <el-row :gutter="20">
            <el-col :span="12">
              <el-form-item label="维度字段">
                <el-select
                  v-model="form.field_mapping.dimensions"
                  multiple
                  placeholder="请选择维度字段"
                  clearable
                >
                  <el-option
                    v-for="field in availableFields"
                    :key="field"
                    :label="field"
                    :value="field"
                  />
                </el-select>
              </el-form-item>
            </el-col>
            <el-col :span="12">
              <el-form-item label="指标字段">
                <el-select
                  v-model="form.field_mapping.metrics"
                  multiple
                  placeholder="请选择指标字段"
                  clearable
                >
                  <el-option
                    v-for="field in availableFields"
                    :key="field"
                    :label="field"
                    :value="field"
                  />
                </el-select>
              </el-form-item>
            </el-col>
          </el-row>
        </div>
        
        <div v-else-if="form.chart_type === 'pie'">
          <!-- 饼图配置 -->
          <el-row :gutter="20">
            <el-col :span="12">
              <el-form-item label="分类字段" prop="field_mapping.x_axis" required>
                <el-select v-model="form.field_mapping.x_axis" placeholder="请选择分类字段" clearable>
                  <el-option
                    v-for="field in availableFields"
                    :key="field"
                    :label="field"
                    :value="field"
                  />
                </el-select>
              </el-form-item>
            </el-col>
            <el-col :span="12">
              <el-form-item label="数值字段" prop="field_mapping.y_axis" required>
                <el-select v-model="form.field_mapping.y_axis" placeholder="请选择数值字段" clearable>
                  <el-option
                    v-for="field in availableFields"
                    :key="field"
                    :label="field"
                    :value="field"
                  />
                </el-select>
              </el-form-item>
            </el-col>
          </el-row>
          
          <el-row :gutter="20">
            <el-col :span="12">
              <el-form-item label="维度字段">
                <el-select
                  v-model="form.field_mapping.dimensions"
                  multiple
                  placeholder="请选择维度字段"
                  clearable
                >
                  <el-option
                    v-for="field in availableFields"
                    :key="field"
                    :label="field"
                    :value="field"
                  />
                </el-select>
              </el-form-item>
            </el-col>
            <el-col :span="12">
              <el-form-item label="指标字段">
                <el-select
                  v-model="form.field_mapping.metrics"
                  multiple
                  placeholder="请选择指标字段"
                  clearable
                >
                  <el-option
                    v-for="field in availableFields"
                    :key="field"
                    :label="field"
                    :value="field"
                  />
                </el-select>
              </el-form-item>
            </el-col>
          </el-row>
        </div>
        
        <div v-else-if="form.chart_type === 'table'">
          <!-- 表格配置 -->
          <el-form-item label="表格类型" prop="field_mapping.table_config.table_type" required>
            <el-radio-group v-model="form.field_mapping.table_config.table_type">
              <el-radio label="view">视图表格</el-radio>
              <el-radio label="aggregate">聚合表格</el-radio>
            </el-radio-group>
          </el-form-item>
          
          <div v-if="form.field_mapping.table_config.table_type === 'aggregate'">
            <el-row :gutter="20">
              <el-col :span="12">
                <el-form-item label="聚合维度" prop="field_mapping.table_config.dimensions" required>
                  <el-select
                    v-model="form.field_mapping.table_config.dimensions"
                    multiple
                    placeholder="请选择聚合维度"
                    clearable
                  >
                    <el-option
                      v-for="field in availableFields"
                      :key="field"
                      :label="field"
                      :value="field"
                    />
                  </el-select>
                </el-form-item>
              </el-col>
              <el-col :span="12">
                <el-form-item label="分页大小">
                  <el-input-number v-model="form.field_mapping.table_config.page_size" :min="1" :max="100" />
                </el-form-item>
              </el-col>
            </el-row>
            
            <!-- 聚合表格的指标配置 -->
            <el-form-item label="指标配置">
              <div class="table-metrics-config">
                <div v-for="(metric, index) in form.field_mapping.table_config.metrics" :key="index" class="table-metric-item">
                  <el-row :gutter="10" align="middle">
                    <el-col :span="6">
                      <el-select v-model="metric.field" placeholder="选择字段">
                        <el-option
                          v-for="field in availableFields"
                          :key="field"
                          :label="field"
                          :value="field"
                        />
                      </el-select>
                    </el-col>
                    <el-col :span="4">
                      <el-select v-model="metric.calculation" placeholder="统计方式">
                        <el-option label="求和" value="sum" />
                        <el-option label="平均值" value="avg" />
                        <el-option label="计数" value="count" />
                        <el-option label="最大值" value="max" />
                        <el-option label="最小值" value="min" />
                        <el-option label="去重计数" value="distinct_count" />
                      </el-select>
                    </el-col>
                    <el-col :span="6">
                      <el-input v-model="metric.alias" placeholder="指标别名（可选）" />
                    </el-col>
                    <el-col :span="2">
                      <el-button type="danger" @click="removeTableMetric(index)">删除</el-button>
                    </el-col>
                  </el-row>
                </div>
                <el-button @click="addTableMetric">添加指标配置</el-button>
              </div>
            </el-form-item>
          </div>
          
          <el-form-item v-if="form.field_mapping.table_config.table_type === 'view'" label="指标字段">
            <el-select
              v-model="form.field_mapping.metrics"
              multiple
              placeholder="请选择指标字段"
              clearable
            >
              <el-option
                v-for="field in availableFields"
                :key="field"
                :label="field"
                :value="field"
              />
            </el-select>
          </el-form-item>
        </div>

        <!-- 指标配置 -->
        <div v-if="form.chart_type !== 'table'" class="metrics-config">
          <el-divider content-position="left">指标配置</el-divider>
          
          <div class="metric-configs">
            <div v-for="(metric, index) in form.field_mapping.metric_configs" :key="index" class="metric-item">
              <el-row :gutter="10">
                <el-col :span="6">
                  <el-select v-model="metric.field" placeholder="选择字段">
                    <el-option
                      v-for="field in availableFields"
                      :key="field"
                      :label="field"
                      :value="field"
                    />
                  </el-select>
                </el-col>
                <el-col :span="4">
                  <el-select v-model="metric.calculation" placeholder="计算方式">
                    <el-option label="计数" value="count" />
                    <el-option label="求和" value="sum" />
                    <el-option label="平均值" value="avg" />
                    <el-option label="最大值" value="max" />
                    <el-option label="最小值" value="min" />
                    <el-option label="去重计数" value="distinct_count" />
                  </el-select>
                </el-col>
                <el-col :span="4">
                  <el-input v-model="metric.alias" placeholder="别名" />
                </el-col>
                <el-col :span="2">
                  <el-button type="danger" @click="removeMetricConfig(index)">删除</el-button>
                </el-col>
              </el-row>
            </div>
            <el-button @click="addMetricConfig">添加指标配置</el-button>
          </div>
        </div>

        <!-- 衍生指标配置 -->
        <div v-if="form.chart_type !== 'table'" class="derived-metrics">
          <el-divider content-position="left">衍生指标配置</el-divider>
          
          <div class="derived-metric-configs">
            <div v-for="(derived, index) in form.field_mapping.derived_metrics" :key="index" class="derived-item">
              <el-row :gutter="10">
                <el-col :span="4">
                  <el-input v-model="derived.name" placeholder="指标名称" />
                </el-col>
                <el-col :span="6">
                  <el-input v-model="derived.formula" placeholder="计算公式，如: field1 + field2" />
                </el-col>
                <el-col :span="4">
                  <el-select v-model="derived.fields" multiple placeholder="参与字段">
                    <el-option
                      v-for="field in availableFields"
                      :key="field"
                      :label="field"
                      :value="field"
                    />
                  </el-select>
                </el-col>
                <el-col :span="2">
                  <el-button type="danger" @click="removeDerivedMetric(index)">删除</el-button>
                </el-col>
              </el-row>
            </div>
            <el-button @click="addDerivedMetric">添加衍生指标</el-button>
          </div>
        </div>
      </el-card>

      <!-- 字段选择对话框 -->
      <el-dialog
        v-model="fieldsDialogVisible"
        title="可用字段"
        width="60%"
        :before-close="handleFieldsDialogClose"
      >
        <div v-loading="fieldsLoading" class="fields-list">
          <el-tag
            v-for="field in availableFields"
            :key="field"
            class="field-tag"
            @click="selectField(field)"
          >
            {{ field }}
          </el-tag>
        </div>
      </el-dialog>
    </el-form>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted, computed } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage, ElMessageBox } from 'element-plus'
import { Connection, List, Loading } from '@element-plus/icons-vue'
import { chartApi } from '../api/chart'
import { datasetApi } from '../api/dataset'

const router = useRouter()
const formRef = ref()
const submitting = ref(false)
const availableFields = ref([])
const fieldsDialogVisible = ref(false)
const fieldsLoading = ref(false)
const dataSourceType = ref('dataset')
const availableDatasets = ref([])
const selectedDataset = ref(null)

// 表单数据
const form = reactive({
  name: '',
  description: '',
  chart_type: 'line',
  dataset_id: null,
  data_source: {
    url: '',
    method: 'GET',
    headers: '',
    data_path: ''
  },
  field_mapping: {
    x_axis: '',
    y_axis: '',
    dimensions: [],
    metrics: [],
    x_axis_operation: {
      field: '',
      string_operation: {
        operation: '',
        start: null,
        length: null,
        old_str: '',
        new_str: ''
      }
    },
    dimension_operations: [],
    metric_configs: [],
    derived_metrics: [],
    table_config: {
      table_type: 'view',
      dimensions: [],
      metrics: [{
        field: '',
        calculation: 'sum',
        alias: ''
      }],
      page_size: 20
    }
  }
})

// 动态表单验证规则
const getRules = () => {
  const baseRules = {
    name: [
      { required: true, message: '请输入图表名称', trigger: 'blur' }
    ],
    chart_type: [
      { required: true, message: '请选择图表类型', trigger: 'change' }
    ]
  }

  // 数据源验证
  if (dataSourceType.value === 'dataset') {
    baseRules.dataset_id = [
      { required: true, message: '请选择数据集', trigger: 'change' }
    ]
  } else {
    baseRules['data_source.url'] = [
      { required: true, message: '请输入数据接口URL', trigger: 'blur' }
    ]
  }

  // 根据图表类型添加字段验证
  if (form.chart_type === 'line' || form.chart_type === 'bar') {
    baseRules['field_mapping.x_axis'] = [
      { required: true, message: '请选择X轴字段', trigger: 'change' }
    ]
    baseRules['field_mapping.y_axis'] = [
      { required: true, message: '请选择Y轴字段', trigger: 'change' }
    ]
  } else if (form.chart_type === 'pie') {
    baseRules['field_mapping.x_axis'] = [
      { required: true, message: '请选择分类字段', trigger: 'change' }
    ]
    baseRules['field_mapping.y_axis'] = [
      { required: true, message: '请选择数值字段', trigger: 'change' }
    ]
  } else if (form.chart_type === 'table') {
    baseRules['field_mapping.table_config.table_type'] = [
      { required: true, message: '请选择表格类型', trigger: 'change' }
    ]
    if (form.field_mapping.table_config.table_type === 'aggregate') {
      baseRules['field_mapping.table_config.dimensions'] = [
        { required: true, message: '请选择聚合维度', trigger: 'change' }
      ]
    }
  }

  return baseRules
}

// 计算属性形式的验证规则
const rules = computed(() => getRules())

onMounted(() => {
  loadDatasets()
})

// 加载数据集列表
const loadDatasets = async () => {
  try {
    const data = await datasetApi.getDatasets()
    availableDatasets.value = data
  } catch (error) {
    console.error('加载数据集列表失败:', error)
  }
}

// 处理图表类型变化
const handleChartTypeChange = (type) => {
  // 重置字段映射
  form.field_mapping.x_axis = ''
  form.field_mapping.y_axis = ''
  form.field_mapping.dimensions = []
  form.field_mapping.metrics = []
  form.field_mapping.metric_configs = []
  form.field_mapping.derived_metrics = []
  
  // 根据图表类型设置默认值
  if (type === 'table') {
    form.field_mapping.table_config.table_type = 'view'
    form.field_mapping.table_config.dimensions = []
    // 初始化表格指标配置
    form.field_mapping.table_config.metrics = [{
      field: '',
      calculation: 'sum',
      alias: ''
    }]
  }
  
  // 清除表单验证状态
  if (formRef.value) {
    formRef.value.clearValidate()
  }
}

// 处理数据源类型变化
const handleDataSourceTypeChange = (type) => {
  if (type === 'dataset') {
    form.dataset_id = null
    form.data_source = {
      url: '',
      method: 'GET',
      headers: '',
      data_path: ''
    }
  } else {
    form.dataset_id = null
    selectedDataset.value = null
  }
  availableFields.value = []
  
  // 清除表单验证状态
  if (formRef.value) {
    formRef.value.clearValidate()
  }
}

// 处理数据集选择变化
const handleDatasetChange = async (datasetId) => {
  if (datasetId) {
    try {
      const dataset = await datasetApi.getDataset(datasetId)
      selectedDataset.value = dataset
      availableFields.value = dataset.fields_info?.fields || []
    } catch (error) {
      ElMessage.error('获取数据集信息失败')
      console.error(error)
    }
  } else {
    selectedDataset.value = null
    availableFields.value = []
  }
}

// 测试数据源
const testDataSource = async () => {
  if (!form.data_source.url) {
    ElMessage.warning('请先输入数据接口URL')
    return
  }

  try {
    const testResult = await chartApi.testDataSource({
      url: form.data_source.url,
      method: form.data_source.method,
      headers: form.data_source.headers || '{}',
      params: '{}',
      body: '{}',
      data_path: form.data_source.data_path || ''
    })

    if (testResult.success) {
      ElMessage.success('数据源连接成功')
      availableFields.value = testResult.sample_data.length > 0 
        ? Object.keys(testResult.sample_data[0])
        : []
    } else {
      ElMessage.error(`数据源连接失败: ${testResult.message}`)
    }
  } catch (error) {
    ElMessage.error('测试数据源失败')
    console.error(error)
  }
}

// 获取可用字段
const getAvailableFields = async () => {
  if (dataSourceType.value === 'dataset') {
    if (!form.dataset_id) {
      ElMessage.warning('请先选择数据集')
      return
    }
    
    // 从数据集获取字段
    try {
      const fields = await datasetApi.getDatasetFields(form.dataset_id)
      availableFields.value = fields.fields
      ElMessage.success(`获取到 ${fields.fields.length} 个字段`)
    } catch (error) {
      ElMessage.error('获取字段失败')
      console.error(error)
    }
  } else {
    if (!form.data_source.url) {
      ElMessage.warning('请先输入数据接口URL')
      return
    }

    fieldsLoading.value = true
    fieldsDialogVisible.value = true

    try {
      // 先测试数据源
      const testResult = await chartApi.testDataSource({
        url: form.data_source.url,
        method: form.data_source.method,
        headers: form.data_source.headers || '{}',
        params: '{}',
        body: '{}',
        data_path: form.data_source.data_path || ''
      })

      if (testResult.success) {
        availableFields.value = testResult.sample_data.length > 0 
          ? Object.keys(testResult.sample_data[0])
          : []
      } else {
        ElMessage.error(`获取字段失败: ${testResult.message}`)
        availableFields.value = []
      }
    } catch (error) {
      ElMessage.error('获取字段失败')
      console.error(error)
    } finally {
      fieldsLoading.value = false
    }
  }
}

// 选择字段
const selectField = (field) => {
  console.log('选择字段:', field)
  fieldsDialogVisible.value = false
}

// 添加指标配置
const addMetricConfig = () => {
  form.field_mapping.metric_configs.push({
    field: '',
    calculation: '',
    alias: ''
  })
}

// 删除指标配置
const removeMetricConfig = (index) => {
  form.field_mapping.metric_configs.splice(index, 1)
}

// 添加表格指标配置
const addTableMetric = () => {
  form.field_mapping.table_config.metrics.push({
    field: '',
    calculation: 'sum',
    alias: ''
  })
}

// 删除表格指标配置
const removeTableMetric = (index) => {
  form.field_mapping.table_config.metrics.splice(index, 1)
}

// 添加衍生指标
const addDerivedMetric = () => {
  form.field_mapping.derived_metrics.push({
    name: '',
    formula: '',
    fields: []
  })
}

// 删除衍生指标
const removeDerivedMetric = (index) => {
  form.field_mapping.derived_metrics.splice(index, 1)
}

// 提交表单
const submitForm = async () => {
  if (!formRef.value) return

  try {
    await formRef.value.validate()
    
    submitting.value = true

    // 处理数据格式
    const submitData = {
      ...form,
      data_source: dataSourceType.value === 'dataset' ? null : {
        ...form.data_source,
        headers: form.data_source.headers ? JSON.parse(form.data_source.headers) : {}
      }
    }

    await chartApi.createChart(submitData)
    
    ElMessage.success('图表创建成功')
    router.push('/charts')

  } catch (error) {
    if (error !== false) { // 不是表单验证错误
      ElMessage.error('创建图表失败')
      console.error(error)
    }
  } finally {
    submitting.value = false
  }
}

// 返回
const goBack = () => {
  router.back()
}

// 关闭字段对话框
const handleFieldsDialogClose = () => {
  fieldsDialogVisible.value = false
}
</script>

<style scoped>
.create-chart {
  padding: 20px;
}

.chart-form {
  margin-top: 20px;
}

.form-section {
  margin-bottom: 20px;
}

.section-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.form-tip {
  font-size: 12px;
  color: #909399;
  margin-top: 4px;
}

.dataset-info {
  margin-top: 15px;
}

.dataset-info .el-alert {
  margin-bottom: 0;
}

.field-operation {
  margin-top: 10px;
  padding: 10px;
  background-color: #f5f7fa;
  border-radius: 4px;
}

.operation-params {
  display: flex;
  gap: 10px;
  margin-top: 10px;
}

.metrics-config,
.derived-metrics {
  margin-top: 20px;
}

.metric-item,
.derived-item {
  margin-bottom: 10px;
  padding: 10px;
  border: 1px solid #e4e7ed;
  border-radius: 4px;
}

.fields-list {
  max-height: 400px;
  overflow-y: auto;
}

.field-tag {
  margin: 5px;
  cursor: pointer;
}

.field-tag:hover {
  background-color: #409eff;
  color: white;
}

.table-metrics-config {
  margin-top: 10px;
}

.table-metric-item {
  margin-bottom: 10px;
  padding: 10px;
  border: 1px solid #e4e7ed;
  border-radius: 4px;
}
</style>

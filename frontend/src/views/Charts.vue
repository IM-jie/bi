<template>
  <div class="charts">
    <el-card>
      <template #header>
        <div class="card-header">
          <span>图表管理</span>
          <el-button type="primary" @click="$router.push('/create')">
            <el-icon><Plus /></el-icon>
            创建图表
          </el-button>
        </div>
      </template>

      <!-- 搜索和筛选 -->
      <div class="filter-section">
        <el-row :gutter="20">
          <el-col :span="8">
            <el-input
              v-model="searchName"
              placeholder="搜索图表名称"
              @input="handleSearch"
              clearable
            >
              <template #prefix>
                <el-icon><Search /></el-icon>
              </template>
            </el-input>
          </el-col>
          <el-col :span="6">
            <el-select
              v-model="filterType"
              placeholder="选择图表类型"
              @change="handleSearch"
              clearable
            >
              <el-option label="全部类型" value="" />
              <el-option label="折线图" value="line" />
              <el-option label="柱状图" value="bar" />
              <el-option label="饼图" value="pie" />
              <el-option label="表格" value="table" />
            </el-select>
          </el-col>
          <el-col :span="4">
            <el-button @click="loadCharts">
              <el-icon><Refresh /></el-icon>
              刷新
            </el-button>
          </el-col>
          <el-col :span="6">
            <el-button-group>
              <el-button @click="showCacheStatus">
                <el-icon><View /></el-icon>
                缓存状态
              </el-button>
              <el-button type="warning" @click="clearAllCache">
                <el-icon><Delete /></el-icon>
                清除缓存
              </el-button>
            </el-button-group>
          </el-col>
        </el-row>
      </div>

      <!-- 图表列表 -->
      <div class="charts-grid" v-loading="loading">
        <el-row :gutter="20">
          <el-col :span="8" v-for="chart in charts" :key="chart.id">
            <el-card class="chart-card" @click="viewChart(chart)">
              <div class="chart-preview">
                <div class="chart-icon">
                  <el-icon size="40">
                    <component :is="getChartIcon(chart.chart_type)" />
                  </el-icon>
                </div>
                <div class="chart-info">
                  <h3>{{ chart.name }}</h3>
                  <p>{{ chart.description || '暂无描述' }}</p>
                  <el-tag :type="getChartTypeColor(chart.chart_type)">
                    {{ getChartTypeName(chart.chart_type) }}
                  </el-tag>
                </div>
              </div>
              <div class="chart-actions">
                <el-button size="small" @click.stop="refreshChart(chart)">
                  <el-icon><Refresh /></el-icon>
                  刷新
                </el-button>
                <el-button size="small" type="warning" @click.stop="clearChartCache(chart)">
                  <el-icon><Delete /></el-icon>
                  清除缓存
                </el-button>
                <el-button size="small" type="danger" @click.stop="deleteChart(chart)">
                  <el-icon><Delete /></el-icon>
                  删除
                </el-button>
              </div>
            </el-card>
          </el-col>
        </el-row>

        <el-empty v-if="!loading && charts.length === 0" description="暂无图表" />
      </div>
    </el-card>

    <!-- 图表详情对话框 -->
    <el-dialog
      v-model="chartDialogVisible"
      :title="currentChart?.name"
      width="80%"
      :before-close="handleDialogClose"
    >
      <div v-if="currentChart" class="chart-detail">
        <div class="chart-container" v-loading="chartLoading">
          <v-chart
            v-if="chartOption"
            :option="chartOption"
            style="height: 400px;"
          />
          <el-empty v-else description="图表数据加载中..." />
        </div>
        
        <el-divider />
        
        <div class="chart-info">
          <h4>图表信息</h4>
          <el-descriptions :column="2" border>
            <el-descriptions-item label="图表类型">
              {{ getChartTypeName(currentChart.chart_type) }}
            </el-descriptions-item>
            <el-descriptions-item label="创建时间">
              {{ formatDate(currentChart.created_at) }}
            </el-descriptions-item>
            <el-descriptions-item label="更新时间">
              {{ formatDate(currentChart.updated_at) }}
            </el-descriptions-item>
            <el-descriptions-item label="数据源">
              {{ currentChart.data_source.url }}
            </el-descriptions-item>
          </el-descriptions>
        </div>
      </div>
    </el-dialog>

    <!-- 缓存状态对话框 -->
    <el-dialog
      v-model="cacheStatusVisible"
      title="缓存状态"
      width="600px"
    >
      <div v-loading="cacheLoading">
        <el-descriptions :column="1" border>
          <el-descriptions-item label="缓存数量">
            {{ cacheStatus.cache_count || 0 }}
          </el-descriptions-item>
          <el-descriptions-item label="状态信息">
            {{ cacheStatus.message || '暂无缓存' }}
          </el-descriptions-item>
        </el-descriptions>
        
        <div v-if="cacheStatus.cache_keys && cacheStatus.cache_keys.length > 0" style="margin-top: 20px;">
          <h4>缓存键列表（前10个）:</h4>
          <el-tag
            v-for="key in cacheStatus.cache_keys"
            :key="key"
            style="margin: 2px;"
            size="small"
          >
            {{ key }}
          </el-tag>
        </div>
      </div>
      
      <template #footer>
        <el-button @click="cacheStatusVisible = false">关闭</el-button>
        <el-button type="warning" @click="clearAllCache">清除所有缓存</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { Plus, Search, Refresh, Delete, TrendCharts, DataAnalysis, DataBoard, Grid, View } from '@element-plus/icons-vue'
import { chartApi } from '../api/chart'
import { use } from 'echarts/core'
import { CanvasRenderer } from 'echarts/renderers'
import { LineChart, BarChart as EBarChart, PieChart as EPieChart } from 'echarts/charts'
import {
  TitleComponent,
  TooltipComponent,
  LegendComponent,
  GridComponent
} from 'echarts/components'
import VChart from 'vue-echarts'

// 注册ECharts组件
use([
  CanvasRenderer,
  LineChart,
  EBarChart,
  EPieChart,
  TitleComponent,
  TooltipComponent,
  LegendComponent,
  GridComponent
])

const charts = ref([])
const loading = ref(false)
const searchName = ref('')
const filterType = ref('')
const chartDialogVisible = ref(false)
const currentChart = ref(null)
const chartOption = ref(null)
const chartLoading = ref(false)

// 缓存相关
const cacheStatusVisible = ref(false)
const cacheLoading = ref(false)
const cacheStatus = ref({})

// 图表类型图标映射
const chartIcons = {
  line: TrendCharts,
  bar: DataAnalysis,
  pie: DataBoard,
  table: Grid
}

// 图表类型颜色映射
const chartTypeColors = {
  line: 'primary',
  bar: 'success',
  pie: 'warning',
  table: 'info'
}

// 图表类型名称映射
const chartTypeNames = {
  line: '折线图',
  bar: '柱状图',
  pie: '饼图',
  table: '表格'
}

onMounted(() => {
  loadCharts()
})

// 加载图表列表
const loadCharts = async () => {
  loading.value = true
  try {
    const params = {}
    if (searchName.value) params.name = searchName.value
    if (filterType.value) params.chart_type = filterType.value
    
    const data = await chartApi.getCharts(params)
    charts.value = data
  } catch (error) {
    ElMessage.error('加载图表列表失败')
    console.error(error)
  } finally {
    loading.value = false
  }
}

// 搜索处理
const handleSearch = () => {
  loadCharts()
}

// 获取图表图标
const getChartIcon = (type) => {
  return chartIcons[type] || TrendCharts
}

// 获取图表类型颜色
const getChartTypeColor = (type) => {
  return chartTypeColors[type] || 'primary'
}

// 获取图表类型名称
const getChartTypeName = (type) => {
  return chartTypeNames[type] || type
}

// 查看图表
const viewChart = async (chart) => {
  currentChart.value = chart
  chartDialogVisible.value = true
  await loadChartData(chart.id)
}

// 加载图表数据
const loadChartData = async (chartId) => {
  chartLoading.value = true
  try {
    const data = await chartApi.getChartData(chartId)
    chartOption.value = data.echarts_option
  } catch (error) {
    ElMessage.error('加载图表数据失败')
    console.error(error)
  } finally {
    chartLoading.value = false
  }
}

// 刷新图表
const refreshChart = async (chart) => {
  try {
    await chartApi.refreshChartData(chart.id)
    ElMessage.success('图表刷新成功')
    if (chartDialogVisible.value && currentChart.value?.id === chart.id) {
      await loadChartData(chart.id)
    }
  } catch (error) {
    ElMessage.error('刷新图表失败')
    console.error(error)
  }
}

// 删除图表
const deleteChart = async (chart) => {
  try {
    await ElMessageBox.confirm(
      `确定要删除图表"${chart.name}"吗？`,
      '确认删除',
      {
        confirmButtonText: '确定',
        cancelButtonText: '取消',
        type: 'warning'
      }
    )
    
    await chartApi.deleteChart(chart.id)
    ElMessage.success('删除成功')
    loadCharts()
  } catch (error) {
    if (error !== 'cancel') {
      ElMessage.error('删除失败')
      console.error(error)
    }
  }
}

// 关闭对话框
const handleDialogClose = () => {
  chartDialogVisible.value = false
  currentChart.value = null
  chartOption.value = null
}

// 格式化日期
const formatDate = (dateString) => {
  return new Date(dateString).toLocaleString('zh-CN')
}

// 缓存管理方法
// 显示缓存状态
const showCacheStatus = async () => {
  cacheStatusVisible.value = true
  cacheLoading.value = true
  try {
    const response = await chartApi.getCacheStatus()
    cacheStatus.value = response
  } catch (error) {
    ElMessage.error('获取缓存状态失败')
    console.error(error)
  } finally {
    cacheLoading.value = false
  }
}

// 清除所有缓存
const clearAllCache = async () => {
  try {
    await ElMessageBox.confirm(
      '确定要清除所有缓存吗？这将清除所有图表的数据缓存。',
      '确认清除缓存',
      {
        confirmButtonText: '确定',
        cancelButtonText: '取消',
        type: 'warning'
      }
    )
    
    const response = await chartApi.clearAllCache()
    if (response.success) {
      ElMessage.success('缓存清除成功')
      // 刷新缓存状态
      if (cacheStatusVisible.value) {
        showCacheStatus()
      }
    } else {
      ElMessage.error(response.message || '缓存清除失败')
    }
  } catch (error) {
    if (error !== 'cancel') {
      ElMessage.error('缓存清除失败')
      console.error(error)
    }
  }
}

// 清除特定图表缓存
const clearChartCache = async (chart) => {
  try {
    await ElMessageBox.confirm(
      `确定要清除图表"${chart.name}"的缓存吗？`,
      '确认清除缓存',
      {
        confirmButtonText: '确定',
        cancelButtonText: '取消',
        type: 'warning'
      }
    )
    
    const response = await chartApi.clearChartCache(chart.id)
    if (response.success) {
      ElMessage.success(response.message)
    } else {
      ElMessage.error(response.message || '缓存清除失败')
    }
  } catch (error) {
    if (error !== 'cancel') {
      ElMessage.error('缓存清除失败')
      console.error(error)
    }
  }
}
</script>

<style scoped>
.charts {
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

.charts-grid {
  min-height: 400px;
}

.chart-card {
  margin-bottom: 20px;
  cursor: pointer;
  transition: all 0.3s;
}

.chart-card:hover {
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.1);
}

.chart-preview {
  display: flex;
  align-items: center;
  margin-bottom: 15px;
}

.chart-icon {
  margin-right: 15px;
  color: #409eff;
}

.chart-info h3 {
  margin: 0 0 5px 0;
  color: #303133;
}

.chart-info p {
  margin: 0 0 10px 0;
  color: #606266;
  font-size: 14px;
}

.chart-actions {
  display: flex;
  justify-content: flex-end;
  gap: 10px;
}

.chart-detail {
  padding: 20px 0;
}

.chart-container {
  margin-bottom: 20px;
}

.chart-info h4 {
  margin-bottom: 15px;
  color: #303133;
}
</style>

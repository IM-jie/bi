import axios from 'axios'

const API_BASE_URL = '/api'

// 创建axios实例
const api = axios.create({
  baseURL: API_BASE_URL,
  timeout: 10000
})

// 请求拦截器
api.interceptors.request.use(
  config => {
    return config
  },
  error => {
    return Promise.reject(error)
  }
)

// 响应拦截器
api.interceptors.response.use(
  response => {
    return response.data
  },
  error => {
    console.error('API Error:', error)
    return Promise.reject(error)
  }
)

// 图表相关API
export const chartApi = {
  // 获取图表列表
  getCharts(params = {}) {
    return api.get('/charts/', { params })
  },

  // 获取单个图表
  getChart(id) {
    return api.get(`/charts/${id}`)
  },

  // 创建图表
  createChart(data) {
    return api.post('/charts/', data)
  },

  // 更新图表
  updateChart(id, data) {
    return api.put(`/charts/${id}`, data)
  },

  // 删除图表
  deleteChart(id) {
    return api.delete(`/charts/${id}`)
  },

  // 获取图表数据
  getChartData(id) {
    return api.get(`/data/chart/${id}`)
  },

  // 刷新图表数据
  refreshChartData(id) {
    return api.post(`/data/chart/${id}/refresh`)
  },

  // 测试数据源
  testDataSource(params) {
    return api.get('/data/source/test', { params })
  },

  // 获取可用字段
  getAvailableFields(id) {
    return api.get(`/data/chart/${id}/fields`)
  },

  // 缓存管理
  // 清除所有缓存
  clearAllCache() {
    return api.post('/data/cache/clear')
  },

  // 获取缓存状态
  getCacheStatus() {
    return api.get('/data/cache/status')
  },

  // 清除特定图表缓存
  clearChartCache(id) {
    return api.delete(`/data/cache/clear/${id}`)
  }
}

// 演示数据API
export const demoApi = {
  // 获取示例数据
  getSampleData() {
    return api.get('/demo/sample-data')
  },

  // 获取演示图表配置
  getDemoCharts() {
    return api.get('/demo/demo-charts')
  }
}

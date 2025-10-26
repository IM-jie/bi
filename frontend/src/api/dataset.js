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

// 数据集相关API
export const datasetApi = {
  // 获取数据集列表
  getDatasets(params = {}) {
    return api.get('/datasets/', { params })
  },

  // 获取单个数据集
  getDataset(id) {
    return api.get(`/datasets/${id}`)
  },

  // 创建数据集
  createDataset(data) {
    return api.post('/datasets/', data)
  },

  // 更新数据集
  updateDataset(id, data) {
    return api.put(`/datasets/${id}`, data)
  },

  // 删除数据集
  deleteDataset(id) {
    return api.delete(`/datasets/${id}`)
  },

  // 测试数据集
  testDataset(id) {
    return api.post(`/datasets/${id}/test`)
  },

  // 获取数据集字段
  getDatasetFields(id) {
    return api.get(`/datasets/${id}/fields`)
  },

  // 预览数据集
  previewDataset(id) {
    return api.get(`/datasets/${id}/preview`)
  }
}

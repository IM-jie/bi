import { createRouter, createWebHistory } from 'vue-router'
import Home from '../views/Home.vue'
import Charts from '../views/Charts.vue'
import CreateChart from '../views/CreateChart.vue'
import FeatureDemo from '../views/FeatureDemo.vue'
import Datasets from '../views/Datasets.vue'

const routes = [
  {
    path: '/',
    name: 'Home',
    component: Home
  },
  {
    path: '/charts',
    name: 'Charts',
    component: Charts
  },
  {
    path: '/create',
    name: 'CreateChart',
    component: CreateChart
  },
  {
    path: '/datasets',
    name: 'Datasets',
    component: Datasets
  },
  {
    path: '/demo',
    name: 'FeatureDemo',
    component: FeatureDemo
  }
]

const router = createRouter({
  history: createWebHistory(),
  routes
})

export default router

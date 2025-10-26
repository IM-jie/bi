<template>
  <div class="feature-demo">
    <el-card>
      <template #header>
        <div class="card-header">
          <span>功能演示</span>
        </div>
      </template>

      <el-tabs v-model="activeTab" type="card">
        <!-- 字符串操作演示 -->
        <el-tab-pane label="字符串操作" name="string">
          <div class="demo-section">
            <h3>字符串截取操作</h3>
            <p>可以对X轴和维度字段进行字符串操作，包括截取、替换、大小写转换等。</p>
            
            <el-row :gutter="20">
              <el-col :span="12">
                <h4>原始数据示例：</h4>
                <el-table :data="stringDemoData" size="small">
                  <el-table-column prop="product_code" label="产品编码" />
                  <el-table-column prop="product_name" label="产品名称" />
                </el-table>
              </el-col>
              <el-col :span="12">
                <h4>截取前3位后的数据：</h4>
                <el-table :data="stringProcessedData" size="small">
                  <el-table-column prop="product_code" label="产品编码" />
                  <el-table-column prop="product_name" label="产品名称" />
                </el-table>
              </el-col>
            </el-row>
          </div>
        </el-tab-pane>

        <!-- 统计计算演示 -->
        <el-tab-pane label="统计计算" name="metrics">
          <div class="demo-section">
            <h3>Y轴统计计算</h3>
            <p>支持多种统计计算方式：计数、求和、平均值、最大值、最小值、去重计数。</p>
            
            <el-table :data="metricsDemoData" size="small">
              <el-table-column prop="region" label="地区" />
              <el-table-column prop="category" label="分类" />
              <el-table-column prop="sales" label="销售额" />
              <el-table-column prop="quantity" label="数量" />
              <el-table-column prop="sales_sum" label="销售额求和" />
              <el-table-column prop="quantity_avg" label="数量平均值" />
              <el-table-column prop="sales_max" label="销售额最大值" />
            </el-table>
          </div>
        </el-tab-pane>

        <!-- 衍生指标演示 -->
        <el-tab-pane label="衍生指标" name="derived">
          <div class="demo-section">
            <h3>衍生指标计算</h3>
            <p>基于现有字段通过数学运算生成新的指标，支持加减乘除操作。</p>
            
            <el-table :data="derivedDemoData" size="small">
              <el-table-column prop="product_name" label="产品名称" />
              <el-table-column prop="sales" label="销售额" />
              <el-table-column prop="cost" label="成本" />
              <el-table-column prop="profit" label="利润" />
              <el-table-column prop="profit_margin" label="利润率 (利润/销售额)" />
              <el-table-column prop="total_value" label="总价值 (销售额+利润)" />
            </el-table>
          </div>
        </el-tab-pane>

        <!-- 表格展示演示 -->
        <el-tab-pane label="表格展示" name="table">
          <div class="demo-section">
            <h3>表格展示功能</h3>
            <p>支持视图表格和聚合表格两种展示方式。</p>
            
            <el-row :gutter="20">
              <el-col :span="12">
                <h4>视图表格（原始数据）：</h4>
                <el-table :data="viewTableData" size="small" max-height="300">
                  <el-table-column prop="date" label="日期" width="100" />
                  <el-table-column prop="region" label="地区" width="80" />
                  <el-table-column prop="category" label="分类" width="80" />
                  <el-table-column prop="sales" label="销售额" />
                </el-table>
              </el-col>
              <el-col :span="12">
                <h4>聚合表格（按地区分类聚合）：</h4>
                <el-table :data="aggregateTableData" size="small" max-height="300">
                  <el-table-column prop="region" label="地区" width="80" />
                  <el-table-column prop="category" label="分类" width="80" />
                  <el-table-column prop="sales_sum" label="总销售额" />
                  <el-table-column prop="quantity_sum" label="总数量" />
                  <el-table-column prop="profit_avg" label="平均利润" />
                </el-table>
              </el-col>
            </el-row>
          </div>
        </el-tab-pane>
      </el-tabs>
    </el-card>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'

const activeTab = ref('string')

// 字符串操作演示数据
const stringDemoData = ref([
  { product_code: 'P0001', product_name: 'iPhone 15 Pro Max' },
  { product_code: 'P0002', product_name: 'MacBook Pro 16' },
  { product_code: 'P0003', product_name: 'iPad Air 5' },
  { product_code: 'P0004', product_name: 'Apple Watch 9' }
])

const stringProcessedData = ref([
  { product_code: 'P00', product_name: 'iPhone 15 Pro Max' },
  { product_code: 'P00', product_name: 'MacBook Pro 16' },
  { product_code: 'P00', product_name: 'iPad Air 5' },
  { product_code: 'P00', product_name: 'Apple Watch 9' }
])

// 统计计算演示数据
const metricsDemoData = ref([
  { region: '北京', category: '电子产品', sales: 50000, quantity: 100, sales_sum: 50000, quantity_avg: 100, sales_max: 50000 },
  { region: '上海', category: '电子产品', sales: 45000, quantity: 90, sales_sum: 45000, quantity_avg: 90, sales_max: 45000 },
  { region: '广州', category: '服装', sales: 30000, quantity: 150, sales_sum: 30000, quantity_avg: 150, sales_max: 30000 },
  { region: '深圳', category: '服装', sales: 35000, quantity: 120, sales_sum: 35000, quantity_avg: 120, sales_max: 35000 }
])

// 衍生指标演示数据
const derivedDemoData = ref([
  { product_name: 'iPhone 15', sales: 8000, cost: 5000, profit: 3000, profit_margin: 0.375, total_value: 11000 },
  { product_name: 'MacBook Pro', sales: 15000, cost: 10000, profit: 5000, profit_margin: 0.333, total_value: 20000 },
  { product_name: 'iPad Air', sales: 5000, cost: 3000, profit: 2000, profit_margin: 0.4, total_value: 7000 },
  { product_name: 'Apple Watch', sales: 3000, cost: 2000, profit: 1000, profit_margin: 0.333, total_value: 4000 }
])

// 视图表格演示数据
const viewTableData = ref([
  { date: '2024-01-01', region: '北京', category: '电子产品', sales: 50000 },
  { date: '2024-01-02', region: '上海', category: '电子产品', sales: 45000 },
  { date: '2024-01-03', region: '广州', category: '服装', sales: 30000 },
  { date: '2024-01-04', region: '深圳', category: '服装', sales: 35000 },
  { date: '2024-01-05', region: '北京', category: '电子产品', sales: 48000 },
  { date: '2024-01-06', region: '上海', category: '服装', sales: 32000 }
])

// 聚合表格演示数据
const aggregateTableData = ref([
  { region: '北京', category: '电子产品', sales_sum: 98000, quantity_sum: 200, profit_avg: 15000 },
  { region: '上海', category: '电子产品', sales_sum: 45000, quantity_sum: 90, profit_avg: 12000 },
  { region: '上海', category: '服装', sales_sum: 32000, quantity_sum: 160, profit_avg: 8000 },
  { region: '广州', category: '服装', sales_sum: 30000, quantity_sum: 150, profit_avg: 7500 },
  { region: '深圳', category: '服装', sales_sum: 35000, quantity_sum: 120, profit_avg: 8750 }
])

onMounted(() => {
  // 可以在这里加载演示数据
})
</script>

<style scoped>
.feature-demo {
  padding: 20px;
}

.demo-section {
  padding: 20px 0;
}

.demo-section h3 {
  color: #303133;
  margin-bottom: 10px;
}

.demo-section h4 {
  color: #606266;
  margin: 20px 0 10px 0;
  font-size: 14px;
}

.demo-section p {
  color: #909399;
  margin-bottom: 20px;
  line-height: 1.6;
}

.card-header {
  font-weight: bold;
  font-size: 16px;
}
</style>

<template>
  <div class="home">
    <el-row :gutter="20">
      <el-col :span="24">
        <el-card class="welcome-card">
          <template #header>
            <div class="card-header">
              <span>欢迎使用BI图表管理系统</span>
            </div>
          </template>
          <div class="welcome-content">
            <el-icon size="60" color="#409eff"><TrendCharts /></el-icon>
            <h2>数据可视化，让数据说话</h2>
            <p>支持多种图表类型，灵活的数据源配置，强大的字段映射功能</p>
            <el-space>
              <el-button type="primary" @click="$router.push('/charts')">
                <el-icon><TrendCharts /></el-icon>
                查看图表
              </el-button>
              <el-button type="success" @click="$router.push('/create')">
                <el-icon><Plus /></el-icon>
                创建图表
              </el-button>
            </el-space>
          </div>
        </el-card>
      </el-col>
    </el-row>

    <el-row :gutter="20" style="margin-top: 20px;">
      <el-col :span="8">
        <el-card class="feature-card">
          <div class="feature-content">
            <el-icon size="40" color="#67c23a"><DataBoard /></el-icon>
            <h3>多种图表类型</h3>
            <p>支持折线图、柱状图、饼图、表格等多种图表类型</p>
          </div>
        </el-card>
      </el-col>
      <el-col :span="8">
        <el-card class="feature-card">
          <div class="feature-content">
            <el-icon size="40" color="#e6a23c"><Connection /></el-icon>
            <h3>灵活数据源</h3>
            <p>支持HTTP接口数据源，支持多种请求方式和参数配置</p>
          </div>
        </el-card>
      </el-col>
      <el-col :span="8">
        <el-card class="feature-card">
          <div class="feature-content">
            <el-icon size="40" color="#f56c6c"><Setting /></el-icon>
            <h3>字段映射</h3>
            <p>灵活的字段映射配置，支持X轴、Y轴、维度、指标等配置</p>
          </div>
        </el-card>
      </el-col>
    </el-row>

    <el-row :gutter="20" style="margin-top: 20px;">
      <el-col :span="24">
        <el-card>
          <template #header>
            <div class="card-header">
              <span>快速开始</span>
            </div>
          </template>
          <el-steps :active="0" align-center>
            <el-step title="创建图表" description="配置图表基本信息和数据源" />
            <el-step title="字段映射" description="设置X轴、Y轴、维度等字段映射" />
            <el-step title="预览图表" description="预览生成的图表效果" />
            <el-step title="保存使用" description="保存图表配置并开始使用" />
          </el-steps>
        </el-card>
      </el-col>
    </el-row>
  </div>
</template>

<script setup>
import { TrendCharts, Plus, DataBoard, Connection, Setting } from '@element-plus/icons-vue'
</script>

<style scoped>
.home {
  padding: 20px;
}

.welcome-card {
  text-align: center;
  margin-bottom: 20px;
}

.welcome-content {
  padding: 40px 20px;
}

.welcome-content h2 {
  margin: 20px 0 10px 0;
  color: #303133;
}

.welcome-content p {
  color: #606266;
  margin-bottom: 30px;
}

.feature-card {
  height: 200px;
  display: flex;
  align-items: center;
  justify-content: center;
}

.feature-content {
  text-align: center;
}

.feature-content h3 {
  margin: 15px 0 10px 0;
  color: #303133;
}

.feature-content p {
  color: #606266;
  font-size: 14px;
  line-height: 1.5;
}

.card-header {
  font-weight: bold;
  font-size: 16px;
}
</style>

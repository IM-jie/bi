<template>
  <div id="app">
    <el-container>
      <el-header>
        <div class="header">
          <h1><el-icon><TrendCharts /></el-icon> BI图表管理系统</h1>
        </div>
      </el-header>
      <el-container>
        <el-aside width="300px">
          <el-menu
            :default-active="$route.path"
            class="sidebar-menu"
            router
          >
            <el-menu-item index="/">
              <el-icon><House /></el-icon>
              <span>首页</span>
            </el-menu-item>
            <el-menu-item index="/charts">
              <el-icon><TrendCharts /></el-icon>
              <span>图表管理</span>
            </el-menu-item>
            <el-menu-item index="/datasets">
              <el-icon><DataBoard /></el-icon>
              <span>数据集管理</span>
            </el-menu-item>
            <el-menu-item index="/create">
              <el-icon><Plus /></el-icon>
              <span>创建图表</span>
            </el-menu-item>
            <el-menu-item index="/demo">
              <el-icon><MagicStick /></el-icon>
              <span>功能演示</span>
            </el-menu-item>
          </el-menu>
        </el-aside>
        <el-main>
          <router-view />
        </el-main>
      </el-container>
    </el-container>
  </div>
</template>

<script setup>
import { House, TrendCharts, Plus, MagicStick, DataBoard } from '@element-plus/icons-vue'
</script>

<style scoped>
.header {
  display: flex;
  align-items: center;
  height: 100%;
  background: #409eff;
  color: white;
  padding: 0 20px;
}

.header h1 {
  margin: 0;
  display: flex;
  align-items: center;
  gap: 10px;
}

.sidebar-menu {
  height: 100vh;
  border-right: 1px solid #e6e6e6;
}

#app {
  height: 100vh;
}

.el-container {
  height: 100vh;
}

.el-header {
  padding: 0;
}

.el-aside {
  background: #f5f5f5;
}

.el-main {
  padding: 20px;
  background: #fff;
}
</style>

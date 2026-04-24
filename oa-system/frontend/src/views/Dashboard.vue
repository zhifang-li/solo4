<template>
  <MainLayout>
    <el-card>
      <template #header>
        <div class="card-header">
          <h3>仪表盘</h3>
        </div>
      </template>
      
      <!-- 统计卡片 -->
      <el-row :gutter="20">
        <!-- 员工统计 -->
        <el-col :span="8" v-if="userRole === 'employee'">
          <el-card class="stat-card">
            <div class="stat-header">
              <el-icon class="stat-icon"><Timer /></el-icon>
              <h4>今年已请假天数</h4>
            </div>
            <div class="stat-value">{{ dashboardData.leave_days || 0 }} 天</div>
          </el-card>
        </el-col>
        
        <!-- 待审批数量 -->
        <el-col :span="8">
          <el-card class="stat-card">
            <div class="stat-header">
              <el-icon class="stat-icon"><Ticket /></el-icon>
              <h4>{{ userRole === 'hr' ? '待 HR 备案' : '待审批' }}</h4>
            </div>
            <div class="stat-value">{{ dashboardData.pending_count || 0 }} 个</div>
          </el-card>
        </el-col>
        
        <!-- 未读通知 -->
        <el-col :span="8">
          <el-card class="stat-card">
            <div class="stat-header">
              <el-icon class="stat-icon"><Bell /></el-icon>
              <h4>未读通知</h4>
            </div>
            <div class="stat-value">{{ dashboardData.unread_notifications || 0 }} 条</div>
          </el-card>
        </el-col>
      </el-row>
      
      <!-- HR 月度请假趋势图 -->
      <el-card v-if="userRole === 'hr'" class="chart-card">
        <template #header>
          <h4>月度请假趋势</h4>
        </template>
        <div ref="chartRef" class="chart-container"></div>
      </el-card>
    </el-card>
  </MainLayout>
</template>

<script setup>
import { ref, computed, onMounted, watch } from 'vue'
import MainLayout from '../components/MainLayout.vue'
import { Timer, Ticket, Bell } from '@element-plus/icons-vue'
import { dashboardApi } from '../api'
import { ElMessage } from 'element-plus'
import * as echarts from 'echarts'

const dashboardData = ref({})
const chartRef = ref(null)
let chart = null

const userRole = computed(() => localStorage.getItem('userRole') || '')

const getDashboardData = async () => {
  try {
    let response
    if (userRole.value === 'employee') {
      response = await dashboardApi.getEmployeeDashboard()
    } else if (userRole.value === 'manager') {
      response = await dashboardApi.getManagerDashboard()
    } else if (userRole.value === 'hr') {
      response = await dashboardApi.getHRDashboard()
    }
    dashboardData.value = response
  } catch (error) {
    ElMessage.error('获取仪表盘数据失败')
    console.error('获取仪表盘数据失败', error)
  }
}

const initChart = () => {
  if (chartRef.value && userRole.value === 'hr') {
    chart = echarts.init(chartRef.value)
    updateChart()
  }
}

const updateChart = () => {
  if (chart && dashboardData.value.trends) {
    const option = {
      tooltip: {
        trigger: 'axis'
      },
      xAxis: {
        type: 'category',
        data: dashboardData.value.trends.map(item => item.month)
      },
      yAxis: {
        type: 'value'
      },
      series: [
        {
          data: dashboardData.value.trends.map(item => item.count),
          type: 'line',
          smooth: true,
          lineStyle: {
            color: '#409eff'
          },
          areaStyle: {
            color: new echarts.graphic.LinearGradient(0, 0, 0, 1, [
              {
                offset: 0,
                color: 'rgba(64, 158, 255, 0.5)'
              },
              {
                offset: 1,
                color: 'rgba(64, 158, 255, 0.1)'
              }
            ])
          }
        }
      ]
    }
    chart.setOption(option)
  }
}

const handleResize = () => {
  if (chart) {
    chart.resize()
  }
}

onMounted(() => {
  getDashboardData()
  initChart()
  window.addEventListener('resize', handleResize)
})

watch(() => dashboardData.value, () => {
  updateChart()
}, { deep: true })
</script>

<style scoped>
.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.card-header h3 {
  margin: 0;
  color: #303133;
}

.stat-card {
  margin-bottom: 20px;
  transition: all 0.3s;
}

.stat-card:hover {
  transform: translateY(-5px);
  box-shadow: 0 10px 20px rgba(0, 0, 0, 0.1);
}

.stat-header {
  display: flex;
  align-items: center;
  margin-bottom: 15px;
}

.stat-icon {
  font-size: 24px;
  color: #409eff;
  margin-right: 10px;
}

.stat-header h4 {
  margin: 0;
  color: #606266;
  font-size: 14px;
  font-weight: normal;
}

.stat-value {
  font-size: 28px;
  font-weight: bold;
  color: #303133;
}

.chart-card {
  margin-top: 20px;
}

.chart-card h4 {
  margin: 0;
  color: #303133;
}

.chart-container {
  width: 100%;
  height: 400px;
}
</style>

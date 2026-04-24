<template>
  <div class="main-layout">
    <!-- 侧边栏 -->
    <el-aside width="200px" class="sidebar">
      <div class="logo">
        <h2>OA 系统</h2>
      </div>
      <el-menu
        :default-active="activeMenu"
        class="sidebar-menu"
        router
        :unique-opened="true"
      >
        <el-menu-item index="/">
          <el-icon><HomeFilled /></el-icon>
          <span>仪表盘</span>
        </el-menu-item>
        <el-menu-item index="/files">
          <el-icon><Document /></el-icon>
          <span>文件管理</span>
        </el-menu-item>
        <el-sub-menu index="leave">
          <template #title>
            <el-icon><Timer /></el-icon>
            <span>请假管理</span>
          </template>
          <el-menu-item index="/leave/apply">
            <span>提交请假</span>
          </el-menu-item>
          <el-menu-item index="/leave/history">
            <span>请假历史</span>
          </el-menu-item>
          <el-menu-item index="/leave/approval" v-if="userRole === 'manager' || userRole === 'hr'">
            <span>审批请假</span>
          </el-menu-item>
        </el-sub-menu>
        <el-menu-item index="/notifications">
          <el-icon><Bell /></el-icon>
          <span>通知中心</span>
          <el-badge v-if="unreadCount > 0" :value="unreadCount" class="notification-badge" />
        </el-menu-item>
      </el-menu>
    </el-aside>
    
    <!-- 主内容区 -->
    <el-container class="main-content">
      <!-- 顶部导航 -->
      <el-header class="top-nav">
        <div class="nav-left">
          <el-icon class="toggle-sidebar" @click="toggleSidebar">
            <Menu />
          </el-icon>
        </div>
        <div class="nav-right">
          <el-dropdown>
            <span class="user-info">
              <el-avatar>{{ userName }}</el-avatar>
              <span class="user-name">{{ userName }}</span>
              <el-icon><ArrowDown /></el-icon>
            </span>
            <template #dropdown>
              <el-dropdown-menu>
                <el-dropdown-item @click="handleLogout">退出登录</el-dropdown-item>
              </el-dropdown-menu>
            </template>
          </el-dropdown>
        </div>
      </el-header>
      
      <!-- 内容区 -->
      <el-main>
        <slot></slot>
      </el-main>
    </el-container>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import { HomeFilled, Document, Timer, Bell, Menu, ArrowDown } from '@element-plus/icons-vue'
import { notificationApi } from '../api'
import { ElMessage } from 'element-plus'

const router = useRouter()
const route = useRoute()
const sidebarCollapsed = ref(false)
const unreadCount = ref(0)

const userInfo = computed(() => {
  const userStr = localStorage.getItem('user')
  return userStr ? JSON.parse(userStr) : {}
})

const userName = computed(() => userInfo.value.name || '用户')
const userRole = computed(() => localStorage.getItem('userRole') || '')

const activeMenu = computed(() => {
  return route.path
})

const toggleSidebar = () => {
  sidebarCollapsed.value = !sidebarCollapsed.value
}

const handleLogout = () => {
  localStorage.removeItem('token')
  localStorage.removeItem('user')
  localStorage.removeItem('userRole')
  ElMessage.success('退出登录成功')
  router.push('/login')
}

const getUnreadCount = async () => {
  try {
    const response = await notificationApi.getUnreadCount()
    unreadCount.value = response.count
  } catch (error) {
    console.error('获取未读通知数失败', error)
  }
}

onMounted(() => {
  getUnreadCount()
})
</script>

<style scoped>
.main-layout {
  display: flex;
  min-height: 100vh;
  background-color: #f5f7fa;
}

.sidebar {
  background-color: #304156;
  color: #fff;
  transition: all 0.3s;
}

.sidebar.collapsed {
  width: 64px;
}

.logo {
  padding: 20px;
  text-align: center;
  border-bottom: 1px solid #409eff;
}

.logo h2 {
  margin: 0;
  font-size: 18px;
  color: #fff;
}

.sidebar-menu {
  border-right: none;
  background-color: transparent;
}

.sidebar-menu .el-menu-item {
  color: #fff;
  height: 60px;
  line-height: 60px;
  margin: 0 10px;
  border-radius: 8px;
}

.sidebar-menu .el-menu-item:hover,
.sidebar-menu .el-menu-item.is-active {
  background-color: rgba(255, 255, 255, 0.1);
  color: #409eff;
}

.sidebar-menu .el-sub-menu__title {
  color: #fff;
  height: 60px;
  line-height: 60px;
  margin: 0 10px;
  border-radius: 8px;
}

.sidebar-menu .el-sub-menu__title:hover {
  background-color: rgba(255, 255, 255, 0.1);
  color: #409eff;
}

.sidebar-menu .el-sub-menu .el-menu-item {
  margin: 0 20px;
  height: 50px;
  line-height: 50px;
}

.main-content {
  flex: 1;
  display: flex;
  flex-direction: column;
}

.top-nav {
  display: flex;
  justify-content: space-between;
  align-items: center;
  height: 60px;
  background-color: #fff;
  box-shadow: 0 2px 4px rgba(0, 0, 0, 0.1);
  padding: 0 20px;
}

.toggle-sidebar {
  font-size: 20px;
  cursor: pointer;
  color: #606266;
}

.user-info {
  display: flex;
  align-items: center;
  cursor: pointer;
}

.user-avatar {
  margin-right: 10px;
}

.user-name {
  margin-right: 5px;
  font-size: 14px;
  color: #606266;
}

.notification-badge {
  position: absolute;
  top: 0;
  right: 0;
}

.el-main {
  padding: 20px;
  background-color: #f5f7fa;
}
</style>

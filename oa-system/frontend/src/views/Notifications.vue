<template>
  <MainLayout>
    <el-card>
      <template #header>
        <div class="card-header">
          <h3>通知中心</h3>
          <el-button type="primary" @click="markAllAsRead">
            <el-icon><Check /></el-icon>
            全部标记为已读
          </el-button>
        </div>
      </template>
      
      <!-- 通知列表 -->
      <el-empty v-if="notifications.length === 0" description="暂无通知" />
      <el-timeline v-else>
        <el-timeline-item 
          v-for="notification in notifications" 
          :key="notification.id"
          :timestamp="notification.created_at"
          :type="notification.is_read ? 'info' : 'primary'"
          :icon="notification.is_read ? 'Check' : 'Bell'"
        >
          <el-card :class="{ 'unread': !notification.is_read }" @click="handleNotificationClick(notification.id)">
            <div class="notification-header">
              <h4>{{ notification.title }}</h4>
              <el-tag v-if="!notification.is_read" type="primary" size="small">未读</el-tag>
            </div>
            <p class="notification-content">{{ notification.content }}</p>
          </el-card>
        </el-timeline-item>
      </el-timeline>
    </el-card>
  </MainLayout>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import MainLayout from '../components/MainLayout.vue'
import { Check, Bell } from '@element-plus/icons-vue'
import { notificationApi } from '../api'
import { ElMessage } from 'element-plus'

const notifications = ref([])

const getNotifications = async () => {
  try {
    const response = await notificationApi.list()
    notifications.value = response
  } catch (error) {
    ElMessage.error('获取通知列表失败')
    console.error('获取通知列表失败', error)
  }
}

const handleNotificationClick = async (notificationId) => {
  try {
    await notificationApi.markAsRead(notificationId)
    const notification = notifications.value.find(n => n.id === notificationId)
    if (notification) {
      notification.is_read = true
    }
  } catch (error) {
    ElMessage.error('标记已读失败')
    console.error('标记已读失败', error)
  }
}

const markAllAsRead = async () => {
  try {
    await notificationApi.markAllAsRead()
    notifications.value.forEach(notification => {
      notification.is_read = true
    })
    ElMessage.success('全部标记为已读')
  } catch (error) {
    ElMessage.error('标记全部已读失败')
    console.error('标记全部已读失败', error)
  }
}

onMounted(() => {
  getNotifications()
})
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

.notification-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 10px;
}

.notification-header h4 {
  margin: 0;
  color: #303133;
  font-size: 16px;
}

.notification-content {
  margin: 0;
  color: #606266;
  line-height: 1.5;
}

.unread {
  border-left: 4px solid #409eff;
  box-shadow: 0 2px 12px 0 rgba(0, 0, 0, 0.1);
  cursor: pointer;
}

.unread:hover {
  box-shadow: 0 4px 16px 0 rgba(0, 0, 0, 0.15);
}

.el-card {
  margin-bottom: 15px;
}
</style>

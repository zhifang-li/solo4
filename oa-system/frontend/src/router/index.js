import { createRouter, createWebHistory } from 'vue-router'
import Login from '../views/Login.vue'
import Dashboard from '../views/Dashboard.vue'
import FileManagement from '../views/FileManagement.vue'
import LeaveApplication from '../views/LeaveApplication.vue'
import LeaveApproval from '../views/LeaveApproval.vue'
import LeaveHistory from '../views/LeaveHistory.vue'
import Notifications from '../views/Notifications.vue'

const routes = [
  {
    path: '/login',
    name: 'Login',
    component: Login,
    meta: { requiresAuth: false }
  },
  {
    path: '/',
    name: 'Dashboard',
    component: Dashboard,
    meta: { requiresAuth: true }
  },
  {
    path: '/files',
    name: 'FileManagement',
    component: FileManagement,
    meta: { requiresAuth: true }
  },
  {
    path: '/leave/apply',
    name: 'LeaveApplication',
    component: LeaveApplication,
    meta: { requiresAuth: true }
  },
  {
    path: '/leave/approval',
    name: 'LeaveApproval',
    component: LeaveApproval,
    meta: { requiresAuth: true, roles: ['manager', 'hr'] }
  },
  {
    path: '/leave/history',
    name: 'LeaveHistory',
    component: LeaveHistory,
    meta: { requiresAuth: true }
  },
  {
    path: '/notifications',
    name: 'Notifications',
    component: Notifications,
    meta: { requiresAuth: true }
  }
]

const router = createRouter({
  history: createWebHistory(),
  routes
})

// 路由守卫
router.beforeEach((to, from, next) => {
  const requiresAuth = to.meta.requiresAuth
  const token = localStorage.getItem('token')
  
  if (requiresAuth && !token) {
    next('/login')
  } else if (requiresAuth) {
    // 检查角色权限
    const roles = to.meta.roles
    if (roles) {
      const userRole = localStorage.getItem('userRole')
      if (!roles.includes(userRole)) {
        next('/')
      } else {
        next()
      }
    } else {
      next()
    }
  } else {
    next()
  }
})

export default router

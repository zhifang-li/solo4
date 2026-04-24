import axios from 'axios'

// 创建 axios 实例
const api = axios.create({
  baseURL: '/api',
  timeout: 10000
})

// 请求拦截器
api.interceptors.request.use(
  config => {
    const token = localStorage.getItem('token')
    if (token) {
      config.headers.Authorization = `Bearer ${token}`
    }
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
    if (error.response && error.response.status === 401) {
      localStorage.removeItem('token')
      localStorage.removeItem('user')
      localStorage.removeItem('userRole')
      window.location.href = '/login'
    }
    return Promise.reject(error)
  }
)

// 认证相关 API
export const authApi = {
  login: (data) => api.post('/auth/login', data),
  getMe: () => api.get('/auth/me')
}

// 文件相关 API
export const fileApi = {
  upload: (formData) => api.post('/files/upload', formData),
  list: (params) => api.get('/files/list', { params }),
  download: (fileId) => api.get(`/files/download/${fileId}`),
  delete: (fileId) => api.delete(`/files/delete/${fileId}`)
}

// 请假相关 API
export const leaveApi = {
  apply: (data) => api.post('/leave/apply', data),
  list: (params) => api.get('/leave/list', { params }),
  detail: (applicationId) => api.get(`/leave/detail/${applicationId}`),
  approve: (applicationId, data) => api.post(`/leave/approve/${applicationId}`, data),
  reject: (applicationId, data) => api.post(`/leave/reject/${applicationId}`, data)
}

// 通知相关 API
export const notificationApi = {
  list: (params) => api.get('/notifications/list', { params }),
  getUnreadCount: () => api.get('/notifications/unread/count'),
  markAsRead: (notificationId) => api.put(`/notifications/read/${notificationId}`),
  markAllAsRead: () => api.put('/notifications/read/all')
}

// 仪表盘相关 API
export const dashboardApi = {
  getEmployeeDashboard: () => api.get('/dashboard/employee'),
  getManagerDashboard: () => api.get('/dashboard/manager'),
  getHRDashboard: () => api.get('/dashboard/hr')
}

export default api

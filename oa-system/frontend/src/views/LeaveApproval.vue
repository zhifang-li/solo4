<template>
  <MainLayout>
    <el-card>
      <template #header>
        <div class="card-header">
          <h3>请假审批</h3>
        </div>
      </template>
      
      <!-- 请假申请列表 -->
      <el-table :data="leaveApplications" style="width: 100%">
        <el-table-column prop="id" label="申请编号" width="100" />
        <el-table-column prop="applicant.name" label="申请人" width="120" />
        <el-table-column prop="leave_type" label="请假类型" width="100">
          <template #default="scope">
            <el-tag :type="getLeaveTypeTagType(scope.row.leave_type)">
              {{ getLeaveTypeText(scope.row.leave_type) }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="start_date" label="开始时间" width="180" />
        <el-table-column prop="end_date" label="结束时间" width="180" />
        <el-table-column prop="status" label="状态" width="120">
          <template #default="scope">
            <el-tag :type="getStatusTagType(scope.row.status)">
              {{ getStatusText(scope.row.status) }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="created_at" label="提交时间" width="180" />
        <el-table-column label="操作" width="150" fixed="right">
          <template #default="scope">
            <el-button type="primary" size="small" @click="handleDetail(scope.row.id)">
              <el-icon><View /></el-icon>
              查看
            </el-button>
          </template>
        </el-table-column>
      </el-table>
    </el-card>
    
    <!-- 请假详情对话框 -->
    <el-dialog v-model="detailDialogVisible" title="请假详情">
      <div v-if="currentApplication">
        <el-descriptions :column="2" border>
          <el-descriptions-item label="申请编号">{{ currentApplication.id }}</el-descriptions-item>
          <el-descriptions-item label="申请人">{{ currentApplication.applicant?.name }}</el-descriptions-item>
          <el-descriptions-item label="请假类型">{{ getLeaveTypeText(currentApplication.leave_type) }}</el-descriptions-item>
          <el-descriptions-item label="状态">{{ getStatusText(currentApplication.status) }}</el-descriptions-item>
          <el-descriptions-item label="开始时间" :span="2">{{ currentApplication.start_date }}</el-descriptions-item>
          <el-descriptions-item label="结束时间" :span="2">{{ currentApplication.end_date }}</el-descriptions-item>
          <el-descriptions-item label="请假事由" :span="2">{{ currentApplication.reason }}</el-descriptions-item>
          <el-descriptions-item label="附件" :span="2">
            <el-button 
              v-if="currentApplication.attachment" 
              type="primary" 
              size="small" 
              @click="handleDownloadAttachment(currentApplication.attachment.id)"
            >
              <el-icon><Download /></el-icon>
              下载附件
            </el-button>
            <span v-else>无附件</span>
          </el-descriptions-item>
        </el-descriptions>
        
        <!-- 审批记录 -->
        <div class="approval-records">
          <h4>审批记录</h4>
          <el-timeline>
            <el-timeline-item 
              v-for="record in approvalRecords" 
              :key="record.id"
              :timestamp="record.created_at"
              :type="record.status === 'rejected' ? 'danger' : 'success'"
            >
              <div>
                <p><strong>{{ record.approver?.name }}</strong></p>
                <p>{{ getStatusText(record.status) }}</p>
                <p v-if="record.comment">{{ record.comment }}</p>
              </div>
            </el-timeline-item>
          </el-timeline>
        </div>
        
        <!-- 审批操作 -->
        <div class="approval-actions" v-if="canApprove">
          <el-form :model="approvalForm" :rules="approvalRules" ref="approvalFormRef">
            <el-form-item label="审批意见" prop="comment">
              <el-input
                v-model="approvalForm.comment"
                type="textarea"
                rows="3"
                placeholder="请输入审批意见"
              />
            </el-form-item>
            <div class="action-buttons">
              <el-button type="primary" @click="handleApprove">批准</el-button>
              <el-button type="danger" @click="handleReject">驳回</el-button>
            </div>
          </el-form>
        </div>
      </div>
    </el-dialog>
  </MainLayout>
</template>

<script setup>
import { ref, onMounted, computed } from 'vue'
import MainLayout from '../components/MainLayout.vue'
import { View, Download } from '@element-plus/icons-vue'
import { leaveApi, fileApi } from '../api'
import { ElMessage, ElMessageBox } from 'element-plus'

const leaveApplications = ref([])
const detailDialogVisible = ref(false)
const currentApplication = ref(null)
const approvalRecords = ref([])
const approvalFormRef = ref(null)

const approvalForm = ref({
  comment: ''
})

const approvalRules = {
  comment: [
    { required: true, message: '请输入审批意见', trigger: 'blur' }
  ]
}

const userRole = computed(() => localStorage.getItem('userRole') || '')

const canApprove = computed(() => {
  if (!currentApplication.value) return false
  
  const status = currentApplication.value.status
  if (userRole.value === 'manager') {
    return status === 'pending_manager'
  } else if (userRole.value === 'hr') {
    return status === 'pending_hr'
  }
  return false
})

const getLeaveApplications = async () => {
  try {
    const response = await leaveApi.list({ status: userRole.value === 'manager' ? 'pending_manager' : 'pending_hr' })
    leaveApplications.value = response
  } catch (error) {
    ElMessage.error('获取请假申请列表失败')
    console.error('获取请假申请列表失败', error)
  }
}

const handleDetail = async (applicationId) => {
  try {
    const response = await leaveApi.detail(applicationId)
    currentApplication.value = response.application
    approvalRecords.value = response.approval_records
    detailDialogVisible.value = true
  } catch (error) {
    ElMessage.error('获取请假详情失败')
    console.error('获取请假详情失败', error)
  }
}

const handleApprove = async () => {
  if (!approvalFormRef.value) return
  
  await approvalFormRef.value.validate(async (valid) => {
    if (valid) {
      try {
        await leaveApi.approve(currentApplication.value.id, {
          comment: approvalForm.value.comment
        })
        ElMessage.success('审批成功')
        detailDialogVisible.value = false
        getLeaveApplications()
      } catch (error) {
        ElMessage.error('审批失败')
        console.error('审批失败', error)
      }
    }
  })
}

const handleReject = async () => {
  if (!approvalFormRef.value) return
  
  await approvalFormRef.value.validate(async (valid) => {
    if (valid) {
      try {
        await leaveApi.reject(currentApplication.value.id, {
          comment: approvalForm.value.comment
        })
        ElMessage.success('驳回成功')
        detailDialogVisible.value = false
        getLeaveApplications()
      } catch (error) {
        ElMessage.error('驳回失败')
        console.error('驳回失败', error)
      }
    }
  })
}

const handleDownloadAttachment = async (fileId) => {
  try {
    const response = await fileApi.download(fileId)
    const link = document.createElement('a')
    link.href = `http://localhost:8000/${response.filepath}`
    link.download = response.filename
    link.click()
    ElMessage.success('文件下载成功')
  } catch (error) {
    ElMessage.error('文件下载失败')
    console.error('文件下载失败', error)
  }
}

const getLeaveTypeText = (leaveType) => {
  const typeMap = {
    annual: '年假',
    sick: '病假',
    personal: '事假'
  }
  return typeMap[leaveType] || leaveType
}

const getLeaveTypeTagType = (leaveType) => {
  const typeMap = {
    annual: 'primary',
    sick: 'warning',
    personal: 'info'
  }
  return typeMap[leaveType] || 'info'
}

const getStatusText = (status) => {
  const statusMap = {
    pending_manager: '待主管审批',
    pending_hr: '待 HR 备案',
    approved: '已通过',
    rejected: '已驳回'
  }
  return statusMap[status] || status
}

const getStatusTagType = (status) => {
  const statusMap = {
    pending_manager: 'warning',
    pending_hr: 'info',
    approved: 'success',
    rejected: 'danger'
  }
  return statusMap[status] || 'info'
}

onMounted(() => {
  getLeaveApplications()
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

.approval-records {
  margin-top: 20px;
  padding-top: 20px;
  border-top: 1px solid #e4e7ed;
}

.approval-records h4 {
  margin-bottom: 15px;
  color: #303133;
}

.approval-actions {
  margin-top: 20px;
  padding-top: 20px;
  border-top: 1px solid #e4e7ed;
}

.action-buttons {
  margin-top: 15px;
  text-align: right;
}

.action-buttons .el-button {
  margin-left: 10px;
}
</style>

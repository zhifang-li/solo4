<template>
  <MainLayout>
    <el-card>
      <template #header>
        <div class="card-header">
          <h3>请假历史</h3>
        </div>
      </template>
      
      <!-- 搜索表单 -->
      <el-form :model="searchForm" class="search-form" label-width="80px">
        <el-row :gutter="20">
          <el-col :span="6">
            <el-form-item label="状态">
              <el-select v-model="searchForm.status" placeholder="请选择状态">
                <el-option label="待主管审批" value="pending_manager" />
                <el-option label="待 HR 备案" value="pending_hr" />
                <el-option label="已通过" value="approved" />
                <el-option label="已驳回" value="rejected" />
              </el-select>
            </el-form-item>
          </el-col>
          <el-col :span="6">
            <el-form-item label="请假类型">
              <el-select v-model="searchForm.leaveType" placeholder="请选择请假类型">
                <el-option label="年假" value="annual" />
                <el-option label="病假" value="sick" />
                <el-option label="事假" value="personal" />
              </el-select>
            </el-form-item>
          </el-col>
          <el-col :span="6">
            <el-form-item label="开始日期">
              <el-date-picker v-model="searchForm.startDate" type="date" placeholder="选择开始日期" />
            </el-form-item>
          </el-col>
          <el-col :span="6">
            <el-form-item label="结束日期">
              <el-date-picker v-model="searchForm.endDate" type="date" placeholder="选择结束日期" />
            </el-form-item>
          </el-col>
        </el-row>
        <el-row>
          <el-col :span="24" class="search-buttons">
            <el-button type="primary" @click="handleSearch">搜索</el-button>
            <el-button @click="resetForm">重置</el-button>
          </el-col>
        </el-row>
      </el-form>
      
      <!-- 请假记录列表 -->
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
        <el-table-column label="操作" width="120" fixed="right">
          <template #default="scope">
            <el-button type="primary" size="small" @click="handleDetail(scope.row.id)">
              <el-icon><View /></el-icon>
              查看
            </el-button>
          </template>
        </el-table-column>
      </el-table>
      
      <!-- 分页 -->
      <div class="pagination">
        <el-pagination
          v-model:current-page="currentPage"
          v-model:page-size="pageSize"
          :page-sizes="[10, 20, 50, 100]"
          layout="total, sizes, prev, pager, next, jumper"
          :total="total"
          @size-change="handleSizeChange"
          @current-change="handleCurrentChange"
        />
      </div>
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
      </div>
    </el-dialog>
  </MainLayout>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import MainLayout from '../components/MainLayout.vue'
import { View, Download } from '@element-plus/icons-vue'
import { leaveApi, fileApi } from '../api'
import { ElMessage } from 'element-plus'

const leaveApplications = ref([])
const total = ref(0)
const currentPage = ref(1)
const pageSize = ref(10)
const detailDialogVisible = ref(false)
const currentApplication = ref(null)
const approvalRecords = ref([])

const searchForm = reactive({
  status: '',
  leaveType: '',
  startDate: '',
  endDate: ''
})

const getLeaveApplications = async () => {
  try {
    const params = {
      skip: (currentPage.value - 1) * pageSize.value,
      limit: pageSize.value,
      status: searchForm.status
    }
    const response = await leaveApi.list(params)
    leaveApplications.value = response
    // 这里简化处理，实际应该从后端获取总记录数
    total.value = response.length
  } catch (error) {
    ElMessage.error('获取请假记录失败')
    console.error('获取请假记录失败', error)
  }
}

const handleSearch = () => {
  currentPage.value = 1
  getLeaveApplications()
}

const resetForm = () => {
  searchForm.status = ''
  searchForm.leaveType = ''
  searchForm.startDate = ''
  searchForm.endDate = ''
  handleSearch()
}

const handleSizeChange = (size) => {
  pageSize.value = size
  getLeaveApplications()
}

const handleCurrentChange = (current) => {
  currentPage.value = current
  getLeaveApplications()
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

.search-form {
  margin-bottom: 20px;
  padding: 20px;
  background-color: #f9f9f9;
  border-radius: 8px;
}

.search-buttons {
  text-align: right;
}

.pagination {
  margin-top: 20px;
  text-align: right;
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
</style>

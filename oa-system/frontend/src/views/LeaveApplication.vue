<template>
  <MainLayout>
    <el-card>
      <template #header>
        <div class="card-header">
          <h3>提交请假申请</h3>
        </div>
      </template>
      
      <el-form :model="leaveForm" :rules="leaveRules" ref="leaveFormRef" label-width="100px">
        <el-form-item label="请假类型" prop="leaveType">
          <el-select v-model="leaveForm.leaveType" placeholder="请选择请假类型">
            <el-option label="年假" value="annual" />
            <el-option label="病假" value="sick" />
            <el-option label="事假" value="personal" />
          </el-select>
        </el-form-item>
        <el-form-item label="开始时间" prop="startDate">
          <el-date-picker
            v-model="leaveForm.startDate"
            type="datetime"
            placeholder="选择开始时间"
            style="width: 100%"
          />
        </el-form-item>
        <el-form-item label="结束时间" prop="endDate">
          <el-date-picker
            v-model="leaveForm.endDate"
            type="datetime"
            placeholder="选择结束时间"
            style="width: 100%"
          />
        </el-form-item>
        <el-form-item label="请假事由" prop="reason">
          <el-input
            v-model="leaveForm.reason"
            type="textarea"
            rows="4"
            placeholder="请输入请假事由"
          />
        </el-form-item>
        <el-form-item label="附件">
          <el-upload
            class="upload-demo"
            ref="uploadRef"
            :auto-upload="false"
            :on-change="handleFileChange"
            :file-list="fileList"
            :limit="1"
            accept=".doc,.docx,.pdf,.jpg,.jpeg,.png"
          >
            <el-button type="primary">
              <el-icon><Upload /></el-icon>
              选择文件
            </el-button>
            <template #tip>
              <div class="el-upload__tip">
                支持上传请假条扫描件等附件
              </div>
            </template>
          </el-upload>
        </el-form-item>
        <el-form-item>
          <el-button type="primary" @click="submitForm">提交申请</el-button>
          <el-button @click="resetForm">重置</el-button>
        </el-form-item>
      </el-form>
    </el-card>
  </MainLayout>
</template>

<script setup>
import { ref, reactive } from 'vue'
import MainLayout from '../components/MainLayout.vue'
import { Upload } from '@element-plus/icons-vue'
import { leaveApi, fileApi } from '../api'
import { ElMessage } from 'element-plus'

const leaveFormRef = ref(null)
const uploadRef = ref(null)
const fileList = ref([])
const selectedFile = ref(null)

const leaveForm = reactive({
  leaveType: '',
  startDate: '',
  endDate: '',
  reason: '',
  attachmentId: null
})

const leaveRules = {
  leaveType: [
    { required: true, message: '请选择请假类型', trigger: 'change' }
  ],
  startDate: [
    { required: true, message: '请选择开始时间', trigger: 'change' }
  ],
  endDate: [
    { required: true, message: '请选择结束时间', trigger: 'change' }
  ],
  reason: [
    { required: true, message: '请输入请假事由', trigger: 'blur' }
  ]
}

const handleFileChange = (file) => {
  fileList.value = [file]
  selectedFile.value = file
}

const submitForm = async () => {
  if (!leaveFormRef.value) return
  
  await leaveFormRef.value.validate(async (valid) => {
    if (valid) {
      try {
        // 先上传附件（如果有）
        if (selectedFile.value) {
          const formData = new FormData()
          formData.append('file', selectedFile.value.raw)
          formData.append('file_type', 'leave_attachment')
          const fileResponse = await fileApi.upload(formData)
          leaveForm.attachmentId = fileResponse.id
        }
        
        // 提交请假申请
        const response = await leaveApi.apply({
          leave_type: leaveForm.leaveType,
          start_date: leaveForm.startDate.toISOString(),
          end_date: leaveForm.endDate.toISOString(),
          reason: leaveForm.reason,
          attachment_id: leaveForm.attachmentId
        })
        
        ElMessage.success('请假申请提交成功')
        resetForm()
      } catch (error) {
        ElMessage.error('请假申请提交失败')
        console.error('请假申请提交失败', error)
      }
    }
  })
}

const resetForm = () => {
  leaveForm.leaveType = ''
  leaveForm.startDate = ''
  leaveForm.endDate = ''
  leaveForm.reason = ''
  leaveForm.attachmentId = null
  fileList.value = []
  selectedFile.value = null
  if (leaveFormRef.value) {
    leaveFormRef.value.resetFields()
  }
}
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
</style>

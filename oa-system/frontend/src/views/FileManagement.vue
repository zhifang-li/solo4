<template>
  <MainLayout>
    <el-card>
      <template #header>
        <div class="card-header">
          <h3>文件管理</h3>
          <el-button type="primary" @click="handleUpload">
            <el-icon><Upload /></el-icon>
            上传文件
          </el-button>
        </div>
      </template>
      
      <!-- 搜索表单 -->
      <el-form :model="searchForm" class="search-form" label-width="80px">
        <el-row :gutter="20">
          <el-col :span="6">
            <el-form-item label="文件名">
              <el-input v-model="searchForm.filename" placeholder="请输入文件名" />
            </el-form-item>
          </el-col>
          <el-col :span="6">
            <el-form-item label="上传人">
              <el-input v-model="searchForm.uploader" placeholder="请输入上传人" />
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
      
      <!-- 文件列表 -->
      <el-table :data="files" style="width: 100%">
        <el-table-column prop="id" label="ID" width="80" />
        <el-table-column prop="filename" label="文件名" />
        <el-table-column prop="file_type" label="文件类型" width="120">
          <template #default="scope">
            <el-tag :type="getFileTypeTagType(scope.row.file_type)">
              {{ getFileTypeText(scope.row.file_type) }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="uploader.name" label="上传人" width="120" />
        <el-table-column prop="created_at" label="上传时间" width="180" />
        <el-table-column prop="download_count" label="下载次数" width="100" />
        <el-table-column label="操作" width="150" fixed="right">
          <template #default="scope">
            <el-button type="primary" size="small" @click="handleDownload(scope.row.id)">
              <el-icon><Download /></el-icon>
              下载
            </el-button>
            <el-button type="danger" size="small" @click="handleDelete(scope.row.id)">
              <el-icon><Delete /></el-icon>
              删除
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
    
    <!-- 上传文件对话框 -->
    <el-dialog v-model="uploadDialogVisible" title="上传文件">
      <el-form :model="uploadForm" :rules="uploadRules" ref="uploadFormRef" label-width="100px">
        <el-form-item label="文件">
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
                支持上传 Word、PDF、图片等格式文件
              </div>
            </template>
          </el-upload>
        </el-form-item>
        <el-form-item label="文件类型" prop="fileType">
          <el-select v-model="uploadForm.fileType" placeholder="请选择文件类型">
            <el-option label="请假附件" value="leave_attachment" />
            <el-option label="公司制度" value="company_policy" />
            <el-option label="公告文件" value="announcement" />
          </el-select>
        </el-form-item>
      </el-form>
      <template #footer>
        <span class="dialog-footer">
          <el-button @click="uploadDialogVisible = false">取消</el-button>
          <el-button type="primary" @click="submitUpload">确定上传</el-button>
        </span>
      </template>
    </el-dialog>
  </MainLayout>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import MainLayout from '../components/MainLayout.vue'
import { Upload, Download, Delete } from '@element-plus/icons-vue'
import { fileApi } from '../api'
import { ElMessage, ElMessageBox } from 'element-plus'

const files = ref([])
const total = ref(0)
const currentPage = ref(1)
const pageSize = ref(10)
const uploadDialogVisible = ref(false)
const uploadFormRef = ref(null)
const uploadRef = ref(null)
const fileList = ref([])
const selectedFile = ref(null)

const searchForm = reactive({
  filename: '',
  uploader: '',
  startDate: '',
  endDate: ''
})

const uploadForm = reactive({
  fileType: 'leave_attachment'
})

const uploadRules = {
  fileType: [
    { required: true, message: '请选择文件类型', trigger: 'change' }
  ]
}

const getFiles = async () => {
  try {
    const params = {
      skip: (currentPage.value - 1) * pageSize.value,
      limit: pageSize.value,
      filename: searchForm.filename,
      uploader: searchForm.uploader,
      start_date: searchForm.startDate ? searchForm.startDate.toISOString() : undefined,
      end_date: searchForm.endDate ? searchForm.endDate.toISOString() : undefined
    }
    const response = await fileApi.list(params)
    files.value = response
    // 这里简化处理，实际应该从后端获取总记录数
    total.value = response.length
  } catch (error) {
    ElMessage.error('获取文件列表失败')
    console.error('获取文件列表失败', error)
  }
}

const handleSearch = () => {
  currentPage.value = 1
  getFiles()
}

const resetForm = () => {
  searchForm.filename = ''
  searchForm.uploader = ''
  searchForm.startDate = ''
  searchForm.endDate = ''
  handleSearch()
}

const handleSizeChange = (size) => {
  pageSize.value = size
  getFiles()
}

const handleCurrentChange = (current) => {
  currentPage.value = current
  getFiles()
}

const handleUpload = () => {
  uploadDialogVisible.value = true
  fileList.value = []
  selectedFile.value = null
}

const handleFileChange = (file) => {
  fileList.value = [file]
  selectedFile.value = file
}

const submitUpload = async () => {
  if (!selectedFile.value) {
    ElMessage.error('请选择文件')
    return
  }
  
  const formData = new FormData()
  formData.append('file', selectedFile.value.raw)
  formData.append('file_type', uploadForm.fileType)
  
  try {
    await fileApi.upload(formData)
    ElMessage.success('文件上传成功')
    uploadDialogVisible.value = false
    getFiles()
  } catch (error) {
    ElMessage.error('文件上传失败')
    console.error('文件上传失败', error)
  }
}

const handleDownload = async (fileId) => {
  try {
    const response = await fileApi.download(fileId)
    // 创建下载链接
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

const handleDelete = (fileId) => {
  ElMessageBox.confirm('确定要删除这个文件吗？', '删除确认', {
    confirmButtonText: '确定',
    cancelButtonText: '取消',
    type: 'warning'
  }).then(async () => {
    try {
      await fileApi.delete(fileId)
      ElMessage.success('文件删除成功')
      getFiles()
    } catch (error) {
      ElMessage.error('文件删除失败')
      console.error('文件删除失败', error)
    }
  }).catch(() => {
    // 取消删除
  })
}

const getFileTypeText = (fileType) => {
  const typeMap = {
    leave_attachment: '请假附件',
    company_policy: '公司制度',
    announcement: '公告文件'
  }
  return typeMap[fileType] || fileType
}

const getFileTypeTagType = (fileType) => {
  const typeMap = {
    leave_attachment: 'primary',
    company_policy: 'success',
    announcement: 'warning'
  }
  return typeMap[fileType] || 'info'
}

onMounted(() => {
  getFiles()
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

.dialog-footer {
  text-align: right;
}
</style>

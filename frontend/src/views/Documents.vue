<script setup>
import { ref, computed, onMounted } from 'vue'
import { docApi } from '../api'
import { ElMessage, ElMessageBox } from 'element-plus'
import { Document, Folder, CircleCheck, Clock, Refresh } from '@element-plus/icons-vue'
import EmptyState from '../components/EmptyState.vue'
import { statusConfig } from '../constants'

const documents = ref([])
const total = ref(0)
const page = ref(1)
const pageSize = ref(20)
const loading = ref(false)
const previewDialog = ref(false)
const previewData = ref({})

const readyCount = computed(() => documents.value.filter(d => d.status === 1).length)
const processingCount = computed(() => documents.value.filter(d => d.status === 0).length)

const fetchDocuments = async () => {
  loading.value = true
  try {
    const res = await docApi.list({ page: page.value, page_size: pageSize.value })
    documents.value = res.data.items
    total.value = res.data.total
  } finally { loading.value = false }
}

const handleUpload = async (options) => {
  const formData = new FormData()
  formData.append('file', options.file)
  try {
    await docApi.upload(formData)
    ElMessage.success('上传成功')
    fetchDocuments()
  } catch { ElMessage.error('上传失败') }
}

const handlePreview = async (id) => {
  try {
    const res = await docApi.preview(id)
    previewData.value = res.data
    previewDialog.value = true
  } catch { ElMessage.error('预览失败') }
}

const handleDelete = async (id) => {
  try {
    await ElMessageBox.confirm('删除文档将同时删除关联的摘要结果，确认删除？', '确认删除', {
      type: 'warning',
      confirmButtonText: '删除',
      cancelButtonText: '取消',
    })
  } catch { return }
  try {
    await docApi.delete(id)
    ElMessage.success('已删除')
    fetchDocuments()
  } catch { ElMessage.error('删除失败') }
}

const formatSize = (bytes) => {
  if (bytes < 1024) return bytes + ' B'
  if (bytes < 1024 * 1024) return (bytes / 1024).toFixed(1) + ' KB'
  return (bytes / 1024 / 1024).toFixed(1) + ' MB'
}

onMounted(fetchDocuments)
</script>

<template>
  <div class="page-docs">
    <!-- 统计卡片 -->
    <div class="stats-row">
      <div class="stat-card">
        <div class="stat-icon" style="background: rgba(176,125,88,0.06)">
          <el-icon :size="20"><Folder /></el-icon>
        </div>
        <div class="stat-body">
          <div class="stat-value">{{ total }}</div>
          <div class="stat-label">文档总数</div>
        </div>
      </div>
      <div class="stat-card">
        <div class="stat-icon" style="background: rgba(45,164,78,0.06)">
          <el-icon :size="20" style="color:var(--color-success)"><CircleCheck /></el-icon>
        </div>
        <div class="stat-body">
          <div class="stat-value">{{ readyCount }}</div>
          <div class="stat-label">已就绪</div>
        </div>
      </div>
      <div class="stat-card">
        <div class="stat-icon" style="background: rgba(191,135,0,0.06)">
          <el-icon :size="20" style="color:var(--color-warning)"><Clock /></el-icon>
        </div>
        <div class="stat-body">
          <div class="stat-value">{{ processingCount }}</div>
          <div class="stat-label">解析中</div>
        </div>
      </div>
    </div>

    <!-- 上传区 -->
    <el-card shadow="never" class="upload-card">
      <el-upload
        drag
        :http-request="handleUpload"
        :show-file-list="false"
        accept=".pdf,.txt,.md,.docx"
        class="upload-area"
      >
        <div class="upload-inner">
          <div class="upload-icon-wrap">
            <svg width="28" height="28" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round">
              <path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4"/>
              <polyline points="17 8 12 3 7 8"/>
              <line x1="12" y1="3" x2="12" y2="15"/>
            </svg>
          </div>
          <div class="upload-text">拖拽文件到此处，或 <span class="upload-link">点击上传</span></div>
          <div class="upload-hint">支持 PDF / TXT / Markdown / DOCX · 单文件 ≤ 20MB</div>
        </div>
      </el-upload>
    </el-card>

    <!-- 文档列表 -->
    <el-card shadow="never" class="list-card">
      <template #header>
        <div class="card-header">
          <div>
            <span class="card-title">文档列表</span>
            <span v-if="total > 0" class="card-count">{{ total }} 份文档</span>
          </div>
          <el-button text @click="fetchDocuments" :loading="loading">
            <el-icon><Refresh /></el-icon>
          </el-button>
        </div>
      </template>

      <!-- 空状态 -->
      <EmptyState v-if="documents.length === 0 && !loading" title="暂无文档" description="上传您的第一份文档，开始智能摘要之旅" />

      <!-- 文档列表 -->
      <div v-else class="doc-grid">
        <div
          v-for="doc in documents"
          :key="doc.id"
          class="doc-item"
          @click="doc.status === 1 && handlePreview(doc.id)"
        >
          <el-icon class="doc-icon" :size="18"><Document /></el-icon>
          <div class="doc-body">
            <div class="doc-name">{{ doc.filename }}</div>
            <div class="doc-meta">
              <span>{{ formatSize(doc.file_size) }}</span>
              <span class="meta-dot">·</span>
              <span>{{ doc.char_count }} 字</span>
              <span class="meta-dot">·</span>
              <el-tag :type="statusConfig[doc.status]?.type" size="small" effect="plain">
                {{ statusConfig[doc.status]?.label }}
              </el-tag>
            </div>
          </div>
          <div class="doc-actions" @click.stop>
            <el-button
              type="danger"
              text
              size="small"
              @click="handleDelete(doc.id)"
              class="delete-btn"
            >
              删除
            </el-button>
          </div>
        </div>
      </div>

      <el-pagination
        v-if="total > pageSize"
        style="margin-top:20px;justify-content:flex-end"
        v-model:current-page="page"
        :page-size="pageSize"
        :total="total"
        layout="total, prev, pager, next"
        @current-change="fetchDocuments"
      />
    </el-card>

    <!-- 预览弹窗 -->
    <el-dialog v-model="previewDialog" :title="previewData.filename" width="680px">
      <div class="preview-content">{{ previewData.preview }}</div>
      <div class="preview-meta">
        总字数：{{ previewData.char_count }} · 预览：{{ previewData.preview_length }} 字
      </div>
    </el-dialog>
  </div>
</template>

<style scoped>
/* ═══ 统计卡片 ═══ */
.stats-row {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 14px;
  margin-bottom: 18px;
}
.stat-card {
  display: flex;
  align-items: center;
  gap: 14px;
  padding: 18px 20px;
  background: var(--bg-card);
  border-radius: var(--radius-md);
  border: 1px solid var(--border);
  transition: var(--transition);
}
.stat-card:hover {
  border-color: var(--border-strong);
}
.stat-icon {
  width: 40px;
  height: 40px;
  border-radius: var(--radius-sm);
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
  color: var(--primary);
}
.stat-value {
  font-family: var(--font-serif);
  font-size: 22px;
  font-weight: 600;
  color: var(--text-primary);
  line-height: 1;
}
.stat-label {
  font-size: 12px;
  color: var(--text-muted);
  margin-top: 3px;
}

/* ═══ 上传区 ═══ */
.upload-card { margin-bottom: 18px; }
.upload-area :deep(.el-upload-dragger) {
  border: 1.5px dashed var(--border-strong) !important;
  border-radius: var(--radius-md) !important;
  background: var(--bg-muted) !important;
  padding: 24px !important;
  transition: var(--transition) !important;
}
.upload-area :deep(.el-upload-dragger:hover) {
  border-color: var(--primary) !important;
  background: var(--primary-bg) !important;
}
.upload-inner { text-align: center; }
.upload-icon-wrap {
  color: var(--text-muted);
  margin-bottom: 8px;
  transition: color 0.15s;
}
.upload-area :deep(.el-upload-dragger:hover) .upload-icon-wrap { color: var(--primary); }
.upload-text { color: var(--text-secondary); font-size: 14px; }
.upload-link { color: var(--primary); font-weight: 500; }
.upload-hint { color: var(--text-muted); font-size: 12px; margin-top: 5px; }

/* ═══ 文档列表 ═══ */
.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}
.card-title {
  font-family: var(--font-serif);
  font-weight: 600;
  font-size: 15px;
  color: var(--text-primary);
}
.card-count {
  font-size: 12px;
  color: var(--text-muted);
  margin-left: 8px;
  font-weight: 400;
}

.doc-grid { display: flex; flex-direction: column; gap: 2px; }
.doc-item {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 12px 14px;
  border-radius: var(--radius-sm);
  border: 1px solid transparent;
  transition: var(--transition);
  cursor: pointer;
}
.doc-item:hover {
  background: var(--primary-bg);
}
.doc-icon { color: var(--text-muted); flex-shrink: 0; }
.doc-body { flex: 1; min-width: 0; }
.doc-name {
  font-weight: 500;
  font-size: 13.5px;
  color: var(--text-primary);
  margin-bottom: 3px;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}
.doc-meta {
  display: flex;
  align-items: center;
  gap: 6px;
  font-size: 12px;
  color: var(--text-muted);
}
.meta-dot { opacity: 0.4; }

.delete-btn {
  opacity: 0;
  transition: opacity 0.15s;
}
.doc-item:hover .delete-btn { opacity: 1; }

/* ═══ 预览弹窗 ═══ */
.preview-content {
  white-space: pre-wrap;
  line-height: 1.8;
  font-size: 14px;
  max-height: 480px;
  overflow-y: auto;
  padding: 20px;
  background: var(--bg-muted);
  border-radius: var(--radius-md);
  color: var(--text-primary);
}
.preview-meta {
  margin-top: 12px;
  color: var(--text-muted);
  font-size: 12px;
}

/* ═══ 响应式 ═══ */
@media (max-width: 768px) {
  .stats-row { grid-template-columns: 1fr; }
}
</style>

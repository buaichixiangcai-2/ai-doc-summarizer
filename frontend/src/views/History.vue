<script setup>
import { ref, onMounted } from 'vue'
import { summaryApi } from '../api'
import { Refresh } from '@element-plus/icons-vue'
import AppIcon from '../components/AppIcon.vue'
import EmptyState from '../components/EmptyState.vue'
import { statusConfig, modeConfig } from '../constants'

const tasks = ref([])
const total = ref(0)
const page = ref(1)
const loading = ref(false)
const detailDialog = ref(false)
const detail = ref(null)

const fetchTasks = async () => {
  loading.value = true
  try {
    const res = await summaryApi.tasks({ page: page.value, page_size: 20 })
    tasks.value = res.data.items
    total.value = res.data.total
  } finally { loading.value = false }
}

const handleDetail = async (id) => {
  try {
    const res = await summaryApi.task(id)
    detail.value = res.data
    detailDialog.value = true
  } catch {}
}

const formatResult = (result) => {
  if (!result) return '-'
  if (typeof result === 'string') return result
  return JSON.stringify(result, null, 2)
}

const formatTime = (timeStr) => {
  if (!timeStr) return ''
  const d = new Date(timeStr)
  const now = new Date()
  const diff = now - d
  if (diff < 60000) return '刚刚'
  if (diff < 3600000) return Math.floor(diff / 60000) + ' 分钟前'
  if (diff < 86400000) return Math.floor(diff / 3600000) + ' 小时前'
  return timeStr
}

onMounted(fetchTasks)
</script>

<template>
  <div class="page-history">
    <el-card shadow="never">
      <template #header>
        <div class="card-header">
          <div>
            <span class="card-title">摘要历史</span>
            <span v-if="total > 0" class="card-count">{{ total }} 条记录</span>
          </div>
          <el-button text @click="fetchTasks" :loading="loading">
            <el-icon><Refresh /></el-icon>
          </el-button>
        </div>
      </template>

      <!-- 空状态 -->
      <EmptyState v-if="tasks.length === 0 && !loading" title="暂无摘要记录" description="生成您的第一份摘要，记录将在此展示" />

      <!-- 任务列表 -->
      <div v-else class="task-list">
        <div
          v-for="task in tasks"
          :key="task.id"
          class="task-item"
          @click="handleDetail(task.id)"
        >
          <div
            class="task-mode"
            :style="{
              background: (modeConfig[task.mode]?.color || '#999') + '0a',
              color: modeConfig[task.mode]?.color || '#999',
              borderColor: (modeConfig[task.mode]?.color || '#999') + '20',
            }"
          >
            <el-icon v-if="modeConfig[task.mode]?.type === 'ep'" :size="13">
              <component :is="modeConfig[task.mode]?.icon" />
            </el-icon>
            <AppIcon v-else :name="modeConfig[task.mode]?.icon" :size="13" />
            <span>{{ modeConfig[task.mode]?.label }}</span>
          </div>
          <div class="task-body">
            <div class="task-row">
              <span class="task-id">任务 #{{ task.id }}</span>
              <el-tag :type="statusConfig[task.status]?.type" size="small" effect="plain">
                {{ statusConfig[task.status]?.text }}
              </el-tag>
            </div>
            <div class="task-meta">
              <span v-if="task.completion_tokens" class="meta-item">
                <span class="meta-label">Token</span>
                <span class="meta-val">{{ task.completion_tokens }}</span>
              </span>
              <span v-if="task.duration_ms" class="meta-item">
                <span class="meta-label">耗时</span>
                <span class="meta-val">{{ task.duration_ms }}ms</span>
              </span>
            </div>
          </div>
          <div class="task-time">{{ formatTime(task.created_at) || task.created_at }}</div>
        </div>
      </div>

      <el-pagination
        v-if="total > 20"
        style="margin-top:20px;justify-content:flex-end"
        v-model:current-page="page"
        :page-size="20"
        :total="total"
        layout="total, prev, pager, next"
        @current-change="fetchTasks"
      />
    </el-card>

    <!-- 详情弹窗 -->
    <el-dialog v-model="detailDialog" title="任务详情" width="680px">
      <pre v-if="detail" class="detail-content">{{ formatResult(detail.result) }}</pre>
    </el-dialog>
  </div>
</template>

<style scoped>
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

/* ═══ 任务列表 ═══ */
.task-list { display: flex; flex-direction: column; gap: 2px; }
.task-item {
  display: flex;
  align-items: center;
  gap: 14px;
  padding: 12px 14px;
  border-radius: var(--radius-sm);
  cursor: pointer;
  transition: var(--transition);
  border: 1px solid transparent;
}
.task-item:hover {
  background: var(--primary-bg);
}
.task-mode {
  display: flex;
  align-items: center;
  gap: 5px;
  padding: 5px 10px;
  border-radius: var(--radius-sm);
  font-size: 12px;
  font-weight: 500;
  white-space: nowrap;
  border: 1px solid;
}
.task-body { flex: 1; }
.task-row {
  display: flex;
  align-items: center;
  gap: 8px;
  margin-bottom: 3px;
}
.task-id {
  font-weight: 500;
  font-size: 13.5px;
  color: var(--text-primary);
}
.task-meta {
  display: flex;
  align-items: center;
  gap: 14px;
}
.meta-item {
  display: flex;
  align-items: center;
  gap: 4px;
  font-size: 12px;
}
.meta-label { color: var(--text-muted); }
.meta-val {
  color: var(--text-secondary);
  font-family: var(--font-mono);
  font-size: 12px;
  font-weight: 400;
}
.task-time {
  font-size: 12px;
  color: var(--text-muted);
  white-space: nowrap;
}

/* ═══ 详情内容 ═══ */
.detail-content {
  white-space: pre-wrap;
  font-size: 13px;
  line-height: 1.7;
  max-height: 500px;
  overflow: auto;
  background: var(--bg-muted);
  padding: 20px;
  border-radius: var(--radius-md);
  color: var(--text-primary);
}
</style>

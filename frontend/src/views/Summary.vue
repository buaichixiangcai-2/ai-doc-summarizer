<script setup>
import { ref, onMounted } from 'vue'
import { docApi, summaryApi, createSummarySSE } from '../api'
import { ElMessage } from 'element-plus'
import AppIcon from '../components/AppIcon.vue'
import EmptyState from '../components/EmptyState.vue'
import { modeOptions } from '../constants'

const documents = ref([])
const form = ref({
  document_id: null, mode: 'key_points', length: 'medium',
  style: 'formal', audience: 'general', focus_topics: [], language: 'zh',
})
const generating = ref(false)
const result = ref(null)
const streamedContent = ref('')
const sseController = ref(null)

onMounted(async () => {
  const res = await docApi.list({ page: 1, page_size: 100, status: 1 })
  documents.value = res.data.items
})

const handleGenerate = () => {
  if (!form.value.document_id) { ElMessage.warning('请选择文档'); return }
  generating.value = true; result.value = null; streamedContent.value = ''
  sseController.value = createSummarySSE(
    form.value,
    (content) => { streamedContent.value += content },
    (data) => { generating.value = false; result.value = data; ElMessage.success('摘要生成完成') },
    (err) => { generating.value = false; ElMessage.error(err.message || '生成失败') },
  )
}

const handleStop = () => { if (sseController.value) { sseController.value.abort(); generating.value = false } }

const modes = modeOptions
</script>

<template>
  <div class="page-summary">
    <div class="summary-layout">
      <!-- 左：配置面板 -->
      <div class="config-panel">
        <!-- 模式选择 -->
        <div class="mode-grid">
          <div
            v-for="m in modes"
            :key="m.value"
            :class="['mode-card', { active: form.mode === m.value }]"
            @click="form.mode = m.value"
          >
            <span class="mode-icon">
              <el-icon v-if="m.type === 'ep'" :size="18"><component :is="m.icon" /></el-icon>
              <AppIcon v-else :name="m.icon" :size="18" />
            </span>
            <span class="mode-label">{{ m.label }}</span>
            <span class="mode-desc">{{ m.desc }}</span>
          </div>
        </div>

        <!-- 参数卡片 -->
        <el-card shadow="never" class="config-card">
          <div class="config-section">
            <label class="config-label">选择文档</label>
            <el-select v-model="form.document_id" placeholder="选择已就绪的文档" style="width:100%" filterable size="large">
              <el-option v-for="d in documents" :key="d.id" :label="d.filename" :value="d.id" />
            </el-select>
          </div>

          <div class="config-row">
            <div class="config-section" style="flex:1">
              <label class="config-label">长度</label>
              <el-segmented v-model="form.length" :options="[{label:'短',value:'short'},{label:'中',value:'medium'},{label:'长',value:'long'}]" style="width:100%" />
            </div>
            <div class="config-section" style="flex:1">
              <label class="config-label">语言</label>
              <el-segmented v-model="form.language" :options="[{label:'中文',value:'zh'},{label:'English',value:'en'}]" style="width:100%" />
            </div>
          </div>

          <div class="config-row">
            <div class="config-section" style="flex:1">
              <label class="config-label">风格</label>
              <el-select v-model="form.style" size="default">
                <el-option label="正式" value="formal" /><el-option label="通俗" value="casual" />
                <el-option label="学术" value="academic" /><el-option label="营销" value="marketing" />
              </el-select>
            </div>
            <div class="config-section" style="flex:1">
              <label class="config-label">目标读者</label>
              <el-select v-model="form.audience" size="default">
                <el-option label="通用" value="general" /><el-option label="管理层" value="exec" />
                <el-option label="技术" value="tech" /><el-option label="客户" value="customer" />
              </el-select>
            </div>
          </div>

          <div class="config-section">
            <label class="config-label">聚焦主题 <span class="label-hint">（可选，最多3个）</span></label>
            <el-select v-model="form.focus_topics" multiple filterable allow-create default-first-option placeholder="输入关键词后回车" style="width:100%" />
          </div>

          <el-button
            type="primary"
            size="large"
            :loading="generating"
            @click="handleGenerate"
            class="generate-btn"
          >
            {{ generating ? '生成中...' : '开始生成' }}
          </el-button>
        </el-card>
      </div>

      <!-- 右：结果展示 -->
      <div class="result-panel">
        <el-card shadow="never" class="result-card">
          <template #header>
            <div class="result-header">
              <span class="result-title">摘要结果</span>
              <el-button v-if="generating" type="danger" text size="small" @click="handleStop">停止生成</el-button>
            </div>
          </template>

          <!-- 生成中 -->
          <div v-if="generating" class="result-body">
            <div v-if="streamedContent" class="stream-text">
              {{ streamedContent }}<span class="cursor">▎</span>
            </div>
            <div v-else class="loading-state">
              <div class="loading-dots">
                <span></span><span></span><span></span>
              </div>
              <div class="loading-text">正在分析文档，请稍候...</div>
            </div>
          </div>

          <!-- 生成完成 -->
          <div v-else-if="streamedContent" class="result-body">
            <div class="stream-text done">{{ streamedContent }}</div>
            <div v-if="result" class="result-stats">
              <div class="stat-pill">
                <span class="pill-label">Token</span>
                <span class="pill-value">{{ result.usage?.completion_tokens || '-' }}</span>
              </div>
              <div class="stat-pill">
                <span class="pill-label">耗时</span>
                <span class="pill-value">{{ result.usage?.duration_ms || '-' }}ms</span>
              </div>
              <div class="stat-pill">
                <span class="pill-label">任务</span>
                <span class="pill-value">#{{ result.task_id }}</span>
              </div>
            </div>
          </div>

          <!-- 空状态 -->
          <EmptyState v-else title="选择文档开始生成" description="配置左侧参数后点击「开始生成」" />
        </el-card>
      </div>
    </div>
  </div>
</template>

<style scoped>
.summary-layout {
  display: grid;
  grid-template-columns: 360px 1fr;
  gap: 18px;
}
.config-panel { display: flex; flex-direction: column; gap: 14px; }
.result-panel { min-width: 0; }

/* ═══ 模式卡片 ═══ */
.mode-grid {
  display: grid;
  grid-template-columns: repeat(2, 1fr);
  gap: 8px;
}
.mode-card {
  display: flex;
  flex-direction: column;
  align-items: center;
  padding: 16px 10px;
  border-radius: var(--radius-md);
  background: var(--bg-card);
  border: 1.5px solid var(--border);
  cursor: pointer;
  transition: var(--transition);
  text-align: center;
}
.mode-card:hover {
  border-color: var(--border-strong);
}
.mode-card.active {
  border-color: var(--primary);
  background: var(--primary-bg);
}
.mode-icon {
  color: var(--text-muted);
  margin-bottom: 6px;
  transition: color 0.15s;
}
.mode-card.active .mode-icon { color: var(--primary); }
.mode-label {
  font-size: 13px;
  font-weight: 500;
  color: var(--text-primary);
  margin-bottom: 2px;
}
.mode-desc {
  font-size: 11px;
  color: var(--text-muted);
}

/* ═══ 配置卡片 ═══ */
.config-section { margin-bottom: 14px; }
.config-label {
  display: block;
  font-size: 13px;
  font-weight: 500;
  color: var(--text-secondary);
  margin-bottom: 6px;
}
.label-hint {
  color: var(--text-muted);
  font-weight: 400;
  font-size: 12px;
}
.config-row { display: flex; gap: 12px; }

.generate-btn {
  width: 100%;
  height: 46px !important;
  font-size: 14px !important;
  font-weight: 500 !important;
  border-radius: var(--radius-sm) !important;
  margin-top: 6px;
}

/* ═══ 结果卡片 ═══ */
.result-card { min-height: 520px; }
.result-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}
.result-title {
  font-family: var(--font-serif);
  font-weight: 600;
  font-size: 15px;
  color: var(--text-primary);
}
.result-body { min-height: 360px; }

.stream-text {
  white-space: pre-wrap;
  line-height: 1.8;
  font-size: 14px;
  color: var(--text-primary);
  padding: 20px;
  background: var(--bg-muted);
  border-radius: var(--radius-md);
  min-height: 200px;
}
.stream-text.done {
  border-left: 2px solid var(--primary);
}

@keyframes blink { 50% { opacity: 0; } }
.cursor {
  color: var(--primary);
  animation: blink 0.8s infinite;
  font-weight: 300;
}

/* 加载动画 — 三个点 */
.loading-state {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  padding: 80px 0;
}
.loading-dots {
  display: flex;
  gap: 5px;
  margin-bottom: 14px;
}
.loading-dots span {
  width: 6px;
  height: 6px;
  border-radius: 50%;
  background: var(--primary);
  opacity: 0.3;
  animation: dotPulse 1.2s ease-in-out infinite;
}
.loading-dots span:nth-child(2) { animation-delay: 0.2s; }
.loading-dots span:nth-child(3) { animation-delay: 0.4s; }
@keyframes dotPulse {
  0%, 100% { opacity: 0.3; transform: scale(1); }
  50% { opacity: 1; transform: scale(1.15); }
}
.loading-text { color: var(--text-muted); font-size: 13px; }

/* 结果统计 */
.result-stats {
  display: flex;
  gap: 8px;
  margin-top: 14px;
  flex-wrap: wrap;
}
.stat-pill {
  display: flex;
  align-items: center;
  gap: 6px;
  padding: 5px 12px;
  background: var(--bg-muted);
  border: 1px solid var(--border);
  border-radius: 20px;
  font-size: 12px;
}
.pill-label {
  color: var(--text-muted);
  font-weight: 400;
}
.pill-value {
  color: var(--text-primary);
  font-weight: 500;
  font-family: var(--font-mono);
  font-size: 12px;
}

/* ═══ 响应式 ═══ */
@media (max-width: 1024px) {
  .summary-layout { grid-template-columns: 1fr; }
}
</style>

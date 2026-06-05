<script setup>
import { ref, onMounted } from 'vue'
import { apiKeyApi } from '../api'
import { ElMessage, ElMessageBox } from 'element-plus'
import { Key } from '@element-plus/icons-vue'
import EmptyState from '../components/EmptyState.vue'

const keys = ref([])
const loading = ref(false)
const newKeyDialog = ref(false)
const newKeyData = ref(null)

const fetchKeys = async () => {
  loading.value = true
  try { const res = await apiKeyApi.list(); keys.value = res.data } finally { loading.value = false }
}

const handleCreate = async () => {
  try {
    const res = await apiKeyApi.create()
    newKeyData.value = res.data
    newKeyDialog.value = true
    fetchKeys()
  } catch {}
}

const handleRevoke = async (id) => {
  try {
    await ElMessageBox.confirm('吊销后不可恢复，确认吊销？', '确认吊销', {
      type: 'warning',
      confirmButtonText: '确认吊销',
      cancelButtonText: '取消',
    })
  } catch { return }
  try { await apiKeyApi.revoke(id); ElMessage.success('已吊销'); fetchKeys() } catch {}
}

const copyToClipboard = async (text) => {
  try {
    await navigator.clipboard.writeText(text)
    ElMessage.success('已复制到剪贴板')
  } catch {
    ElMessage.warning('复制失败，请手动复制')
  }
}

const maskKey = (key) => {
  if (!key || key.length < 12) return key
  return key.slice(0, 8) + '••••••••' + key.slice(-4)
}

onMounted(fetchKeys)
</script>

<template>
  <div class="page-apikeys">
    <el-card shadow="never">
      <template #header>
        <div class="card-header">
          <div>
            <span class="card-title">API Key 管理</span>
            <p class="card-desc">通过 HMAC 签名调用摘要接口，Secret 仅创建时展示一次</p>
          </div>
          <el-button type="primary" @click="handleCreate">+ 创建 API Key</el-button>
        </div>
      </template>

      <!-- 空状态 -->
      <EmptyState v-if="keys.length === 0 && !loading" title="暂无 API Key" description="创建一个 API Key 以通过接口调用摘要服务">
        <el-button type="primary" @click="handleCreate" style="margin-top:16px">创建第一个 API Key</el-button>
      </EmptyState>

      <!-- Key 列表 -->
      <div v-else class="key-list">
        <div
          v-for="key in keys"
          :key="key.id"
          class="key-item"
          :class="{ revoked: key.status === 1 }"
        >
          <div class="key-status-indicator" :class="key.status === 0 ? 'active' : 'revoked'"></div>
          <div class="key-icon-wrap">
            <el-icon :size="18"><Key /></el-icon>
          </div>
          <div class="key-body">
            <div class="key-ak-row">
              <code class="key-ak">{{ maskKey(key.access_key) }}</code>
              <button class="copy-btn" @click="copyToClipboard(key.access_key)" title="复制">
                <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
                  <rect x="9" y="9" width="13" height="13" rx="2" ry="2"/><path d="M5 15H4a2 2 0 0 1-2-2V4a2 2 0 0 1 2-2h9a2 2 0 0 1 2 2v1"/>
                </svg>
              </button>
            </div>
            <div class="key-meta">
              <el-tag :type="key.status === 0 ? 'success' : 'danger'" size="small" effect="plain">
                {{ key.status === 0 ? '启用' : '已吊销' }}
              </el-tag>
              <span v-if="key.last_used_at" class="meta-text">最近使用：{{ key.last_used_at }}</span>
              <span class="meta-text">创建：{{ key.created_at }}</span>
            </div>
          </div>
          <el-button v-if="key.status === 0" type="danger" text size="small" @click="handleRevoke(key.id)">吊销</el-button>
        </div>
      </div>
    </el-card>

    <!-- 新 Key 弹窗 -->
    <el-dialog v-model="newKeyDialog" title="API Key 创建成功" width="520px">
      <div class="new-key-warning">
        <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
          <path d="M10.29 3.86L1.82 18a2 2 0 0 0 1.71 3h16.94a2 2 0 0 0 1.71-3L13.71 3.86a2 2 0 0 0-3.42 0z"/>
          <line x1="12" y1="9" x2="12" y2="13"/><line x1="12" y1="17" x2="12.01" y2="17"/>
        </svg>
        <span>Secret 仅展示一次，请立即保存！</span>
      </div>
      <div class="new-key-box">
        <div class="key-field">
          <label>Access Key</label>
          <div class="key-value-row">
            <code>{{ newKeyData?.access_key }}</code>
            <button class="copy-btn-inline" @click="copyToClipboard(newKeyData?.access_key)">复制</button>
          </div>
        </div>
        <div class="key-field">
          <label>Secret</label>
          <div class="key-value-row">
            <code>{{ newKeyData?.secret }}</code>
            <button class="copy-btn-inline" @click="copyToClipboard(newKeyData?.secret)">复制</button>
          </div>
        </div>
      </div>
    </el-dialog>
  </div>
</template>

<style scoped>
.card-header {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
}
.card-title {
  font-family: var(--font-serif);
  font-weight: 600;
  font-size: 15px;
  color: var(--text-primary);
}
.card-desc {
  color: var(--text-muted);
  font-size: 12px;
  margin-top: 3px;
}

/* ═══ Key 列表 ═══ */
.key-list { display: flex; flex-direction: column; gap: 6px; }
.key-item {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 14px 16px;
  border-radius: var(--radius-md);
  border: 1px solid var(--border);
  transition: var(--transition);
  position: relative;
  overflow: hidden;
}
.key-item:hover {
  background: var(--primary-bg);
}
.key-item.revoked { opacity: 0.55; }

/* 左侧状态指示线 */
.key-status-indicator {
  position: absolute;
  left: 0;
  top: 0;
  bottom: 0;
  width: 2px;
}
.key-status-indicator.active { background: var(--color-success); }
.key-status-indicator.revoked { background: var(--color-danger); opacity: 0.5; }

.key-icon-wrap {
  width: 36px;
  height: 36px;
  border-radius: var(--radius-sm);
  background: var(--primary-bg);
  display: flex;
  align-items: center;
  justify-content: center;
  color: var(--primary);
  flex-shrink: 0;
}

.key-body { flex: 1; }
.key-ak-row {
  display: flex;
  align-items: center;
  gap: 6px;
  margin-bottom: 5px;
}
.key-ak {
  font-family: var(--font-mono);
  font-size: 13px;
  color: var(--text-primary);
  background: var(--primary-bg);
  padding: 2px 8px;
  border-radius: 4px;
  letter-spacing: 0.3px;
}
.copy-btn {
  color: var(--text-muted);
  padding: 3px;
  border-radius: 3px;
  display: flex;
  align-items: center;
  transition: all 0.15s;
}
.copy-btn:hover {
  color: var(--primary);
  background: var(--primary-bg);
}

.key-meta {
  display: flex;
  align-items: center;
  gap: 10px;
}
.meta-text {
  font-size: 12px;
  color: var(--text-muted);
}

/* ═══ 新 Key 弹窗内容 ═══ */
.new-key-warning {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 12px 14px;
  background: rgba(191, 135, 0, 0.06);
  border: 1px solid rgba(191, 135, 0, 0.15);
  border-radius: var(--radius-sm);
  color: #9a6700;
  font-size: 13px;
  font-weight: 500;
  margin-bottom: 14px;
}
.new-key-box {
  background: var(--bg-muted);
  border-radius: var(--radius-md);
  padding: 18px;
}
.key-field { margin-bottom: 12px; }
.key-field:last-child { margin-bottom: 0; }
.key-field label {
  font-size: 11px;
  color: var(--text-muted);
  font-weight: 500;
  text-transform: uppercase;
  letter-spacing: 0.5px;
}
.key-value-row {
  display: flex;
  align-items: center;
  gap: 8px;
  margin-top: 5px;
}
.key-value-row code {
  font-family: var(--font-mono);
  font-size: 13px;
  color: var(--text-primary);
  word-break: break-all;
  flex: 1;
}
.copy-btn-inline {
  font-size: 12px;
  color: var(--primary);
  font-weight: 500;
  padding: 3px 10px;
  border-radius: var(--radius-sm);
  border: 1px solid rgba(176, 125, 88, 0.2);
  background: var(--bg-card);
  transition: all 0.15s;
  white-space: nowrap;
}
.copy-btn-inline:hover {
  background: var(--primary-bg);
}
</style>

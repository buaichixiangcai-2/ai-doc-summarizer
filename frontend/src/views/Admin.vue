<script setup>
import { ref, onMounted } from 'vue'
import { adminApi } from '../api'
import { ElMessage } from 'element-plus'
import { CircleCheck, Timer, Document } from '@element-plus/icons-vue'
import AppIcon from '../components/AppIcon.vue'

const activeTab = ref('dashboard')
const dashboard = ref({})
const users = ref([])
const templates = ref([])
const modelConfig = ref({})

const fetchDashboard = async () => { try { const res = await adminApi.dashboardOverview(); dashboard.value = res.data } catch { ElMessage.error('获取大盘数据失败') } }
const fetchUsers = async () => { try { const res = await adminApi.users({ page: 1, page_size: 100 }); users.value = res.data.items } catch { ElMessage.error('获取用户列表失败') } }
const toggleUser = async (user) => {
  try {
    await adminApi.updateUserStatus(user.id, { is_disabled: user.is_disabled ? 0 : 1 })
    ElMessage.success('状态已更新'); fetchUsers()
  } catch { ElMessage.error('更新失败') }
}
const fetchTemplates = async () => { try { const res = await adminApi.templates(); templates.value = res.data } catch { ElMessage.error('获取模板失败') } }
const tplDialog = ref(false)
const tplForm = ref({ name: '', mode: 'structured', prompt_template: '', description: '' })
const handleCreateTpl = async () => {
  try { await adminApi.createTemplate(tplForm.value); ElMessage.success('模板创建成功'); tplDialog.value = false; fetchTemplates() } catch { ElMessage.error('创建失败') }
}
const handleDeleteTpl = async (id) => {
  try { await adminApi.deleteTemplate(id); ElMessage.success('已删除'); fetchTemplates() } catch { ElMessage.error('删除失败') }
}
const fetchModelConfig = async () => { try { const res = await adminApi.modelConfig(); modelConfig.value = res.data } catch { ElMessage.error('获取配置失败') } }
const handleSaveConfig = async () => {
  try { await adminApi.updateModelConfig(modelConfig.value); ElMessage.success('配置已保存') } catch { ElMessage.error('保存失败') }
}

onMounted(() => { fetchDashboard(); fetchUsers(); fetchTemplates(); fetchModelConfig() })
</script>

<template>
  <div class="page-admin">
    <el-tabs v-model="activeTab" class="admin-tabs">
      <!-- 调用大盘 -->
      <el-tab-pane label="调用大盘" name="dashboard">
        <div class="dash-grid">
          <div class="dash-card">
            <div class="dash-icon" style="background: rgba(176,125,88,0.06)">
              <AppIcon name="activity" :size="20" style="color:var(--primary)" />
            </div>
            <div class="dash-body">
              <div class="dash-value">{{ dashboard.total_calls || 0 }}</div>
              <div class="dash-label">总调用量</div>
            </div>
          </div>
          <div class="dash-card">
            <div class="dash-icon" style="background: rgba(45,164,78,0.06)">
              <el-icon :size="20" style="color:var(--color-success)"><CircleCheck /></el-icon>
            </div>
            <div class="dash-body">
              <div class="dash-value">{{ ((dashboard.success_rate || 0) * 100).toFixed(1) }}%</div>
              <div class="dash-label">成功率</div>
            </div>
          </div>
          <div class="dash-card">
            <div class="dash-icon" style="background: rgba(191,135,0,0.06)">
              <el-icon :size="20" style="color:var(--color-warning)"><Timer /></el-icon>
            </div>
            <div class="dash-body">
              <div class="dash-value">{{ dashboard.avg_duration_ms || 0 }}<span class="value-unit">ms</span></div>
              <div class="dash-label">平均耗时</div>
            </div>
          </div>
          <div class="dash-card">
            <div class="dash-icon" style="background: rgba(87,96,106,0.06)">
              <el-icon :size="20" style="color:var(--color-info)"><Document /></el-icon>
            </div>
            <div class="dash-body">
              <div class="dash-value">{{ ((dashboard.total_prompt_tokens || 0) + (dashboard.total_completion_tokens || 0)).toLocaleString() }}</div>
              <div class="dash-label">Token 消耗</div>
            </div>
          </div>
        </div>
      </el-tab-pane>

      <!-- 用户管理 -->
      <el-tab-pane label="用户管理" name="users">
        <el-card shadow="never">
          <el-table :data="users" stripe>
            <el-table-column prop="id" label="ID" width="60" />
            <el-table-column prop="username" label="用户名" />
            <el-table-column prop="role" label="角色" width="80">
              <template #default="{ row }">
                <el-tag :type="row.role === 'admin' ? 'danger' : 'info'" size="small" effect="plain">{{ row.role }}</el-tag>
              </template>
            </el-table-column>
            <el-table-column prop="daily_quota" label="配额" width="80" />
            <el-table-column label="状态" width="80">
              <template #default="{ row }">
                <el-tag :type="row.is_disabled ? 'danger' : 'success'" size="small" effect="plain">{{ row.is_disabled ? '禁用' : '启用' }}</el-tag>
              </template>
            </el-table-column>
            <el-table-column label="操作" width="80">
              <template #default="{ row }">
                <el-button text size="small" @click="toggleUser(row)">{{ row.is_disabled ? '启用' : '禁用' }}</el-button>
              </template>
            </el-table-column>
          </el-table>
        </el-card>
      </el-tab-pane>

      <!-- 模板管理 -->
      <el-tab-pane label="模板管理" name="templates">
        <el-card shadow="never">
          <template #header>
            <div class="card-header">
              <span class="card-title">摘要模板</span>
              <el-button type="primary" size="small" @click="tplDialog = true">+ 新建模板</el-button>
            </div>
          </template>
          <el-table :data="templates" stripe>
            <el-table-column prop="id" label="ID" width="60" />
            <el-table-column prop="name" label="名称" />
            <el-table-column prop="mode" label="模式" width="100" />
            <el-table-column label="内置" width="70">
              <template #default="{ row }">
                <el-tag :type="row.is_builtin ? 'info' : 'success'" size="small" effect="plain">{{ row.is_builtin ? '是' : '否' }}</el-tag>
              </template>
            </el-table-column>
            <el-table-column label="操作" width="80">
              <template #default="{ row }">
                <el-button v-if="!row.is_builtin" type="danger" text size="small" @click="handleDeleteTpl(row.id)">删除</el-button>
              </template>
            </el-table-column>
          </el-table>
        </el-card>
      </el-tab-pane>

      <!-- 模型配置 -->
      <el-tab-pane label="模型配置" name="config">
        <el-card shadow="never" class="config-card">
          <el-form label-width="120px" style="max-width:480px">
            <el-form-item label="Turbo 模型"><el-input v-model="modelConfig.model_turbo" /></el-form-item>
            <el-form-item label="Long 模型"><el-input v-model="modelConfig.model_long" /></el-form-item>
            <el-form-item label="Temperature"><el-input-number v-model="modelConfig.temperature" :min="0" :max="2" :step="0.1" /></el-form-item>
            <el-form-item label="Max Tokens"><el-input-number v-model="modelConfig.max_tokens" :min="256" :max="32768" :step="256" /></el-form-item>
            <el-form-item label="Map-Reduce 阈值"><el-input-number v-model="modelConfig.map_reduce_threshold" :min="1000" :max="32000" :step="500" /></el-form-item>
            <el-form-item>
              <el-button type="primary" @click="handleSaveConfig">保存配置</el-button>
            </el-form-item>
          </el-form>
        </el-card>
      </el-tab-pane>
    </el-tabs>

    <!-- 新建模板弹窗 -->
    <el-dialog v-model="tplDialog" title="新建模板" width="560px">
      <el-form label-width="70px">
        <el-form-item label="名称"><el-input v-model="tplForm.name" /></el-form-item>
        <el-form-item label="模式">
          <el-select v-model="tplForm.mode" style="width:100%">
            <el-option label="一句话" value="one_sentence" /><el-option label="关键要点" value="key_points" />
            <el-option label="结构化" value="structured" /><el-option label="思维导图" value="mindmap" />
          </el-select>
        </el-form-item>
        <el-form-item label="Prompt"><el-input v-model="tplForm.prompt_template" type="textarea" :rows="6" /></el-form-item>
        <el-form-item label="说明"><el-input v-model="tplForm.description" /></el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="tplDialog = false">取消</el-button>
        <el-button type="primary" @click="handleCreateTpl">创建</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<style scoped>
.admin-tabs :deep(.el-tabs__item) {
  font-weight: 500;
  font-size: 14px;
}

/* ═══ 大盘卡片 ═══ */
.dash-grid {
  display: grid;
  grid-template-columns: repeat(4, 1fr);
  gap: 14px;
}
.dash-card {
  display: flex;
  align-items: center;
  gap: 14px;
  padding: 20px;
  background: var(--bg-card);
  border-radius: var(--radius-md);
  border: 1px solid var(--border);
  transition: var(--transition);
}
.dash-card:hover {
  border-color: var(--border-strong);
}
.dash-icon {
  width: 42px;
  height: 42px;
  border-radius: var(--radius-sm);
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
}

.dash-value {
  font-family: var(--font-serif);
  font-size: 24px;
  font-weight: 600;
  color: var(--text-primary);
  line-height: 1;
}
.value-unit {
  font-family: var(--font-sans);
  font-size: 13px;
  font-weight: 400;
  color: var(--text-muted);
  margin-left: 2px;
}
.dash-label {
  font-size: 12px;
  color: var(--text-muted);
  margin-top: 3px;
}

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

.config-card { margin-top: 8px; }

/* ═══ 响应式 ═══ */
@media (max-width: 1024px) {
  .dash-grid { grid-template-columns: repeat(2, 1fr); }
}
@media (max-width: 640px) {
  .dash-grid { grid-template-columns: 1fr; }
}
</style>

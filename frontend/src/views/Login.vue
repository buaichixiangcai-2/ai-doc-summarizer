<script setup>
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import { useUserStore } from '../stores/user'
import { ElMessage } from 'element-plus'
import { Lock } from '@element-plus/icons-vue'
import AppIcon from '../components/AppIcon.vue'

const router = useRouter()
const userStore = useUserStore()

const isRegister = ref(false)
const form = ref({ username: '', password: '' })
const loading = ref(false)

const handleSubmit = async () => {
  if (!form.value.username || !form.value.password) {
    ElMessage.warning('请填写完整信息')
    return
  }
  loading.value = true
  try {
    if (isRegister.value) {
      await userStore.register(form.value.username, form.value.password)
      ElMessage.success('注册成功，请登录')
      isRegister.value = false
    } else {
      await userStore.login(form.value.username, form.value.password)
      ElMessage.success('登录成功')
      router.push('/')
    }
  } catch (e) {
    ElMessage.error(e?.response?.data?.detail || (isRegister.value ? '注册失败' : '登录失败'))
  } finally {
    loading.value = false
  }
}
</script>

<template>
  <div class="login-page">
    <!-- 左侧装饰面板 -->
    <div class="login-aside">
      <div class="aside-content">
        <div class="aside-badge">AI · 文档 · 摘要</div>
        <h1 class="aside-title">
          智文摘要
          <br />
          <span class="aside-title-en">Intelligent</span>
          <span class="aside-title-en">Summarizer</span>
        </h1>
        <p class="aside-desc">
          驱动于先进的人工智能模型，<br />
          为您将冗长文档提炼为精炼摘要。
        </p>

        <!-- 特性点 -->
        <div class="aside-features">
          <div class="feature-item">
            <span class="feature-icon">
              <AppIcon name="zap" :size="16" />
            </span>
            <span>流式生成，即时预览</span>
          </div>
          <div class="feature-item">
            <span class="feature-icon">
              <AppIcon name="target" :size="16" />
            </span>
            <span>多种摘要模式</span>
          </div>
          <div class="feature-item">
            <span class="feature-icon">
              <el-icon :size="16"><Lock /></el-icon>
            </span>
            <span>安全的 API 访问</span>
          </div>
        </div>
      </div>

      <!-- 底部版本 -->
      <div class="aside-footer">v1.0 · Powered by DashScope</div>
    </div>

    <!-- 右侧登录表单 -->
    <div class="login-main">
      <div class="login-card">
        <!-- 品牌标识（移动端可见） -->
        <div class="mobile-brand">
          <div class="brand-mark">文</div>
          <span>智文摘要</span>
        </div>

        <div class="form-header">
          <h2 class="form-title">{{ isRegister ? '创建账号' : '欢迎回来' }}</h2>
          <p class="form-subtitle">{{ isRegister ? '注册一个新账号以开始使用' : '请登录您的账号继续使用' }}</p>
        </div>

        <!-- 表单 -->
        <el-form @submit.prevent="handleSubmit" class="login-form">
          <div class="input-group">
            <label class="input-label">用户名</label>
            <el-input
              v-model="form.username"
              placeholder="请输入用户名"
              size="large"
              @keyup.enter="handleSubmit"
            />
          </div>
          <div class="input-group">
            <label class="input-label">密码</label>
            <el-input
              v-model="form.password"
              type="password"
              placeholder="请输入密码"
              size="large"
              show-password
              @keyup.enter="handleSubmit"
            />
          </div>
          <el-button
            type="primary"
            :loading="loading"
            @click="handleSubmit"
            size="large"
            class="submit-btn"
          >
            <span v-if="!loading">{{ isRegister ? '注册' : '登录' }}</span>
            <span v-else>{{ isRegister ? '注册中...' : '登录中...' }}</span>
          </el-button>
        </el-form>

        <!-- 切换 -->
        <p class="switch-text">
          {{ isRegister ? '已有账号？' : '还没有账号？' }}
          <span class="switch-link" @click="isRegister = !isRegister">
            {{ isRegister ? '去登录' : '去注册' }}
          </span>
        </p>
      </div>
    </div>
  </div>
</template>

<style scoped>
.login-page {
  display: flex;
  min-height: 100vh;
  background: var(--bg-page);
}

/* ═══ 左侧装饰面板 ═══ */
.login-aside {
  width: 45%;
  min-width: 400px;
  background: linear-gradient(160deg, #191924 0%, #22222e 100%);
  display: flex;
  flex-direction: column;
  justify-content: space-between;
  position: relative;
  overflow: hidden;
}

/* 噪点纹理 — 极淡 */
.login-aside::before {
  content: '';
  position: absolute;
  inset: 0;
  opacity: 0.025;
  pointer-events: none;
  background-image: url("data:image/svg+xml,%3Csvg viewBox='0 0 256 256' xmlns='http://www.w3.org/2000/svg'%3E%3Cfilter id='n'%3E%3CfeTurbulence type='fractalNoise' baseFrequency='0.85' numOctaves='4' stitchTiles='stitch'/%3E%3C/filter%3E%3Crect width='100%25' height='100%25' filter='url(%23n)'/%3E%3C/svg%3E");
  background-size: 200px 200px;
}

/* 铜色光晕 — 克制 */
.login-aside::after {
  content: '';
  position: absolute;
  width: 260px;
  height: 260px;
  bottom: -60px;
  right: -60px;
  border-radius: 50%;
  background: radial-gradient(circle, rgba(176, 125, 88, 0.12) 0%, transparent 70%);
  pointer-events: none;
}

.aside-content {
  padding: 60px 48px;
  position: relative;
  z-index: 1;
}

.aside-badge {
  display: inline-block;
  padding: 4px 12px;
  border: 1px solid rgba(176, 125, 88, 0.25);
  border-radius: 20px;
  color: var(--primary-light);
  font-size: 11px;
  font-weight: 500;
  letter-spacing: 2px;
  margin-bottom: 28px;
}

.aside-title {
  font-family: var(--font-serif);
  font-size: 38px;
  font-weight: 600;
  color: var(--text-on-dark);
  line-height: 1.2;
  letter-spacing: 2px;
  margin-bottom: 20px;
}
.aside-title-en {
  font-family: var(--font-sans);
  font-size: 26px;
  font-weight: 300;
  color: rgba(255, 255, 255, 0.18);
  letter-spacing: 4px;
  display: block;
}

.aside-desc {
  color: var(--text-on-dark-muted);
  font-size: 14px;
  line-height: 1.8;
  margin-bottom: 40px;
}

/* 特性点 */
.aside-features {
  display: flex;
  flex-direction: column;
  gap: 10px;
}
.feature-item {
  display: flex;
  align-items: center;
  gap: 12px;
  color: rgba(255, 255, 255, 0.5);
  font-size: 13px;
  padding: 7px 0;
}
.feature-icon {
  width: 28px;
  height: 28px;
  border-radius: var(--radius-sm);
  background: rgba(176, 125, 88, 0.08);
  display: flex;
  align-items: center;
  justify-content: center;
  color: var(--primary-light);
  flex-shrink: 0;
}

.aside-footer {
  padding: 24px 48px;
  color: rgba(255, 255, 255, 0.12);
  font-size: 11px;
  letter-spacing: 1px;
  position: relative;
  z-index: 1;
}

/* ═══ 右侧登录表单 ═══ */
.login-main {
  flex: 1;
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 40px;
  position: relative;
}

.login-card {
  width: 100%;
  max-width: 400px;
}

/* 移动端品牌标识（桌面端隐藏） */
.mobile-brand {
  display: none;
  align-items: center;
  gap: 10px;
  margin-bottom: 32px;
  font-family: var(--font-serif);
  font-size: 18px;
  font-weight: 600;
  color: var(--text-primary);
}
.brand-mark {
  width: 36px;
  height: 36px;
  border-radius: var(--radius-sm);
  background: var(--primary);
  color: #fff;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 16px;
  font-family: var(--font-serif);
}

.form-header { margin-bottom: 32px; }
.form-title {
  font-family: var(--font-serif);
  font-size: 24px;
  font-weight: 600;
  color: var(--text-primary);
  letter-spacing: 0.3px;
  margin-bottom: 8px;
}
.form-subtitle {
  color: var(--text-muted);
  font-size: 14px;
}

/* 表单 */
.login-form { margin-bottom: 24px; }
.input-group { margin-bottom: 18px; }
.input-label {
  display: block;
  font-size: 13px;
  font-weight: 500;
  color: var(--text-secondary);
  margin-bottom: 6px;
}

.login-form :deep(.el-input__wrapper) {
  height: 44px;
  border-radius: var(--radius-sm) !important;
  background: var(--bg-card) !important;
}
.login-form :deep(.el-input__inner) {
  font-size: 14px;
}

.submit-btn {
  width: 100%;
  height: 46px !important;
  font-size: 14px !important;
  font-weight: 500 !important;
  border-radius: var(--radius-sm) !important;
  margin-top: 4px;
}

/* 切换文字 */
.switch-text {
  text-align: center;
  color: var(--text-muted);
  font-size: 13px;
}
.switch-link {
  color: var(--primary);
  font-weight: 500;
  cursor: pointer;
  transition: color 0.15s;
}
.switch-link:hover {
  color: var(--primary-dark);
}

/* ═══ 响应式 ═══ */
@media (max-width: 768px) {
  .login-page { flex-direction: column; }
  .login-aside {
    width: 100%;
    min-width: unset;
    min-height: unset;
    padding: 0;
  }
  .aside-content { padding: 36px 24px; }
  .aside-title { font-size: 28px; }
  .aside-title-en { font-size: 18px; }
  .aside-features { display: none; }
  .aside-footer { display: none; }
  .login-main { padding: 28px 20px; }
  .mobile-brand { display: flex; }
}
</style>

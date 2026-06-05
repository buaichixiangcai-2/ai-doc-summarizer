<script setup>
import { computed, ref } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import { useUserStore } from '../stores/user'
import { ElMessage } from 'element-plus'
import { Document, MagicStick, DataAnalysis, Key, Setting } from '@element-plus/icons-vue'

const router = useRouter()
const route = useRoute()
const userStore = useUserStore()

const activeMenu = computed(() => route.path)
const isAdmin = computed(() => userStore.user?.role === 'admin')
const mobileMenuOpen = ref(false)

const menuItems = [
  { path: '/documents', icon: Document, label: '文档管理' },
  { path: '/summary', icon: MagicStick, label: '摘要生成' },
  { path: '/history', icon: DataAnalysis, label: '历史记录' },
  { path: '/api-keys', icon: Key, label: 'API Key' },
]
const adminItem = { path: '/admin', icon: Setting, label: '管理后台' }

const handleLogout = () => {
  userStore.logout()
  ElMessage.success('已退出登录')
  router.push('/login')
}

const toggleMobileMenu = () => { mobileMenuOpen.value = !mobileMenuOpen.value }
const closeMobileMenu = () => { mobileMenuOpen.value = false }
</script>

<template>
  <el-container class="layout">
    <!-- 移动端遮罩 -->
    <div v-if="mobileMenuOpen" class="mobile-overlay" @click="closeMobileMenu"></div>

    <!-- 侧边栏 -->
    <el-aside :class="['sidebar', { open: mobileMenuOpen }]" width="240px">
      <!-- Logo -->
      <div class="sidebar-logo">
        <div class="logo-mark">文</div>
        <div class="logo-text">
          <span class="logo-title">智文摘要</span>
        </div>
      </div>

      <!-- 导航菜单 -->
      <nav class="sidebar-nav">
        <router-link
          v-for="item in menuItems"
          :key="item.path"
          :to="item.path"
          :class="['nav-item', { active: activeMenu === item.path }]"
          @click="closeMobileMenu"
        >
          <el-icon class="nav-icon"><component :is="item.icon" /></el-icon>
          <span class="nav-label">{{ item.label }}</span>
        </router-link>

        <template v-if="isAdmin">
          <div class="nav-divider">
            <span class="divider-line"></span>
            <span class="divider-text">管理</span>
            <span class="divider-line"></span>
          </div>
          <router-link
            :to="adminItem.path"
            :class="['nav-item', { active: activeMenu === adminItem.path }]"
            @click="closeMobileMenu"
          >
            <el-icon class="nav-icon"><component :is="adminItem.icon" /></el-icon>
            <span class="nav-label">{{ adminItem.label }}</span>
          </router-link>
        </template>
      </nav>

      <!-- 用户信息 -->
      <div class="sidebar-footer">
        <div class="user-card">
          <div class="user-avatar">{{ userStore.user?.username?.[0]?.toUpperCase() || 'U' }}</div>
          <div class="user-info">
            <div class="user-name">{{ userStore.user?.username }}</div>
            <div class="user-role">{{ userStore.user?.role === 'admin' ? '管理员' : '普通用户' }}</div>
          </div>
          <button class="logout-btn" @click="handleLogout" title="退出登录">
            <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
              <path d="M9 21H5a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h4"/>
              <polyline points="16 17 21 12 16 7"/>
              <line x1="21" y1="12" x2="9" y2="12"/>
            </svg>
          </button>
        </div>
      </div>
    </el-aside>

    <!-- 主内容区 -->
    <el-container class="main-container">
      <el-header class="main-header">
        <div class="header-left">
          <!-- 移动端菜单按钮 -->
          <button class="mobile-menu-btn" @click="toggleMobileMenu">
            <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round">
              <line x1="3" y1="6" x2="21" y2="6"/><line x1="3" y1="12" x2="21" y2="12"/><line x1="3" y1="18" x2="21" y2="18"/>
            </svg>
          </button>
          <h2 class="page-title">{{ route.meta.title || 'AI 文档摘要生成器' }}</h2>
        </div>
        <div class="header-right">
          <div class="header-badge">
            <span class="badge-dot"></span>
            <span class="badge-text">系统运行中</span>
          </div>
        </div>
      </el-header>
      <el-main class="main-content">
        <router-view v-slot="{ Component }">
          <transition name="page" mode="out-in">
            <component :is="Component" />
          </transition>
        </router-view>
      </el-main>
    </el-container>
  </el-container>
</template>

<style scoped>
.layout { height: 100vh; overflow: hidden; }

/* ═══ 侧边栏 ═══ */
.sidebar {
  background: #191924;
  display: flex;
  flex-direction: column;
  border-right: 1px solid rgba(255, 255, 255, 0.04);
  overflow: hidden;
}

/* ─── Logo ─── */
.sidebar-logo {
  padding: 24px 20px;
  display: flex;
  align-items: center;
  gap: 12px;
  border-bottom: 1px solid rgba(255, 255, 255, 0.05);
}
.logo-mark {
  width: 36px;
  height: 36px;
  border-radius: var(--radius-sm);
  background: linear-gradient(135deg, var(--primary) 0%, var(--primary-dark) 100%);
  display: flex;
  align-items: center;
  justify-content: center;
  color: #fff;
  font-family: var(--font-serif);
  font-size: 16px;
  font-weight: 600;
  flex-shrink: 0;
}
.logo-title {
  font-family: var(--font-serif);
  font-size: 15px;
  font-weight: 600;
  color: var(--text-on-dark);
  letter-spacing: 0.5px;
}

/* ─── 导航 ─── */
.sidebar-nav {
  flex: 1;
  padding: 16px 10px;
  overflow-y: auto;
}
.nav-item {
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 10px 12px;
  margin-bottom: 1px;
  border-radius: var(--radius-sm);
  color: var(--text-on-dark-muted);
  text-decoration: none;
  transition: var(--transition);
  font-size: 13.5px;
  font-weight: 400;
}
.nav-item:hover {
  color: var(--text-on-dark);
  background: rgba(255, 255, 255, 0.04);
}
.nav-item.active {
  color: var(--text-on-dark);
  background: rgba(176, 125, 88, 0.1);
  font-weight: 500;
}
.nav-icon { font-size: 17px; flex-shrink: 0; }
.nav-label { line-height: 1.3; }

/* 分隔线 */
.nav-divider {
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 14px 12px 8px;
}
.divider-line {
  flex: 1;
  height: 1px;
  background: rgba(255, 255, 255, 0.06);
}
.divider-text {
  font-size: 10px;
  color: rgba(255, 255, 255, 0.18);
  font-weight: 500;
  letter-spacing: 1.5px;
  text-transform: uppercase;
}

/* ─── 用户卡片 ─── */
.sidebar-footer {
  padding: 14px;
  border-top: 1px solid rgba(255, 255, 255, 0.05);
}
.user-card {
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 10px 11px;
  background: rgba(255, 255, 255, 0.03);
  border-radius: var(--radius-sm);
  border: 1px solid rgba(255, 255, 255, 0.04);
}
.user-avatar {
  width: 32px;
  height: 32px;
  border-radius: var(--radius-sm);
  background: linear-gradient(135deg, var(--primary), var(--primary-dark));
  display: flex;
  align-items: center;
  justify-content: center;
  color: #fff;
  font-weight: 600;
  font-size: 13px;
  font-family: var(--font-serif);
  flex-shrink: 0;
}
.user-info { flex: 1; }
.user-name { color: var(--text-on-dark); font-size: 13px; font-weight: 500; }
.user-role { color: var(--text-on-dark-muted); font-size: 11px; margin-top: 1px; }
.logout-btn {
  color: rgba(255, 255, 255, 0.2);
  padding: 5px;
  border-radius: 4px;
  transition: var(--transition);
  display: flex;
  align-items: center;
  justify-content: center;
}
.logout-btn:hover {
  color: var(--color-danger);
  background: rgba(207, 34, 46, 0.1);
}

/* ═══ 主内容区 ═══ */
.main-container {
  flex-direction: column;
  background: var(--bg-page);
  overflow: hidden;
}
.main-header {
  background: rgba(255, 255, 255, 0.72);
  backdrop-filter: blur(16px);
  -webkit-backdrop-filter: blur(16px);
  border-bottom: 1px solid var(--border);
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 0 28px;
  height: 56px !important;
}
.header-left {
  display: flex;
  align-items: center;
  gap: 12px;
}
.page-title {
  font-family: var(--font-serif);
  font-size: 16px;
  font-weight: 600;
  color: var(--text-primary);
  letter-spacing: 0.3px;
}
.header-badge {
  display: flex;
  align-items: center;
  gap: 6px;
  padding: 4px 10px;
  background: rgba(45, 164, 78, 0.06);
  border: 1px solid rgba(45, 164, 78, 0.1);
  border-radius: 20px;
  font-size: 11px;
  color: var(--color-success);
  font-weight: 500;
}
.badge-dot {
  width: 5px;
  height: 5px;
  border-radius: 50%;
  background: var(--color-success);
  animation: pulse 2.5s ease-in-out infinite;
}
.badge-text { letter-spacing: 0.2px; }
@keyframes pulse {
  0%, 100% { opacity: 1; }
  50% { opacity: 0.4; }
}

.main-content {
  padding: 24px 28px;
  overflow-y: auto;
  background: var(--bg-page);
}

/* ─── 页面切换动画 ─── */
.page-enter-active { transition: opacity 0.2s ease; }
.page-leave-active { transition: opacity 0.15s ease; }
.page-enter-from { opacity: 0; }
.page-leave-to { opacity: 0; }

/* ─── 移动端菜单按钮 ─── */
.mobile-menu-btn {
  display: none;
  color: var(--text-secondary);
  padding: 4px;
  border-radius: 4px;
}

/* ─── 移动端遮罩 ─── */
.mobile-overlay {
  display: none;
  position: fixed;
  inset: 0;
  background: rgba(0, 0, 0, 0.4);
  z-index: 99;
  backdrop-filter: blur(2px);
}

/* ═══ 响应式 ═══ */
@media (max-width: 768px) {
  .sidebar {
    position: fixed;
    left: -240px;
    top: 0;
    bottom: 0;
    z-index: 100;
    transition: left 0.25s ease;
  }
  .sidebar.open { left: 0; }
  .mobile-overlay { display: block; }
  .mobile-menu-btn { display: flex; }
  .main-content { padding: 16px; }
  .main-header { padding: 0 16px; }
}
</style>

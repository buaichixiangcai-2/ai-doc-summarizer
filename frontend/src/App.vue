<script setup>
</script>

<template>
  <router-view />
</template>

<style>
/* ═══════════════════════════════════════════════
   「书院 Academe」设计系统 v2 — 精致克制
   ═══════════════════════════════════════════════ */

:root {
  /* 主色：沉铜 — 比 v1 降低饱和度，沉稳不浮躁 */
  --primary: #b07d58;
  --primary-light: #c9a07a;
  --primary-dark: #8c6344;
  --primary-bg: rgba(176, 125, 88, 0.06);

  /* 状态色 — 干净利落 */
  --color-success: #2da44e;
  --color-warning: #bf8700;
  --color-danger: #cf222e;
  --color-info: #57606a;

  /* 中性色 — 暖纸感，去黄 */
  --bg-page: #f6f3ee;
  --bg-card: #ffffff;
  --bg-muted: #efeae3;
  --bg-code: #f2ede6;

  /* 文字色 — 3 级层次 */
  --text-primary: #1c1c1e;
  --text-secondary: #6e6e73;
  --text-muted: #aeaeb2;
  --text-on-dark: rgba(255, 255, 255, 0.92);
  --text-on-dark-muted: rgba(255, 255, 255, 0.38);

  /* 边框 */
  --border: rgba(0, 0, 0, 0.07);
  --border-strong: rgba(0, 0, 0, 0.12);

  /* 阴影 — 3 级 */
  --shadow-sm: 0 1px 2px rgba(0, 0, 0, 0.04);
  --shadow-md: 0 2px 8px rgba(0, 0, 0, 0.06);
  --shadow-lg: 0 8px 24px rgba(0, 0, 0, 0.08);

  /* 圆角 — 3 级 */
  --radius-sm: 6px;
  --radius-md: 8px;
  --radius-lg: 12px;

  /* 过渡 */
  --transition: all 0.2s ease;
  --transition-fast: all 0.1s ease;

  /* 字体 — Spectral（暖调衬线）+ 系统无衬线 + 等宽 */
  --font-serif: 'Spectral', 'Noto Serif SC', 'Songti SC', serif;
  --font-sans: -apple-system, BlinkMacSystemFont, 'PingFang SC', 'Hiragino Sans GB', 'Microsoft YaHei', sans-serif;
  --font-mono: 'JetBrains Mono', 'Menlo', monospace;
}

* { margin: 0; padding: 0; box-sizing: border-box; }

body {
  font-family: var(--font-sans);
  background: var(--bg-page);
  color: var(--text-primary);
  -webkit-font-smoothing: antialiased;
  -moz-osx-font-smoothing: grayscale;
}

/* ─── 纸质颗粒纹理 ─── */
body::before {
  content: '';
  position: fixed;
  inset: 0;
  z-index: 0;
  pointer-events: none;
  opacity: 0.018;
  background-image: url("data:image/svg+xml,%3Csvg viewBox='0 0 256 256' xmlns='http://www.w3.org/2000/svg'%3E%3Cfilter id='n'%3E%3CfeTurbulence type='fractalNoise' baseFrequency='0.85' numOctaves='4' stitchTiles='stitch'/%3E%3C/filter%3E%3Crect width='100%25' height='100%25' filter='url(%23n)'/%3E%3C/svg%3E");
  background-size: 200px 200px;
}

/* ═══════════════════════════════════════════════
   Element Plus 全局覆盖 — 精致风格
   ═══════════════════════════════════════════════ */

/* ─── 卡片 ─── */
.el-card {
  border: 1px solid var(--border) !important;
  border-radius: var(--radius-md) !important;
  box-shadow: none !important;
  background: var(--bg-card) !important;
  transition: var(--transition) !important;
}
.el-card:hover {
  border-color: var(--border-strong) !important;
}
.el-card__header {
  padding: 18px 24px !important;
  border-bottom: 1px solid var(--border) !important;
}

/* ─── 按钮 ─── */
.el-button--primary {
  background: var(--primary) !important;
  border: none !important;
  border-radius: var(--radius-sm) !important;
  font-weight: 500 !important;
  font-family: var(--font-sans) !important;
  transition: var(--transition) !important;
}
.el-button--primary:hover {
  background: var(--primary-dark) !important;
}
.el-button--primary:active {
  opacity: 0.9;
}

.el-button--default {
  border-color: var(--border-strong) !important;
  border-radius: var(--radius-sm) !important;
  color: var(--text-secondary) !important;
  font-weight: 500 !important;
  transition: var(--transition) !important;
}
.el-button--default:hover {
  border-color: var(--primary) !important;
  color: var(--primary) !important;
  background: var(--primary-bg) !important;
}

/* ─── 输入框 ─── */
.el-input__wrapper {
  border-radius: var(--radius-sm) !important;
  box-shadow: 0 0 0 1px var(--border-strong) !important;
  transition: var(--transition) !important;
  font-family: var(--font-sans) !important;
}
.el-input__wrapper:hover {
  box-shadow: 0 0 0 1px var(--primary-light) !important;
}
.el-input__wrapper.is-focus {
  box-shadow: 0 0 0 1.5px var(--primary) !important;
}
.el-textarea__inner {
  border-radius: var(--radius-sm) !important;
  font-family: var(--font-sans) !important;
}

/* ─── 选择器 ─── */
.el-select__wrapper {
  border-radius: var(--radius-sm) !important;
  font-family: var(--font-sans) !important;
}

/* ─── 分段控制器 ─── */
.el-segmented {
  --el-border-radius-base: var(--radius-sm) !important;
}
.el-segmented__item-selected {
  background: var(--primary) !important;
  color: #fff !important;
  font-weight: 500 !important;
}

/* ─── 表格 ─── */
.el-table {
  border-radius: var(--radius-md) !important;
  overflow: hidden;
  font-family: var(--font-sans) !important;
}
.el-table th.el-table__cell {
  background: var(--bg-muted) !important;
  font-weight: 500 !important;
  color: var(--text-secondary) !important;
  font-size: 11px !important;
  text-transform: uppercase !important;
  letter-spacing: 0.5px !important;
}
.el-table td.el-table__cell {
  border-bottom: 1px solid var(--border) !important;
  color: var(--text-primary) !important;
}
.el-table--striped .el-table__body tr.el-table__row--striped td.el-table__cell {
  background: var(--bg-muted) !important;
}

/* ─── 标签 ─── */
.el-tag {
  border-radius: var(--radius-sm) !important;
  font-weight: 500 !important;
  font-size: 11px !important;
  letter-spacing: 0.3px !important;
  border: none !important;
}
.el-tag--success {
  --el-tag-bg-color: rgba(45, 164, 78, 0.08) !important;
  --el-tag-text-color: #1a7f37 !important;
}
.el-tag--warning {
  --el-tag-bg-color: rgba(191, 135, 0, 0.08) !important;
  --el-tag-text-color: #9a6700 !important;
}
.el-tag--danger {
  --el-tag-bg-color: rgba(207, 34, 46, 0.08) !important;
  --el-tag-text-color: #a40e26 !important;
}
.el-tag--info {
  --el-tag-bg-color: rgba(87, 96, 106, 0.08) !important;
  --el-tag-text-color: #3d4348 !important;
}

/* ─── 弹窗 ─── */
.el-dialog {
  border-radius: var(--radius-lg) !important;
  overflow: hidden;
  box-shadow: var(--shadow-lg) !important;
}
.el-dialog__header {
  padding: 20px 24px 16px !important;
  border-bottom: 1px solid var(--border) !important;
}
.el-dialog__title {
  font-family: var(--font-serif) !important;
  font-weight: 600 !important;
  color: var(--text-primary) !important;
}
.el-dialog__body {
  padding: 24px !important;
}

/* ─── 分页 ─── */
.el-pagination {
  --el-pagination-button-bg-color: transparent;
  --el-pagination-hover-color: var(--primary) !important;
}

/* ─── 标签页 ─── */
.el-tabs__item {
  font-weight: 500 !important;
  color: var(--text-muted) !important;
  transition: var(--transition-fast) !important;
}
.el-tabs__item.is-active {
  color: var(--primary) !important;
  font-weight: 500 !important;
}
.el-tabs__active-bar {
  background: var(--primary) !important;
  height: 1.5px !important;
  border-radius: 1px !important;
}

/* ─── 表单 ─── */
.el-form-item__label {
  font-weight: 500 !important;
  color: var(--text-secondary) !important;
}

/* ─── 数字输入 ─── */
.el-input-number {
  width: 100% !important;
}

/* ─── 加载 ─── */
.el-loading-mask {
  background: rgba(246, 243, 238, 0.85) !important;
}

/* ─── 消息提示 ─── */
.el-message {
  border-radius: var(--radius-sm) !important;
  font-family: var(--font-sans) !important;
}

/* ─── 确认框 ─── */
.el-message-box {
  border-radius: var(--radius-md) !important;
  font-family: var(--font-sans) !important;
}
</style>

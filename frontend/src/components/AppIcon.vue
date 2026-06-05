<script>
/**
 * 自定义 SVG 图标组件 — 补充 Element Plus 未覆盖的图标
 * 所有图标：20×20 viewBox，stroke-width=1.5，与 EP 图标风格统一
 */
const PATHS = {
  brain: '<circle cx="10" cy="8" r="2.5"/><path d="M4.5 12.5c0-1 .5-2 1.5-2.5"/><path d="M15.5 12.5c0-1-.5-2-1.5-2.5"/><path d="M7 15c0-1 .8-2.2 2-2.8"/><path d="M13 15c0-1-.8-2.2-2-2.8"/><path d="M10 5V3"/><path d="M3 10c1.5 0 2.5-1 2.5-2.5S4.5 5 3 5"/><path d="M17 10c-1.5 0-2.5-1-2.5-2.5S15.5 5 17 5"/><path d="M10 18v-4"/><path d="M6 18h8"/>',
  zap: '<polygon points="13 2 3 14 12 14 11 22 21 10 12 10 13 2"/>',
  target: '<circle cx="10" cy="10" r="8"/><circle cx="10" cy="10" r="5"/><circle cx="10" cy="10" r="2"/>',
  activity: '<polyline points="2 10 5 10 7 4 10 16 13 8 15 10 18 10"/>',
  type: '<polyline points="4 7 4 4 16 4 16 7"/><line x1="9" y1="4" x2="9" y2="20"/><line x1="15" y1="4" x2="15" y2="20"/><line x1="6" y1="20" x2="12" y2="20"/>',
  star: '<polygon points="10 1 12.5 7 19 7.5 14 12 15.5 19 10 15.5 4.5 19 6 12 1 7.5 7.5 7 10 1"/>',
  inbox: '<polyline points="2 6 5 6 6 2 14 2 15 6 18 6"/><path d="M2 6l1.5 9a2 2 0 0 0 2 1.5h9a2 2 0 0 0 2-1.5L18 6"/><path d="M7 14h6"/>',
}

export default {
  name: 'AppIcon',
  props: {
    name: { type: String, required: true },
    size: { type: Number, default: 18 },
  },
}
</script>

<template>
  <svg
    :width="size"
    :height="size"
    viewBox="0 0 20 20"
    fill="none"
    stroke="currentColor"
    stroke-width="1.5"
    stroke-linecap="round"
    stroke-linejoin="round"
    v-html="PATHS[name]"
  />
</template>

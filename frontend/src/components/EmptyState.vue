<script setup>
import AppIcon from './AppIcon.vue'

defineProps({
  icon: { type: String, default: 'inbox' },
  title: { type: String, required: true },
  description: { type: String, default: '' },
})
</script>

<template>
  <div class="empty-state">
    <AppIcon :name="icon" :size="40" class="empty-icon" />
    <div class="empty-title">{{ title }}</div>
    <div v-if="description" class="empty-text">{{ description }}</div>
    <slot />
  </div>
</template>

<style scoped>
.empty-state {
  text-align: center;
  padding: 48px 0;
}
.empty-icon {
  color: var(--text-muted);
  margin-bottom: 12px;
  opacity: 0.35;
}
.empty-title {
  font-family: var(--font-serif);
  font-size: 15px;
  font-weight: 600;
  color: var(--text-secondary);
  margin-bottom: 5px;
}
.empty-text {
  color: var(--text-muted);
  font-size: 13px;
}
</style>

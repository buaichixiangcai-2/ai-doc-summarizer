/**
 * 跨页面共享的常量配置
 * 避免在 Documents/History/Summary 等页面重复定义
 */
import { ChatDotRound, List, DataAnalysis } from '@element-plus/icons-vue'

/** 文档/任务状态 */
export const statusConfig = {
  0: { label: '解析中', text: '处理中', type: 'warning' },
  1: { label: '就绪', text: '成功', type: 'success' },
  2: { label: '失败', text: '失败', type: 'danger' },
}

/** 摘要模式配置 */
export const modeConfig = {
  one_sentence: { label: '一句话', icon: ChatDotRound, type: 'ep', color: '#b07d58' },
  key_points: { label: '关键要点', icon: List, type: 'ep', color: '#2da44e' },
  structured: { label: '结构化', icon: DataAnalysis, type: 'ep', color: '#bf8700' },
  mindmap: { label: '思维导图', icon: 'brain', type: 'custom', color: '#57606a' },
}

/** 摘要模式选项（用于 Summary 页面的模式卡片） */
export const modeOptions = [
  { value: 'one_sentence', label: '一句话摘要', icon: ChatDotRound, type: 'ep', desc: '100~200字浓缩全文主旨' },
  { value: 'key_points', label: '关键要点', icon: List, type: 'ep', desc: '3~8条 bullet points' },
  { value: 'structured', label: '结构化摘要', icon: DataAnalysis, type: 'ep', desc: '标题/摘要/要点/结论' },
  { value: 'mindmap', label: '思维导图', icon: 'brain', type: 'custom', desc: '层级 JSON 数据' },
]

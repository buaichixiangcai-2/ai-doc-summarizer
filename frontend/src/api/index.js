import axios from 'axios'
import { ElMessage } from 'element-plus'

const api = axios.create({
  baseURL: '/api',
  timeout: 60000,
  headers: { 'Content-Type': 'application/json' },
})

// 请求拦截：注入 JWT Token
api.interceptors.request.use((config) => {
  const token = localStorage.getItem('token')
  if (token) {
    config.headers.Authorization = `Bearer ${token}`
  }
  return config
})

// 响应拦截：统一错误处理
api.interceptors.response.use(
  (response) => response.data,
  (error) => {
    const status = error.response?.status
    const message = error.response?.data?.detail || error.response?.data?.error?.message || '请求失败'
    if (status === 401) {
      // 清除 localStorage 后全页重载，Pinia store 会从 localStorage 重新初始化
      // 重载后 isLoggedIn 为 false，路由守卫会正确跳转到 /login
      localStorage.removeItem('token')
      localStorage.removeItem('user')
      window.location.href = '/login'
    } else if (status === 429) {
      ElMessage.error('请求频率超限，请稍后重试')
    } else {
      ElMessage.error(message)
    }
    return Promise.reject(error)
  }
)

// ── 认证 ──
export const authApi = {
  register: (data) => api.post('/auth/register', data),
  login: (data) => api.post('/auth/login', data),
  getMe: () => api.get('/auth/me'),
  changePassword: (data) => api.put('/auth/password', data),
}

// ── 文档 ──
export const docApi = {
  upload: (formData) => api.post('/documents/upload', formData, {
    headers: { 'Content-Type': 'multipart/form-data' },
  }),
  list: (params) => api.get('/documents', { params }),
  get: (id) => api.get(`/documents/${id}`),
  preview: (id) => api.get(`/documents/${id}/preview`),
  delete: (id) => api.delete(`/documents/${id}`),
}

// ── 摘要 ──
export const summaryApi = {
  generate: (data) => api.post('/summary/generate', data),
  tasks: (params) => api.get('/summary/tasks', { params }),
  task: (id) => api.get(`/summary/tasks/${id}`),
}

// ── API Key ──
export const apiKeyApi = {
  create: () => api.post('/v1/keys'),
  list: () => api.get('/v1/keys'),
  revoke: (id) => api.delete(`/v1/keys/${id}`),
}

// ── 管理后台 ──
export const adminApi = {
  users: (params) => api.get('/admin/users', { params }),
  updateUserStatus: (id, data) => api.put(`/admin/users/${id}/status`, data),
  templates: () => api.get('/admin/templates'),
  createTemplate: (data) => api.post('/admin/templates', data),
  updateTemplate: (id, data) => api.put(`/admin/templates/${id}`, data),
  deleteTemplate: (id) => api.delete(`/admin/templates/${id}`),
  modelConfig: () => api.get('/admin/model-config'),
  updateModelConfig: (data) => api.put('/admin/model-config', data),
  dashboardOverview: () => api.get('/admin/dashboard/overview'),
}

// ── SSE 流式摘要 ──
export function createSummarySSE(data, onDelta, onDone, onError) {
  const token = localStorage.getItem('token')
  const controller = new AbortController()

  fetch('/api/summary/generate', {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
      Authorization: `Bearer ${token}`,
    },
    body: JSON.stringify({ ...data, stream: true }),
    signal: controller.signal,
  })
    .then((response) => {
      if (!response.ok) {
        // 非 2xx 响应：尝试读取错误信息后回调 onError
        response.text().then((text) => {
          try {
            const err = JSON.parse(text)
            onError({ message: err.detail || err.message || `HTTP ${response.status}` })
          } catch {
            onError({ message: `请求失败：HTTP ${response.status}` })
          }
        }).catch(() => {
          onError({ message: `请求失败：HTTP ${response.status}` })
        })
        return
      }
      const reader = response.body.getReader()
      const decoder = new TextDecoder()
      let buffer = ''

      function read() {
        reader.read().then(({ done, value }) => {
          if (done) return
          buffer += decoder.decode(value, { stream: true })
          const lines = buffer.split('\n')
          buffer = lines.pop()

          let eventType = ''
          for (const line of lines) {
            if (line.startsWith('event:')) {
              eventType = line.slice(6).trim()
            } else if (line.startsWith('data:')) {
              try {
                const payload = JSON.parse(line.slice(5))
                if (eventType === 'delta') onDelta(payload.content)
                else if (eventType === 'done') onDone(payload)
                else if (eventType === 'error') onError(payload)
              } catch (e) { console.warn('SSE parse error:', e) }
            }
          }
          read()
        })
      }
      read()
    })
    .catch((err) => {
      if (err.name !== 'AbortError') onError({ message: err.message })
    })

  return controller
}

export default api

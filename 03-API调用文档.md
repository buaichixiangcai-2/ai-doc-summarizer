# AI 文档摘要生成器 - API 调用文档

| 项目名称 | AI 文档摘要生成器 |
| --- | --- |
| 文档版本 | V1.0 |
| 基础路径 | `http://localhost/api` |
| 协议 | HTTP/HTTPS |
| 数据格式 | JSON（`Content-Type: application/json`；文件上传使用 `multipart/form-data`） |
| 字符编码 | UTF-8 |

---

## 目录

1. [鉴权说明](#1-鉴权说明)
2. [通用约定](#2-通用约定)
3. [认证接口](#3-认证接口)
4. [文档管理接口](#4-文档管理接口)
5. [摘要生成接口](#5-摘要生成接口)
6. [API Key 管理接口](#6-api-key-管理接口)
7. [管理后台接口](#7-管理后台接口)
8. [错误码参考](#8-错误码参考)
9. [SDK 调用示例](#9-sdk-调用示例)

---

## 1. 鉴权说明

系统支持两种鉴权方式：

### 1.1 JWT Token（Web 端）

在请求头中携带：
```
Authorization: Bearer <your_jwt_token>
```

Token 有效期 24 小时，过期后需重新登录。

### 1.2 API Key + HMAC 签名（开发者 API）

在请求头中携带三个字段：

| Header | 说明 | 示例 |
| --- | --- | --- |
| `X-Access-Key` | 访问 Key（生成时返回） | `ak_a1b2c3d4e5f6` |
| `X-Timestamp` | Unix 时间戳（秒） | `1717401600` |
| `X-Signature` | HMAC-SHA256 签名 | `e3b0c44298fc1c14...` |

**签名算法：**
```python
import hmac, hashlib, time

timestamp = str(int(time.time()))
message = f"{access_key}{timestamp}"
signature = hmac.new(
    secret.encode("utf-8"),
    message.encode("utf-8"),
    hashlib.sha256
).hexdigest()
```

**校验规则：**
- timestamp 与服务器时间差 ≤ 300 秒（5 分钟），否则返回 `AUTH_004`。
- 签名不匹配返回 `AUTH_003`。

---

## 2. 通用约定

### 2.1 成功响应格式

```json
{
  "code": 200,
  "message": "success",
  "data": { ... }
}
```

### 2.2 错误响应格式

```json
{
  "error": {
    "code": "SUM_004",
    "message": "大模型服务暂时不可用，请稍后重试",
    "detail": "DashScope API returned 503"
  }
}
```

### 2.3 分页参数

| 参数 | 类型 | 默认值 | 说明 |
| --- | --- | --- | --- |
| `page` | int | 1 | 页码（从 1 开始） |
| `page_size` | int | 20 | 每页条数（最大 100） |

**分页响应：**
```json
{
  "code": 200,
  "message": "success",
  "data": {
    "items": [ ... ],
    "total": 100,
    "page": 1,
    "page_size": 20,
    "total_pages": 5
  }
}
```

---

## 3. 认证接口

### 3.1 用户注册

```
POST /api/auth/register
```

**请求体：**
```json
{
  "username": "zhangsan",
  "password": "Abc@12345"
}
```

| 字段 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `username` | string | ✅ | 用户名，3~64 字符，仅允许字母数字下划线 |
| `password` | string | ✅ | 密码，≥6 位 |

**成功响应 `201`：**
```json
{
  "code": 201,
  "message": "注册成功",
  "data": {
    "id": 1001,
    "username": "zhangsan",
    "created_at": "2026-06-03T14:30:00Z"
  }
}
```

**错误响应：**
| 状态码 | 场景 |
| --- | --- |
| 400 | 用户名或密码格式不合法 |
| 409 | 用户名已存在 |

---

### 3.2 用户登录

```
POST /api/auth/login
```

**请求体：**
```json
{
  "username": "zhangsan",
  "password": "Abc@12345"
}
```

**成功响应 `200`：**
```json
{
  "code": 200,
  "message": "登录成功",
  "data": {
    "access_token": "eyJhbGciOiJIUzI1NiIs...",
    "token_type": "bearer",
    "expires_in": 86400,
    "user": {
      "id": 1001,
      "username": "zhangsan",
      "role": "user"
    }
  }
}
```

**错误响应：**
| 状态码 | 场景 |
| --- | --- |
| 401 | 用户名或密码错误 |
| 403 | 账号已被禁用 |

---

### 3.3 获取当前用户信息

```
GET /api/auth/me
Authorization: Bearer <token>
```

**成功响应 `200`：**
```json
{
  "code": 200,
  "message": "success",
  "data": {
    "id": 1001,
    "username": "zhangsan",
    "email": null,
    "role": "user",
    "daily_quota": 1000,
    "created_at": "2026-06-03T14:30:00Z"
  }
}
```

---

### 3.4 修改密码

```
PUT /api/auth/password
Authorization: Bearer <token>
```

**请求体：**
```json
{
  "old_password": "Abc@12345",
  "new_password": "NewPass@67890"
}
```

**成功响应 `200`：**
```json
{
  "code": 200,
  "message": "密码修改成功"
}
```

---

## 4. 文档管理接口

### 4.1 上传文档

```
POST /api/documents/upload
Authorization: Bearer <token>
Content-Type: multipart/form-data
```

**表单字段：**

| 字段 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `file` | file | ✅ | 文件，支持 PDF / TXT / MD / DOCX，≤ 20 MB |

**成功响应 `201`：**
```json
{
  "code": 201,
  "message": "上传成功，正在解析",
  "data": {
    "id": 5001,
    "filename": "Q1业务复盘.pdf",
    "file_type": "pdf",
    "file_size": 2048576,
    "status": 0,
    "created_at": "2026-06-03T14:30:00Z"
  }
}
```

**错误响应：**
| 状态码 | 错误码 | 场景 |
| --- | --- | --- |
| 400 | DOC_001 | 不支持的文件格式 |
| 413 | DOC_002 | 文件超过 20MB |

---

### 4.2 文档列表

```
GET /api/documents?page=1&page_size=20
Authorization: Bearer <token>
```

**查询参数：**

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `page` | int | 否 | 页码，默认 1 |
| `page_size` | int | 否 | 每页条数，默认 20 |
| `status` | int | 否 | 筛选状态：0 解析中 / 1 就绪 / 2 失败 |
| `keyword` | string | 否 | 文件名模糊搜索 |

**成功响应 `200`：**
```json
{
  "code": 200,
  "message": "success",
  "data": {
    "items": [
      {
        "id": 5001,
        "filename": "Q1业务复盘.pdf",
        "file_type": "pdf",
        "file_size": 2048576,
        "page_count": 15,
        "char_count": 32000,
        "token_count": 12800,
        "status": 1,
        "created_at": "2026-06-03T14:30:00Z"
      },
      {
        "id": 5002,
        "filename": "产品规划.md",
        "file_type": "md",
        "file_size": 15360,
        "page_count": null,
        "char_count": 8500,
        "token_count": 3400,
        "status": 1,
        "created_at": "2026-06-03T15:00:00Z"
      }
    ],
    "total": 2,
    "page": 1,
    "page_size": 20,
    "total_pages": 1
  }
}
```

---

### 4.3 文档详情

```
GET /api/documents/{id}
Authorization: Bearer <token>
```

**成功响应 `200`：**
```json
{
  "code": 200,
  "message": "success",
  "data": {
    "id": 5001,
    "filename": "Q1业务复盘.pdf",
    "file_type": "pdf",
    "file_size": 2048576,
    "file_path": "uploads/1001/5001_Q1业务复盘.pdf",
    "page_count": 15,
    "char_count": 32000,
    "token_count": 12800,
    "status": 1,
    "error_msg": null,
    "created_at": "2026-06-03T14:30:00Z"
  }
}
```

**错误响应：**
| 状态码 | 错误码 | 场景 |
| --- | --- | --- |
| 404 | DOC_003 | 文档不存在或无权访问 |

---

### 4.4 文档预览

```
GET /api/documents/{id}/preview
Authorization: Bearer <token>
```

**成功响应 `200`：**
```json
{
  "code": 200,
  "message": "success",
  "data": {
    "id": 5001,
    "filename": "Q1业务复盘.pdf",
    "preview": "2026年第一季度业务复盘报告\n\n一、核心指标回顾\n本季度总营收达到1.2亿元，同比增长15%......",
    "char_count": 32000,
    "preview_length": 2000
  }
}
```

---

### 4.5 删除文档

```
DELETE /api/documents/{id}
Authorization: Bearer <token>
```

**成功响应 `200`：**
```json
{
  "code": 200,
  "message": "文档已删除"
}
```

> 注意：删除文档会级联删除关联的摘要任务结果和物理文件。

**错误响应：**
| 状态码 | 错误码 | 场景 |
| --- | --- | --- |
| 404 | DOC_003 | 文档不存在或无权访问 |

---

## 5. 摘要生成接口

### 5.1 生成摘要（Web 端，SSE 流式）

```
POST /api/summary/generate
Authorization: Bearer <token>
Content-Type: application/json
Accept: text/event-stream
```

**请求体：**
```json
{
  "document_id": 5001,
  "mode": "structured",
  "length": "medium",
  "style": "formal",
  "audience": "exec",
  "focus_topics": ["核心指标", "成本"],
  "language": "zh",
  "stream": true,
  "template_id": null
}
```

| 字段 | 类型 | 必填 | 默认值 | 说明 |
| --- | --- | --- | --- | --- |
| `document_id` | int | ✅ | — | 文档 ID，文档状态必须为 1（就绪） |
| `mode` | string | ✅ | — | 摘要模式：`one_sentence` / `key_points` / `structured` / `mindmap` |
| `length` | string | 否 | `"medium"` | 长度：`short`（≤200字）/ `medium`（~500字）/ `long`（1000~2000字） |
| `style` | string | 否 | `"formal"` | 风格：`formal` / `casual` / `academic` / `marketing` |
| `audience` | string | 否 | `"general"` | 目标读者：`general` / `exec` / `tech` / `customer` |
| `focus_topics` | string[] | 否 | `null` | 聚焦关键词，最多 3 个 |
| `language` | string | 否 | `"zh"` | 输出语言：`zh` / `en` |
| `stream` | bool | 否 | `true` | 是否流式输出 |
| `template_id` | int | 否 | `null` | 使用指定模板，为空则使用内置模板 |

**SSE 响应（`stream=true`）：**

```
event: start
data: {"task_id":10001,"document_id":5001,"mode":"structured"}

event: delta
data: {"content":"{\"title\": \""}

event: delta
data: {"content":"2026 Q1 业务复盘报告\", "}

event: delta
data: {"content":"\"summary\": \"本季度核心指标整体向好，营收同比增长15%，" }

event: delta
data: {"content":"但成本端压力加大，需关注人力与服务器开支优化。\""}

event: delta
data: {"content":", \"key_points\": [\"营收1.2亿，同比+15%\", "}

event: delta
data: {"content":"\"毛利率下降2%，主因服务器成本\", \"客户留存率提升至85%\"]"}

event: delta
data: {"content":", \"key_data\": [], \"conclusion\": \"建议加大成本管控力度\"}"}

event: done
data: {"task_id":10001,"usage":{"prompt_tokens":1230,"completion_tokens":480,"duration_ms":4521}}
```

**SSE 响应（`stream=false`）：**

返回标准 JSON，非 SSE：
```json
{
  "code": 200,
  "message": "success",
  "data": {
    "task_id": 10001,
    "document_id": 5001,
    "mode": "structured",
    "status": 1,
    "result": {
      "title": "2026 Q1 业务复盘报告",
      "summary": "本季度核心指标整体向好，营收同比增长15%，但成本端压力加大，需关注人力与服务器开支优化。",
      "key_points": [
        "营收1.2亿，同比+15%",
        "毛利率下降2%，主因服务器成本",
        "客户留存率提升至85%"
      ],
      "key_data": [],
      "conclusion": "建议加大成本管控力度"
    },
    "usage": {
      "prompt_tokens": 1230,
      "completion_tokens": 480,
      "duration_ms": 4521
    },
    "created_at": "2026-06-03T14:35:00Z"
  }
}
```

**错误响应：**
| 状态码 | 错误码 | 场景 |
| --- | --- | --- |
| 400 | SUM_001 | 无效的摘要模式 |
| 400 | SUM_002 | 参数组合不合法（如英文 + 中文模板） |
| 404 | DOC_003 | 文档不存在 |
| 422 | DOC_004 | 文档解析失败，无法生成摘要 |
| 429 | QUOTA_001 | 今日配额已耗尽 |
| 500 | SUM_005 | JSON Schema 校验失败（结构化模式） |
| 503 | SUM_004 | 大模型服务不可用 |

---

### 5.2 摘要任务列表

```
GET /api/summary/tasks?page=1&page_size=20
Authorization: Bearer <token>
```

**查询参数：**

| 参数 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `page` | int | 否 | 页码，默认 1 |
| `page_size` | int | 否 | 每页条数，默认 20 |
| `document_id` | int | 否 | 按文档 ID 筛选 |
| `mode` | string | 否 | 按摘要模式筛选 |
| `status` | int | 否 | 按状态筛选 |

**成功响应 `200`：**
```json
{
  "code": 200,
  "message": "success",
  "data": {
    "items": [
      {
        "id": 10001,
        "document_id": 5001,
        "document_filename": "Q1业务复盘.pdf",
        "mode": "structured",
        "length": "medium",
        "style": "formal",
        "audience": "exec",
        "status": 1,
        "prompt_tokens": 1230,
        "completion_tokens": 480,
        "duration_ms": 4521,
        "created_at": "2026-06-03T14:35:00Z"
      }
    ],
    "total": 1,
    "page": 1,
    "page_size": 20,
    "total_pages": 1
  }
}
```

---

### 5.3 摘要任务详情

```
GET /api/summary/tasks/{id}
Authorization: Bearer <token>
```

**成功响应 `200`：**
```json
{
  "code": 200,
  "message": "success",
  "data": {
    "id": 10001,
    "user_id": 1001,
    "document_id": 5001,
    "document_filename": "Q1业务复盘.pdf",
    "mode": "structured",
    "length": "medium",
    "style": "formal",
    "audience": "exec",
    "focus_topics": ["核心指标", "成本"],
    "language": "zh",
    "template_id": null,
    "status": 1,
    "result": {
      "title": "2026 Q1 业务复盘报告",
      "summary": "...",
      "key_points": ["...", "..."],
      "key_data": [],
      "conclusion": "..."
    },
    "prompt_tokens": 1230,
    "completion_tokens": 480,
    "duration_ms": 4521,
    "channel": "web",
    "error_msg": null,
    "created_at": "2026-06-03T14:35:00Z"
  }
}
```

---

## 6. API Key 管理接口

### 6.1 创建 API Key

```
POST /api/v1/keys
Authorization: Bearer <token>
```

**成功响应 `201`：**
```json
{
  "code": 201,
  "message": "API Key 创建成功，请妥善保管，仅展示一次",
  "data": {
    "id": 3001,
    "access_key": "ak_a1b2c3d4e5f6g7h8",
    "secret": "sK9xLm2nPq4rT6uVw8yZ0aBcDeFgHiJk",
    "created_at": "2026-06-03T14:30:00Z"
  }
}
```

> ⚠️ **重要：** `secret` 字段仅在此时返回一次，后续无法查看，请立即保存。数据库内仅存储其 SHA-256 哈希。

---

### 6.2 API Key 列表

```
GET /api/v1/keys
Authorization: Bearer <token>
```

**成功响应 `200`：**
```json
{
  "code": 200,
  "message": "success",
  "data": [
    {
      "id": 3001,
      "access_key": "ak_a1b2c3d4e5f6g7h8",
      "status": 0,
      "last_used_at": "2026-06-03T15:30:00Z",
      "created_at": "2026-06-03T14:30:00Z"
    }
  ]
}
```

---

### 6.3 吊销 API Key

```
DELETE /api/v1/keys/{id}
Authorization: Bearer <token>
```

**成功响应 `200`：**
```json
{
  "code": 200,
  "message": "API Key 已吊销"
}
```

**错误响应：**
| 状态码 | 错误码 | 场景 |
| --- | --- | --- |
| 404 | AUTH_003 | API Key 不存在或无权访问 |

---

### 6.4 开发者 API - 生成摘要

```
POST /api/v1/summarize
X-Access-Key: ak_a1b2c3d4e5f6g7h8
X-Timestamp: 1717401600
X-Signature: e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855
Content-Type: application/json
```

**请求体（方式一：直接传原文）：**
```json
{
  "content": "2026年第一季度业务复盘报告\n\n一、核心指标回顾\n本季度总营收达到1.2亿元...",
  "mode": "key_points",
  "length": "short",
  "style": "formal",
  "language": "zh",
  "stream": false
}
```

**请求体（方式二：传文档 ID）：**
```json
{
  "document_id": 5001,
  "mode": "key_points",
  "length": "short",
  "language": "zh",
  "stream": false
}
```

| 字段 | 类型 | 必填 | 说明 |
| --- | --- | --- | --- |
| `content` | string | 二选一 | 直接传入文档原文（≤ 50,000 字符） |
| `document_id` | int | 二选一 | 传入已上传的文档 ID |
| `mode` | string | ✅ | 摘要模式 |
| `length` | string | 否 | 长度，默认 `medium` |
| `style` | string | 否 | 风格，默认 `formal` |
| `audience` | string | 否 | 目标读者，默认 `general` |
| `language` | string | 否 | 输出语言，默认 `zh` |
| `stream` | bool | 否 | 是否流式，默认 `false` |

**成功响应 `200`（`stream=false`）：**
```json
{
  "code": 200,
  "message": "success",
  "data": {
    "task_id": 10002,
    "mode": "key_points",
    "status": 1,
    "result": {
      "key_points": [
        "Q1 总营收 1.2 亿元，同比增长 15%",
        "毛利率 38%，同比下降 2 个百分点",
        "客户留存率提升至 85%，新客户获取成本下降 10%"
      ]
    },
    "usage": {
      "prompt_tokens": 850,
      "completion_tokens": 120,
      "duration_ms": 2300
    }
  }
}
```

**SSE 响应（`stream=true`）：**
```
event: start
data: {"task_id":10002,"mode":"key_points"}

event: delta
data: {"content":"- Q1 总营收 1.2 亿元，同比增长 15%\n"}

event: delta
data: {"content":"- 毛利率 38%，同比下降 2 个百分点\n"}

event: delta
data: {"content":"- 客户留存率提升至 85%，新客户获取成本下降 10%"}

event: done
data: {"task_id":10002,"usage":{"prompt_tokens":850,"completion_tokens":120,"duration_ms":2300}}
```

**错误响应：**
| 状态码 | 错误码 | 场景 |
| --- | --- | --- |
| 401 | AUTH_003 | API Key 无效或已吊销 |
| 403 | AUTH_004 | 时间戳过期（±5 分钟外） |
| 400 | SUM_001 | 无效的摘要模式 |
| 429 | QUOTA_001 | 今日配额已耗尽 |
| 429 | QUOTA_002 | 请求频率超限（10 QPS） |
| 503 | SUM_004 | 大模型服务不可用 |

---

## 7. 管理后台接口

> 所有管理接口需要 `role=admin` 权限。

### 7.1 用户管理

#### 7.1.1 用户列表

```
GET /api/admin/users?page=1&page_size=20
Authorization: Bearer <admin_token>
```

**成功响应 `200`：**
```json
{
  "code": 200,
  "message": "success",
  "data": {
    "items": [
      {
        "id": 1001,
        "username": "zhangsan",
        "email": "zhangsan@example.com",
        "role": "user",
        "daily_quota": 1000,
        "is_disabled": 0,
        "task_count": 25,
        "created_at": "2026-06-03T14:30:00Z"
      }
    ],
    "total": 1,
    "page": 1,
    "page_size": 20,
    "total_pages": 1
  }
}
```

#### 7.1.2 禁用/启用用户

```
PUT /api/admin/users/{id}/status
Authorization: Bearer <admin_token>
```

**请求体：**
```json
{
  "is_disabled": 1
}
```

---

### 7.2 模板管理

#### 7.2.1 模板列表

```
GET /api/admin/templates
Authorization: Bearer <admin_token>
```

**成功响应 `200`：**
```json
{
  "code": 200,
  "message": "success",
  "data": [
    {
      "id": 1,
      "name": "默认结构化摘要",
      "mode": "structured",
      "prompt_template": "你是一个专业的文档分析助手...",
      "description": "适用于通用业务文档",
      "is_builtin": 1,
      "created_at": "2026-06-03T10:00:00Z"
    }
  ]
}
```

#### 7.2.2 创建模板

```
POST /api/admin/templates
Authorization: Bearer <admin_token>
```

**请求体：**
```json
{
  "name": "会议纪要摘要",
  "mode": "structured",
  "prompt_template": "请以会议纪要格式分析以下文档，提取：\n1. 会议主题\n2. 参会人员\n3. 关键讨论点\n4. 决议事项\n5. 后续行动\n\n文档内容：\n{document_text}\n\n{language} {style}",
  "description": "专门针对会议纪要的结构化摘要模板"
}
```

#### 7.2.3 更新模板

```
PUT /api/admin/templates/{id}
Authorization: Bearer <admin_token>
```

#### 7.2.4 删除模板

```
DELETE /api/admin/templates/{id}
Authorization: Bearer <admin_token>
```

> 注意：系统内置模板（`is_builtin=1`）不可删除。

---

### 7.3 模型配置

#### 7.3.1 获取当前配置

```
GET /api/admin/model-config
Authorization: Bearer <admin_token>
```

**成功响应 `200`：**
```json
{
  "code": 200,
  "message": "success",
  "data": {
    "model_turbo": "qwen-turbo",
    "model_long": "qwen-long",
    "temperature": 0.3,
    "max_tokens": 4096,
    "map_reduce_threshold": 4000
  }
}
```

#### 7.3.2 更新配置

```
PUT /api/admin/model-config
Authorization: Bearer <admin_token>
```

**请求体：**
```json
{
  "temperature": 0.5,
  "max_tokens": 8192
}
```

---

### 7.4 调用大盘

#### 7.4.1 总览数据

```
GET /api/admin/dashboard/overview?start_date=2026-06-01&end_date=2026-06-03
Authorization: Bearer <admin_token>
```

**成功响应 `200`：**
```json
{
  "code": 200,
  "message": "success",
  "data": {
    "total_calls": 12580,
    "success_rate": 0.972,
    "avg_duration_ms": 3200,
    "total_prompt_tokens": 1580000,
    "total_completion_tokens": 420000,
    "active_users": 85,
    "new_users_today": 12
  }
}
```

#### 7.4.2 趋势数据

```
GET /api/admin/dashboard/trend?start_date=2026-06-01&end_date=2026-06-03&granularity=hour
Authorization: Bearer <admin_token>
```

**成功响应 `200`：**
```json
{
  "code": 200,
  "message": "success",
  "data": {
    "items": [
      {
        "time": "2026-06-03T14:00:00Z",
        "calls": 120,
        "success": 117,
        "failed": 3,
        "avg_duration_ms": 3100,
        "prompt_tokens": 185000,
        "completion_tokens": 52000
      }
    ]
  }
}
```

---

## 8. 错误码参考

| 错误码 | HTTP 状态 | 说明 |
| --- | --- | --- |
| `AUTH_001` | 401 | 未提供认证凭据 |
| `AUTH_002` | 401 | Token 过期或无效 |
| `AUTH_003` | 401 | API Key 无效或已吊销 |
| `AUTH_004` | 403 | 签名时间戳过期（±5 分钟） |
| `AUTH_005` | 403 | 无权限访问该资源（如普通用户访问管理接口） |
| `DOC_001` | 400 | 不支持的文件格式 |
| `DOC_002` | 413 | 文件大小超过 20MB |
| `DOC_003` | 404 | 文档不存在或无权访问 |
| `DOC_004` | 422 | 文档解析失败（加密/损坏/扫描件） |
| `SUM_001` | 400 | 无效的摘要模式 |
| `SUM_002` | 400 | 无效的参数组合 |
| `SUM_003` | 500 | 模型调用内部错误 |
| `SUM_004` | 503 | 大模型服务不可用 |
| `SUM_005` | 500 | JSON Schema 校验失败（结构化/思维导图模式） |
| `QUOTA_001` | 429 | 今日调用配额已耗尽 |
| `QUOTA_002` | 429 | 请求频率超限（限流） |
| `SYS_001` | 500 | 服务器内部错误 |
| `SYS_002` | 503 | 服务维护中 |

---

## 9. SDK 调用示例

### 9.1 Python 调用示例

```python
import hmac
import hashlib
import time
import requests

class DocSummarizer:
    def __init__(self, base_url: str, access_key: str, secret: str):
        self.base_url = base_url.rstrip("/")
        self.access_key = access_key
        self.secret = secret

    def _sign_headers(self) -> dict:
        timestamp = str(int(time.time()))
        message = f"{self.access_key}{timestamp}"
        signature = hmac.new(
            self.secret.encode(),
            message.encode(),
            hashlib.sha256
        ).hexdigest()
        return {
            "X-Access-Key": self.access_key,
            "X-Timestamp": timestamp,
            "X-Signature": signature,
            "Content-Type": "application/json"
        }

    def summarize(
        self,
        content: str = None,
        document_id: int = None,
        mode: str = "key_points",
        length: str = "medium",
        style: str = "formal",
        language: str = "zh",
        stream: bool = False
    ) -> dict:
        url = f"{self.base_url}/api/v1/summarize"
        body = {
            "mode": mode,
            "length": length,
            "style": style,
            "language": language,
            "stream": stream
        }
        if content:
            body["content"] = content
        if document_id:
            body["document_id"] = document_id

        headers = self._sign_headers()

        if stream:
            return self._stream_request(url, body, headers)
        else:
            resp = requests.post(url, json=body, headers=headers)
            resp.raise_for_status()
            return resp.json()

    def _stream_request(self, url, body, headers):
        import sseclient
        resp = requests.post(url, json=body, headers=headers, stream=True)
        resp.raise_for_status()
        client = sseclient.SSEClient(resp)
        full_content = ""
        for event in client.events():
            if event.event == "delta":
                data = __import__("json").loads(event.data)
                full_content += data["content"]
                print(data["content"], end="", flush=True)
            elif event.event == "done":
                data = __import__("json").loads(event.data)
                print("\n")
                print(f"Token usage: {data['usage']}")
                return {"content": full_content, "usage": data["usage"]}
            elif event.event == "error":
                data = __import__("json").loads(event.data)
                raise Exception(f"Error: {data}")


# 使用示例
if __name__ == "__main__":
    client = DocSummarizer(
        base_url="http://localhost",
        access_key="ak_a1b2c3d4e5f6g7h8",
        secret="sK9xLm2nPq4rT6uVw8yZ0aBcDeFgHiJk"
    )

    # 非流式调用
    result = client.summarize(
        content="2026年第一季度业务复盘报告...",
        mode="key_points",
        length="short",
        language="zh"
    )
    print(result)

    # 流式调用
    result = client.summarize(
        content="2026年第一季度业务复盘报告...",
        mode="structured",
        stream=True
    )
```

### 9.2 JavaScript 调用示例

```javascript
import crypto from "crypto";

class DocSummarizer {
  constructor(baseUrl, accessKey, secret) {
    this.baseUrl = baseUrl.replace(/\/$/, "");
    this.accessKey = accessKey;
    this.secret = secret;
  }

  _signHeaders() {
    const timestamp = Math.floor(Date.now() / 1000).toString();
    const message = `${this.accessKey}${timestamp}`;
    const signature = crypto
      .createHmac("sha256", this.secret)
      .update(message)
      .digest("hex");
    return {
      "X-Access-Key": this.accessKey,
      "X-Timestamp": timestamp,
      "X-Signature": signature,
      "Content-Type": "application/json",
    };
  }

  async summarize({
    content,
    documentId,
    mode = "key_points",
    length = "medium",
    style = "formal",
    language = "zh",
    stream = false,
  }) {
    const url = `${this.baseUrl}/api/v1/summarize`;
    const body = { mode, length, style, language, stream };
    if (content) body.content = content;
    if (documentId) body.document_id = documentId;

    const headers = this._signHeaders();

    if (stream) {
      return this._streamRequest(url, body, headers);
    }

    const resp = await fetch(url, {
      method: "POST",
      headers,
      body: JSON.stringify(body),
    });
    if (!resp.ok) throw new Error(`HTTP ${resp.status}`);
    return resp.json();
  }

  async _streamRequest(url, body, headers) {
    const resp = await fetch(url, {
      method: "POST",
      headers,
      body: JSON.stringify(body),
    });
    if (!resp.ok) throw new Error(`HTTP ${resp.status}`);

    const reader = resp.body.getReader();
    const decoder = new TextDecoder();
    let buffer = "";
    let fullContent = "";

    while (true) {
      const { done, value } = await reader.read();
      if (done) break;
      buffer += decoder.decode(value, { stream: true });
      const lines = buffer.split("\n");
      buffer = lines.pop();

      for (const line of lines) {
        if (line.startsWith("event:")) {
          var eventType = line.slice(6).trim();
        } else if (line.startsWith("data:")) {
          const data = JSON.parse(line.slice(5));
          if (eventType === "delta") {
            fullContent += data.content;
            process.stdout.write(data.content);
          } else if (eventType === "done") {
            console.log("\nUsage:", data.usage);
            return { content: fullContent, usage: data.usage };
          }
        }
      }
    }
  }
}

// 使用示例
const client = new DocSummarizer(
  "http://localhost",
  "ak_a1b2c3d4e5f6g7h8",
  "sK9xLm2nPq4rT6uVw8yZ0aBcDeFgHiJk"
);

// 非流式
const result = await client.summarize({
  content: "2026年第一季度业务复盘报告...",
  mode: "key_points",
  length: "short",
});
console.log(result);

// 流式
await client.summarize({
  content: "2026年第一季度业务复盘报告...",
  mode: "structured",
  stream: true,
});
```

---

## 附录：SSE 事件格式规范

### 事件类型

| event | 触发时机 | data 结构 |
| --- | --- | --- |
| `start` | 任务开始 | `{"task_id": int, "document_id": int, "mode": string}` |
| `delta` | 每个内容片段 | `{"content": string}` |
| `done` | 任务完成 | `{"task_id": int, "usage": {...}}` |
| `error` | 任务异常 | `{"code": string, "message": string}` |

### 客户端注意事项

1. 使用标准 `EventSource`（Web）或 `text/event-stream` 解析器。
2. `delta` 事件的 `content` 字段是纯文本片段，前端需自行拼接。
3. 对于 JSON 模式（structured / mindmap），`content` 是 JSON 字符串的片段，拼接后需 `JSON.parse()`。
4. 连接超时为 60 秒，超时后服务器发送 `error` 事件并关闭连接。
5. 建议客户端设置心跳检测，30 秒无数据则自动重连。

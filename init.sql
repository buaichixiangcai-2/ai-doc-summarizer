-- AI 文档摘要生成器 - 数据库初始化脚本

CREATE DATABASE IF NOT EXISTS ai_doc_summarizer DEFAULT CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE ai_doc_summarizer;
SET NAMES utf8mb4;

-- 用户表
CREATE TABLE IF NOT EXISTS users (
    id            BIGINT PRIMARY KEY AUTO_INCREMENT,
    username      VARCHAR(64)  NOT NULL UNIQUE,
    password_hash VARCHAR(255) NOT NULL,
    email         VARCHAR(128) DEFAULT NULL,
    role          VARCHAR(16)  NOT NULL DEFAULT 'user' COMMENT 'user / admin',
    daily_quota   INT          NOT NULL DEFAULT 1000,
    is_disabled   TINYINT      NOT NULL DEFAULT 0 COMMENT '0 启用 / 1 禁用',
    created_at    DATETIME     NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at    DATETIME     NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE INDEX idx_users_role ON users(role);

-- 摘要模板表（需在 summary_tasks 之前创建）
CREATE TABLE IF NOT EXISTS summary_templates (
    id              BIGINT PRIMARY KEY AUTO_INCREMENT,
    name            VARCHAR(128) NOT NULL,
    mode            VARCHAR(32)  NOT NULL COMMENT '模式',
    prompt_template TEXT         NOT NULL COMMENT 'Prompt 模板',
    description     VARCHAR(512) DEFAULT NULL,
    is_builtin      TINYINT      NOT NULL DEFAULT 0 COMMENT '0 自定义 / 1 系统内置',
    created_at      DATETIME     NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_at      DATETIME     NOT NULL DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE INDEX idx_templates_mode ON summary_templates(mode);

-- 文档表
CREATE TABLE IF NOT EXISTS documents (
    id          BIGINT PRIMARY KEY AUTO_INCREMENT,
    user_id     BIGINT       NOT NULL,
    filename    VARCHAR(255) NOT NULL,
    file_type   VARCHAR(16)  NOT NULL COMMENT 'pdf / txt / md / docx',
    file_size   BIGINT       NOT NULL COMMENT '字节数',
    file_path   VARCHAR(512) NOT NULL COMMENT '存储路径',
    page_count  INT          DEFAULT NULL COMMENT '页数',
    char_count  INT          NOT NULL DEFAULT 0 COMMENT '字数',
    token_count INT          NOT NULL DEFAULT 0 COMMENT '估算 Token 数',
    status      TINYINT      NOT NULL DEFAULT 0 COMMENT '0 解析中 / 1 就绪 / 2 失败',
    error_msg   VARCHAR(512) DEFAULT NULL,
    created_at  DATETIME     NOT NULL DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE INDEX idx_documents_user_id ON documents(user_id);
CREATE INDEX idx_documents_status  ON documents(status);

-- 摘要任务表
CREATE TABLE IF NOT EXISTS summary_tasks (
    id                 BIGINT PRIMARY KEY AUTO_INCREMENT,
    user_id            BIGINT       NOT NULL,
    document_id        BIGINT       NOT NULL,
    mode               VARCHAR(32)  NOT NULL,
    length             VARCHAR(16)  NOT NULL DEFAULT 'medium',
    style              VARCHAR(16)  NOT NULL DEFAULT 'formal',
    audience           VARCHAR(16)  NOT NULL DEFAULT 'general',
    focus_topics       JSON         DEFAULT NULL,
    language           VARCHAR(8)   NOT NULL DEFAULT 'zh',
    template_id        BIGINT       DEFAULT NULL,
    status             TINYINT      NOT NULL DEFAULT 0 COMMENT '0 处理中 / 1 成功 / 2 失败',
    result             LONGTEXT     DEFAULT NULL,
    prompt_tokens      INT          DEFAULT NULL,
    completion_tokens  INT          DEFAULT NULL,
    duration_ms        INT          DEFAULT NULL,
    error_msg          VARCHAR(512) DEFAULT NULL,
    channel            VARCHAR(16)  NOT NULL DEFAULT 'web',
    created_at         DATETIME     NOT NULL DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id),
    FOREIGN KEY (document_id) REFERENCES documents(id),
    FOREIGN KEY (template_id) REFERENCES summary_templates(id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE INDEX idx_tasks_user_id     ON summary_tasks(user_id);
CREATE INDEX idx_tasks_document_id ON summary_tasks(document_id);
CREATE INDEX idx_tasks_status      ON summary_tasks(status);
CREATE INDEX idx_tasks_created_at  ON summary_tasks(created_at);

-- API Key 表
CREATE TABLE IF NOT EXISTS api_keys (
    id           BIGINT PRIMARY KEY AUTO_INCREMENT,
    user_id      BIGINT       NOT NULL,
    access_key   VARCHAR(64)  NOT NULL UNIQUE,
    secret_hash  VARCHAR(255) NOT NULL,
    status       TINYINT      NOT NULL DEFAULT 0 COMMENT '0 启用 / 1 吊销',
    last_used_at DATETIME     DEFAULT NULL,
    created_at   DATETIME     NOT NULL DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE INDEX idx_api_keys_user_id ON api_keys(user_id);
CREATE INDEX idx_api_keys_status  ON api_keys(status);

-- 用量日志表
CREATE TABLE IF NOT EXISTS usage_logs (
    id                BIGINT PRIMARY KEY AUTO_INCREMENT,
    user_id           BIGINT      NOT NULL,
    api_key_id        BIGINT      DEFAULT NULL,
    task_id           BIGINT      DEFAULT NULL,
    channel           VARCHAR(16) NOT NULL,
    prompt_tokens     INT         DEFAULT 0,
    completion_tokens INT         DEFAULT 0,
    duration_ms       INT         DEFAULT 0,
    status            TINYINT     NOT NULL DEFAULT 0 COMMENT '0 成功 / 1 失败',
    created_at        DATETIME    NOT NULL DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id),
    FOREIGN KEY (api_key_id) REFERENCES api_keys(id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4;

CREATE INDEX idx_logs_user_id    ON usage_logs(user_id);
CREATE INDEX idx_logs_api_key_id ON usage_logs(api_key_id);
CREATE INDEX idx_logs_created_at ON usage_logs(created_at);

-- 插入默认管理员账号（密码: admin123）
INSERT INTO users (username, password_hash, role, daily_quota) VALUES
('admin', '$2b$12$0lPckb.RpV565/x9mIg.k.HvLJvzQsyYL4ED/psRmhY1rTF83o5Tm', 'admin', 10000)
ON DUPLICATE KEY UPDATE id=id;

-- 插入内置摘要模板
INSERT INTO summary_templates (name, mode, prompt_template, description, is_builtin) VALUES
('默认一句话摘要', 'one_sentence', '你是一个专业的文档分析助手。请用一句话（100~200字）概括以下文档的核心主旨。\n要求：{length}，{style}，{audience}，{focus_topics}，{language}\n文档内容：\n{document_text}', '默认一句话摘要模板', 1),
('默认关键要点', 'key_points', '你是一个专业的文档分析助手。请从以下文档中提取 3~8 个关键要点。\n要求：{length}，{style}，{audience}，{focus_topics}，{language}\n请严格以 JSON 格式输出：{{"key_points": [...]}}\n文档内容：\n{document_text}', '默认关键要点模板', 1),
('默认结构化摘要', 'structured', '你是一个专业的文档分析助手。请对以下文档生成结构化摘要。\n要求：{length}，{style}，{audience}，{focus_topics}，{language}\n请严格以 JSON 格式输出：{{"title":"","summary":"","key_points":[],"key_data":[],"conclusion":""}}\n文档内容：\n{document_text}', '默认结构化摘要模板', 1),
('默认思维导图', 'mindmap', '你是一个专业的文档分析助手。请将以下文档整理为思维导图结构。\n要求：{style}，{audience}，{focus_topics}，{language}\n请严格以 JSON 格式输出：{{"name":"","children":[...]}}\n文档内容：\n{document_text}', '默认思维导图模板', 1)
ON DUPLICATE KEY UPDATE id=id;

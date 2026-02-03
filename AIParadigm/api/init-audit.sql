-- 审计日志表
CREATE TABLE IF NOT EXISTS audit_logs (
    id BIGSERIAL PRIMARY KEY,
    request_id VARCHAR(64) NOT NULL,
    user_id INTEGER,
    api_key VARCHAR(64),
    model VARCHAR(64),
    endpoint VARCHAR(128),
    request_body TEXT,
    response_body TEXT,
    input_tokens INTEGER DEFAULT 0,
    output_tokens INTEGER DEFAULT 0,
    latency_ms INTEGER DEFAULT 0,
    status_code INTEGER,
    error_message TEXT,
    client_ip VARCHAR(64),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 索引
CREATE INDEX IF NOT EXISTS idx_audit_logs_created_at ON audit_logs(created_at);
CREATE INDEX IF NOT EXISTS idx_audit_logs_user_id ON audit_logs(user_id);
CREATE INDEX IF NOT EXISTS idx_audit_logs_api_key ON audit_logs(api_key);
CREATE INDEX IF NOT EXISTS idx_audit_logs_model ON audit_logs(model);

-- 自动清理 30 天前的数据（PostgreSQL 不支持事件，需要用 cron 或应用层处理）

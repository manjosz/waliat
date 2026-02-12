-- ============================================================
-- Agent Memory Database 初始化脚本
-- PostgreSQL 18.x + pgvector >= 0.8.0
-- CBS-Memory v3.1.0+ 标准
-- 生成日期: 2026-02-13
-- ============================================================

-- 启用 pgvector 扩展 (SQL-only 版本)
CREATE EXTENSION IF NOT EXISTS vector;

-- ============================================================
-- 1. 主记忆表 (agent_memories) - 使用 HASH 分区以支持高并发
-- ============================================================
CREATE TABLE IF NOT EXISTS agent_memories (
    id BIGSERIAL,
    agent_id VARCHAR(255) NOT NULL,
    memory_key VARCHAR(512) NOT NULL,
    memory_value JSONB NOT NULL,
    memory_type VARCHAR(50) NOT NULL DEFAULT 'semantic',
    version INTEGER NOT NULL DEFAULT 1,
    importance FLOAT NOT NULL DEFAULT 0.5 CHECK (importance >= 0 AND importance <= 1),
    tags TEXT[] DEFAULT '{}',
    -- 向量维度默认为 1536 (OpenAI text-embedding-3-small)
    -- 生产建议：根据实际模型调整（如 BGE/Llama 3 可能是 768 或 1024）
    embedding vector(1536) DEFAULT NULL,
    trigger_type VARCHAR(32),
    trigger_reason TEXT,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    last_modified TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    last_accessed TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    access_count INTEGER DEFAULT 0,

    PRIMARY KEY (id, agent_id),
    CONSTRAINT unique_agent_memory UNIQUE (agent_id, memory_key)
) PARTITION BY HASH (agent_id);

-- 创建 64 个 HASH 分区
DO $$
BEGIN
    FOR i IN 0..63 LOOP
        EXECUTE format('CREATE TABLE IF NOT EXISTS agent_memories_p%s PARTITION OF agent_memories FOR VALUES WITH (MODULUS 64, REMAINDER %s)', i, i);
    END LOOP;
END $$;

-- 创建索引
CREATE INDEX IF NOT EXISTS idx_agent_memories_agent_id
    ON agent_memories(agent_id);

CREATE INDEX IF NOT EXISTS idx_agent_memories_memory_type
    ON agent_memories(memory_type);

CREATE INDEX IF NOT EXISTS idx_agent_memories_importance
    ON agent_memories(importance DESC);

CREATE INDEX IF NOT EXISTS idx_agent_memories_last_accessed
    ON agent_memories(last_accessed DESC);

CREATE INDEX IF NOT EXISTS idx_agent_memories_created_at
    ON agent_memories(created_at DESC);

-- 复合索引：优化高频查询模式 agent_id + memory_type
CREATE INDEX IF NOT EXISTS idx_agent_memories_agent_type
    ON agent_memories(agent_id, memory_type);

-- 复合索引：优化高频查询模式 agent_id + importance
CREATE INDEX IF NOT EXISTS idx_agent_memories_agent_importance
    ON agent_memories(agent_id, importance DESC);

-- GIN 索引：支持 JSONB 查询
CREATE INDEX IF NOT EXISTS idx_agent_memories_value_gin
    ON agent_memories USING GIN (memory_value);

-- GIN 索引：支持标签数组查询
CREATE INDEX IF NOT EXISTS idx_agent_memories_tags_gin
    ON agent_memories USING GIN (tags);

-- HNSW 索引：高性能向量相似度搜索
-- 生产调优建议：
-- 1. 数据量 < 100万: 使用默认 m=16, ef_construction=64
-- 2. 数据量 > 100万: 增加 m (32-64) 和 ef_construction (128-256) 以平衡精度与构建速度
-- 3. 数据量 > 5000万: 建议安装 pgvectorscale (Timescale) 扩展以获得更高的 QPS
CREATE INDEX IF NOT EXISTS idx_agent_memories_embedding
    ON agent_memories USING hnsw (embedding vector_cosine_ops)
    WITH (m = 16, ef_construction = 64);

-- ============================================================
-- 2. 记忆历史表 (memory_history)
-- 用于审计和追踪记忆变更
-- ============================================================
CREATE TABLE IF NOT EXISTS memory_history (
    id SERIAL PRIMARY KEY,
    agent_id VARCHAR(255) NOT NULL,
    memory_key VARCHAR(255) NOT NULL,
    old_value JSONB,
    new_value JSONB,
    operation VARCHAR(20) NOT NULL CHECK (operation IN ('CREATE', 'UPDATE', 'DELETE')),
    changed_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    changed_by VARCHAR(255) DEFAULT current_user
);

CREATE INDEX IF NOT EXISTS idx_memory_history_agent_id
    ON memory_history(agent_id);

CREATE INDEX IF NOT EXISTS idx_memory_history_memory_key
    ON memory_history(memory_key);

CREATE INDEX IF NOT EXISTS idx_memory_history_changed_at
    ON memory_history(changed_at DESC);

CREATE INDEX IF NOT EXISTS idx_memory_history_operation
    ON memory_history(operation);

-- ============================================================
-- 3. 记忆会话表 (memory_sessions)
-- 用于管理工作记忆和会话状态
-- ============================================================
CREATE TABLE IF NOT EXISTS memory_sessions (
    id SERIAL PRIMARY KEY,
    agent_id VARCHAR(255) NOT NULL,
    session_id VARCHAR(255) NOT NULL,
    context JSONB DEFAULT '{}',
    parent_session_id VARCHAR(255),
    started_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    ended_at TIMESTAMP WITH TIME ZONE,
    is_active BOOLEAN DEFAULT TRUE,

    CONSTRAINT unique_agent_session UNIQUE (agent_id, session_id)
);

CREATE INDEX IF NOT EXISTS idx_memory_sessions_agent_id
    ON memory_sessions(agent_id);

CREATE INDEX IF NOT EXISTS idx_memory_sessions_session_id
    ON memory_sessions(session_id);

CREATE INDEX IF NOT EXISTS idx_memory_sessions_is_active
    ON memory_sessions(is_active) WHERE is_active = TRUE;

-- ============================================================
-- 4. 记忆关联表 (memory_links) - 图状关联能力
-- ============================================================
CREATE TABLE IF NOT EXISTS memory_links (
    id BIGSERIAL PRIMARY KEY,
    agent_id VARCHAR(255) NOT NULL,
    source_key VARCHAR(512) NOT NULL,
    target_key VARCHAR(512) NOT NULL,
    relation_type VARCHAR(50) NOT NULL DEFAULT 'related',
    weight FLOAT NOT NULL DEFAULT 1.0 CHECK (weight >= 0 AND weight <= 1),
    metadata JSONB DEFAULT '{}',
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,

    CONSTRAINT unique_memory_relation UNIQUE (agent_id, source_key, target_key)
);

CREATE INDEX IF NOT EXISTS idx_memory_links_source
    ON memory_links(agent_id, source_key);

CREATE INDEX IF NOT EXISTS idx_memory_links_target
    ON memory_links(agent_id, target_key);

CREATE INDEX IF NOT EXISTS idx_memory_links_relation
    ON memory_links(relation_type);

-- ============================================================
-- 4. 自动更新时间戳的函数和触发器
-- ============================================================
CREATE OR REPLACE FUNCTION update_last_modified()
RETURNS TRIGGER AS $$
BEGIN
    NEW.last_modified = CURRENT_TIMESTAMP;
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

DROP TRIGGER IF EXISTS trigger_update_last_modified ON agent_memories;
CREATE TRIGGER trigger_update_last_modified
    BEFORE UPDATE ON agent_memories
    FOR EACH ROW
    EXECUTE FUNCTION update_last_modified();

-- ============================================================
-- 5. 自动更新访问时间和计数的函数和触发器
-- ============================================================
CREATE OR REPLACE FUNCTION update_access_info()
RETURNS TRIGGER AS $$
BEGIN
    NEW.last_accessed = CURRENT_TIMESTAMP;
    NEW.access_count = COALESCE(OLD.access_count, 0) + 1;
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

DROP TRIGGER IF EXISTS trigger_update_access_info ON agent_memories;
CREATE TRIGGER trigger_update_access_info
    BEFORE UPDATE ON agent_memories
    FOR EACH ROW
    WHEN (OLD.memory_value IS DISTINCT FROM NEW.memory_value)
    EXECUTE FUNCTION update_access_info();

-- ============================================================
-- 6. 记录记忆历史变更的触发器 (支持版本化)
-- ============================================================
CREATE OR REPLACE FUNCTION log_memory_change()
RETURNS TRIGGER AS $$
BEGIN
    IF TG_OP = 'INSERT' THEN
        INSERT INTO memory_history (agent_id, memory_key, new_value, operation)
        VALUES (NEW.agent_id, NEW.memory_key, NEW.memory_value, 'CREATE');
        RETURN NEW;
    ELSIF TG_OP = 'UPDATE' THEN
        -- 增加版本号
        NEW.version = OLD.version + 1;
        
        -- 记录到历史表
        INSERT INTO memory_history (agent_id, memory_key, old_value, new_value, operation)
        VALUES (NEW.agent_id, NEW.memory_key, OLD.memory_value, NEW.memory_value, 'UPDATE');
        RETURN NEW;
    ELSIF TG_OP = 'DELETE' THEN
        INSERT INTO memory_history (agent_id, memory_key, old_value, operation)
        VALUES (OLD.agent_id, OLD.memory_key, OLD.memory_value, 'DELETE');
        RETURN OLD;
    END IF;
    RETURN NULL;
END;
$$ LANGUAGE plpgsql;

DROP TRIGGER IF EXISTS trigger_log_memory_change ON agent_memories;
CREATE TRIGGER trigger_log_memory_change
    AFTER INSERT OR UPDATE OR DELETE ON agent_memories
    FOR EACH ROW
    EXECUTE FUNCTION log_memory_change();

-- ============================================================
-- 7. 清理过期记忆的函数
-- ============================================================
CREATE OR REPLACE FUNCTION cleanup_expired_memories(
    p_agent_id VARCHAR,
    p_days INTEGER DEFAULT 30,
    p_importance_threshold FLOAT DEFAULT 0.3
)
RETURNS INTEGER AS $$
DECLARE
    deleted_count INTEGER;
BEGIN
    DELETE FROM agent_memories
    WHERE agent_id = p_agent_id
      AND last_accessed < CURRENT_TIMESTAMP - INTERVAL '1 day' * p_days
      AND importance < p_importance_threshold;

    GET DIAGNOSTICS deleted_count = ROW_COUNT;
    RETURN deleted_count;
END;
$$ LANGUAGE plpgsql;

-- ============================================================
-- 8. 获取记忆统计信息的函数
-- ============================================================
CREATE OR REPLACE FUNCTION get_memory_stats(p_agent_id VARCHAR)
RETURNS TABLE (
    total_memories BIGINT,
    memory_types JSONB,
    avg_importance FLOAT,
    oldest_memory TIMESTAMP WITH TIME ZONE,
    newest_memory TIMESTAMP WITH TIME ZONE,
    total_access_count BIGINT
) AS $$
BEGIN
    RETURN QUERY
    SELECT
        COUNT(*)::BIGINT as total_memories,
        COALESCE(
            jsonb_object_agg(memory_type, cnt),
            '{}'::jsonb
        ) as memory_types,
        COALESCE(AVG(importance), 0)::FLOAT as avg_importance,
        MIN(created_at) as oldest_memory,
        MAX(created_at) as newest_memory,
        COALESCE(SUM(access_count), 0)::BIGINT as total_access_count
    FROM (
        SELECT
            memory_type,
            COUNT(*) as cnt,
            importance,
            created_at,
            access_count
        FROM agent_memories
        WHERE agent_id = p_agent_id
        GROUP BY memory_type, importance, created_at, access_count
    ) sub;
END;
$$ LANGUAGE plpgsql;

-- ============================================================
-- 9. 搜索记忆的函数（基于标签和类型）
-- ============================================================
CREATE OR REPLACE FUNCTION search_memories(
    p_agent_id VARCHAR,
    p_tags TEXT[] DEFAULT NULL,
    p_memory_type VARCHAR DEFAULT NULL,
    p_limit INTEGER DEFAULT 10
)
RETURNS TABLE (
    id INTEGER,
    memory_key VARCHAR,
    memory_value JSONB,
    memory_type VARCHAR,
    importance FLOAT,
    tags TEXT[],
    created_at TIMESTAMP WITH TIME ZONE,
    last_accessed TIMESTAMP WITH TIME ZONE
) AS $$
BEGIN
    RETURN QUERY
    SELECT
        am.id,
        am.memory_key,
        am.memory_value,
        am.memory_type,
        am.importance,
        am.tags,
        am.created_at,
        am.last_accessed
    FROM agent_memories am
    WHERE am.agent_id = p_agent_id
      AND (p_tags IS NULL OR am.tags && p_tags)
      AND (p_memory_type IS NULL OR am.memory_type = p_memory_type)
    ORDER BY am.importance DESC, am.last_accessed DESC
    LIMIT p_limit;
END;
$$ LANGUAGE plpgsql;

-- ============================================================
-- 10. 真正使用向量检索的搜索函数
-- ============================================================
CREATE OR REPLACE FUNCTION search_similar_memories(
    p_agent_id VARCHAR,
    p_query_embedding vector(1536),
    p_limit INTEGER DEFAULT 5,
    p_min_similarity FLOAT DEFAULT 0.7
)
RETURNS TABLE (
    id BIGINT,
    memory_key VARCHAR,
    memory_value JSONB,
    similarity FLOAT
) AS $$
BEGIN
    RETURN QUERY
    SELECT
        am.id,
        am.memory_key,
        am.memory_value,
        (1 - (am.embedding <=> p_query_embedding))::FLOAT as similarity
    FROM agent_memories am
    WHERE am.agent_id = p_agent_id
      AND am.embedding IS NOT NULL
      AND (1 - (am.embedding <=> p_query_embedding)) >= p_min_similarity
    ORDER BY am.embedding <=> p_query_embedding
    LIMIT p_limit;
END;
$$ LANGUAGE plpgsql;

-- ============================================================
-- 11. 系统配置表
-- ============================================================
CREATE TABLE IF NOT EXISTS memory_system_config (
    config_key VARCHAR(255) PRIMARY KEY,
    config_value TEXT,
    description TEXT,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- 插入默认配置
INSERT INTO memory_system_config (config_key, config_value, description)
VALUES
    ('init_version', '3.1.0', '数据库初始化版本'),
    ('pgvector_version', '>= 0.8.0', 'pgvector 扩展版本'),
    ('pgvector_type', 'sql-only', 'pgvector 类型: sql-only 或 compiled'),
    ('postgresql_version', '18.x', 'PostgreSQL 版本'),
    ('max_memory_per_agent', '10000', '每个 Agent 的最大记忆条目数'),
    ('default_importance', '0.5', '默认重要性评分'),
    ('cleanup_interval_days', '30', '自动清理间隔（天）'),
    ('session_timeout_hours', '24', '会话超时时间（小时）')
ON CONFLICT (config_key) DO UPDATE
SET config_value = EXCLUDED.config_value,
    updated_at = CURRENT_TIMESTAMP;

-- ============================================================
-- 12. 创建视图
-- ============================================================

-- 活跃记忆视图（最近访问的）
CREATE OR REPLACE VIEW v_active_memories AS
SELECT
    agent_id,
    memory_key,
    memory_type,
    importance,
    access_count,
    last_accessed,
    EXTRACT(EPOCH FROM (CURRENT_TIMESTAMP - last_accessed)) / 3600 as hours_since_accessed
FROM agent_memories
WHERE last_accessed > CURRENT_TIMESTAMP - INTERVAL '7 days'
ORDER BY last_accessed DESC;

-- 记忆统计视图
CREATE OR REPLACE VIEW v_memory_statistics AS
SELECT
    agent_id,
    COUNT(*) as total_count,
    COUNT(*) FILTER (WHERE memory_type = 'procedural') as procedural_count,
    COUNT(*) FILTER (WHERE memory_type = 'semantic') as semantic_count,
    COUNT(*) FILTER (WHERE memory_type = 'episodic') as episodic_count,
    COUNT(*) FILTER (WHERE memory_type = 'working') as working_count,
    AVG(importance) as avg_importance,
    MAX(access_count) as max_access_count,
    SUM(access_count) as total_access_count
FROM agent_memories
GROUP BY agent_id;

-- ============================================================
-- 初始化完成
-- ============================================================
SELECT 'Agent Memory Database initialized successfully!' as status,
       'PostgreSQL 18.x + pgvector >= 0.8.0 (SQL-only)' as version,
       CURRENT_TIMESTAMP as init_time;

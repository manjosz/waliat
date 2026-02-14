-- Agent Memory Database Initialization Script
-- Database: wali-agents-memory

CREATE TABLE IF NOT EXISTS agent_memories (
    id BIGSERIAL PRIMARY KEY,
    agent_id VARCHAR(64) NOT NULL,
    memory_key VARCHAR(512) NOT NULL,
    memory_value JSONB NOT NULL,
    memory_type VARCHAR(32) NOT NULL DEFAULT 'semantic',
    importance FLOAT NOT NULL DEFAULT 0.5,
    tags TEXT[] DEFAULT '{}',
    embedding float8[] DEFAULT '{}',
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    updated_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    last_modified TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    expires_at TIMESTAMPTZ,
    access_count INTEGER NOT NULL DEFAULT 0,
    last_accessed_at TIMESTAMPTZ,
    trigger_type VARCHAR(32),
    trigger_reason TEXT,
    metadata JSONB DEFAULT '{}',
    session_id VARCHAR(255),
    is_pinned BOOLEAN DEFAULT FALSE,
    is_deleted BOOLEAN DEFAULT FALSE,
    is_archived BOOLEAN DEFAULT FALSE,
    archived_at TIMESTAMPTZ,
    version INTEGER DEFAULT 1,
    source VARCHAR(100),
    search_vector tsvector,
    CONSTRAINT uk_agent_memory_key UNIQUE (agent_id, memory_key)
);

CREATE INDEX IF NOT EXISTS idx_agent_memories_agent_id ON agent_memories(agent_id);
CREATE INDEX IF NOT EXISTS idx_agent_memories_type ON agent_memories(agent_id, memory_type);
CREATE INDEX IF NOT EXISTS idx_agent_memories_tags ON agent_memories USING GIN(tags);
CREATE INDEX IF NOT EXISTS idx_agent_memories_importance ON agent_memories(agent_id, importance DESC);
CREATE INDEX IF NOT EXISTS idx_agent_memories_expires ON agent_memories(expires_at) WHERE expires_at IS NOT NULL;
CREATE INDEX IF NOT EXISTS idx_agent_memories_session_id ON agent_memories(session_id);
CREATE INDEX IF NOT EXISTS idx_agent_memories_created_at ON agent_memories(created_at DESC);
CREATE INDEX IF NOT EXISTS idx_agent_memories_accessed_at ON agent_memories(last_accessed_at DESC);
CREATE INDEX IF NOT EXISTS idx_agent_memories_is_pinned ON agent_memories(is_pinned) WHERE is_pinned = TRUE;
CREATE INDEX IF NOT EXISTS idx_agent_memories_is_deleted ON agent_memories(is_deleted) WHERE is_deleted = FALSE;
CREATE INDEX IF NOT EXISTS idx_agent_memories_is_archived ON agent_memories(is_archived) WHERE is_archived = FALSE;

CREATE TABLE IF NOT EXISTS memory_history (
    id BIGSERIAL PRIMARY KEY,
    memory_id BIGINT NOT NULL,
    agent_id VARCHAR(64) NOT NULL,
    session_id VARCHAR(255),
    operation VARCHAR(20) NOT NULL CHECK (operation IN ('create', 'update', 'delete', 'read', 'search')),
    memory_key VARCHAR(512),
    old_value TEXT,
    new_value TEXT,
    metadata JSONB DEFAULT '{}',
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    CONSTRAINT fk_memory_id FOREIGN KEY (memory_id) REFERENCES agent_memories(id) ON DELETE CASCADE
);

CREATE INDEX IF NOT EXISTS idx_memory_history_memory_id ON memory_history(memory_id);
CREATE INDEX IF NOT EXISTS idx_memory_history_agent_id ON memory_history(agent_id);
CREATE INDEX IF NOT EXISTS idx_memory_history_session_id ON memory_history(session_id);
CREATE INDEX IF NOT EXISTS idx_memory_history_operation ON memory_history(operation);
CREATE INDEX IF NOT EXISTS idx_memory_history_created_at ON memory_history(created_at DESC);

CREATE OR REPLACE FUNCTION update_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = CURRENT_TIMESTAMP;
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;

DROP TRIGGER IF EXISTS update_agent_memories_updated_at ON agent_memories;
CREATE TRIGGER update_agent_memories_updated_at
    BEFORE UPDATE ON agent_memories
    FOR EACH ROW
    EXECUTE FUNCTION update_updated_at_column();

CREATE OR REPLACE FUNCTION l2_distance(arr1 float8[], arr2 float8[])
RETURNS float8 AS $$
DECLARE
    result float8 := 0;
    diff float8;
BEGIN
    FOR i IN 1..array_length(arr1, 1) LOOP
        diff := arr1[i] - arr2[i];
        result := result + diff * diff;
    END LOOP;
    RETURN sqrt(result);
END;
$$ LANGUAGE plpgsql IMMUTABLE;

CREATE OR REPLACE FUNCTION inner_product(arr1 float8[], arr2 float8[])
RETURNS float8 AS $$
DECLARE
    result float8 := 0;
BEGIN
    FOR i IN 1..array_length(arr1, 1) LOOP
        result := result + arr1[i] * arr2[i];
    END LOOP;
    RETURN result;
END;
$$ LANGUAGE plpgsql IMMUTABLE;

CREATE OR REPLACE FUNCTION cosine_distance(arr1 float8[], arr2 float8[])
RETURNS float8 AS $$
DECLARE
    dot_product float8;
    norm1 float8;
    norm2 float8;
BEGIN
    dot_product := inner_product(arr1, arr2);
    norm1 := sqrt(inner_product(arr1, arr1));
    norm2 := sqrt(inner_product(arr2, arr2));
    IF norm1 = 0 OR norm2 = 0 THEN
        RETURN 1;
    END IF;
    RETURN 1 - (dot_product / (norm1 * norm2));
END;
$$ LANGUAGE plpgsql IMMUTABLE;

CREATE TABLE IF NOT EXISTS memory_access_logs (
    id BIGSERIAL PRIMARY KEY,
    agent_id VARCHAR(64) NOT NULL,
    memory_key VARCHAR(512) NOT NULL,
    access_type VARCHAR(32) NOT NULL,
    access_time TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    trigger_type VARCHAR(32),
    trigger_reason TEXT,
    query_context JSONB,
    execution_time_ms FLOAT,
    session_id VARCHAR(255)
);

CREATE INDEX IF NOT EXISTS idx_memory_access_logs_agent_time ON memory_access_logs(agent_id, access_time DESC);
CREATE INDEX IF NOT EXISTS idx_memory_access_logs_session ON memory_access_logs(session_id);

CREATE TABLE IF NOT EXISTS memory_sessions (
    id SERIAL PRIMARY KEY,
    agent_id VARCHAR(64) NOT NULL,
    session_id VARCHAR(255) NOT NULL,
    context JSONB DEFAULT '{}',
    parent_session_id VARCHAR(255),
    started_at TIMESTAMPTZ DEFAULT NOW(),
    ended_at TIMESTAMPTZ,
    is_active BOOLEAN DEFAULT TRUE,
    metadata JSONB DEFAULT '{}',
    CONSTRAINT unique_agent_session UNIQUE (agent_id, session_id)
);

CREATE INDEX IF NOT EXISTS idx_memory_sessions_agent_id ON memory_sessions(agent_id);
CREATE INDEX IF NOT EXISTS idx_memory_sessions_active ON memory_sessions(is_active) WHERE is_active = TRUE;

CREATE TABLE IF NOT EXISTS memory_system_config (
    config_key VARCHAR(255) PRIMARY KEY,
    config_value TEXT,
    description TEXT,
    updated_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE TABLE IF NOT EXISTS agent_capabilities (
    agent_id VARCHAR(64) NOT NULL,
    capability_name VARCHAR(128) NOT NULL,
    proficiency_level FLOAT DEFAULT 0.5,
    usage_count INTEGER DEFAULT 0,
    success_rate FLOAT DEFAULT 0.0,
    last_used TIMESTAMPTZ,
    created_at TIMESTAMPTZ DEFAULT NOW(),
    updated_at TIMESTAMPTZ DEFAULT NOW(),
    CONSTRAINT unique_agent_capability UNIQUE (agent_id, capability_name)
);

CREATE INDEX IF NOT EXISTS idx_agent_capabilities_agent ON agent_capabilities(agent_id);
CREATE INDEX IF NOT EXISTS idx_agent_capabilities_name ON agent_capabilities(capability_name);

CREATE TABLE IF NOT EXISTS evolution_history (
    id SERIAL PRIMARY KEY,
    agent_id VARCHAR(64) NOT NULL,
    event_type VARCHAR(64) NOT NULL,
    event_data JSONB DEFAULT '{}',
    success BOOLEAN,
    created_at TIMESTAMPTZ DEFAULT NOW()
);

CREATE INDEX IF NOT EXISTS idx_evolution_history_agent ON evolution_history(agent_id);
CREATE INDEX IF NOT EXISTS idx_evolution_history_time ON evolution_history(created_at DESC);

CREATE TABLE IF NOT EXISTS evolution_insights (
    id SERIAL PRIMARY KEY,
    agent_id VARCHAR(64) NOT NULL,
    insight_type VARCHAR(32) NOT NULL,
    insight_content TEXT NOT NULL,
    confidence FLOAT DEFAULT 0.5,
    source_events INTEGER DEFAULT 1,
    created_at TIMESTAMPTZ DEFAULT NOW(),
    expires_at TIMESTAMPTZ
);

CREATE INDEX IF NOT EXISTS idx_evolution_insights_agent ON evolution_insights(agent_id, insight_type);

CREATE TABLE IF NOT EXISTS memory_links (
    id SERIAL PRIMARY KEY,
    agent_id VARCHAR(64) NOT NULL,
    source_key VARCHAR(512) NOT NULL,
    target_key VARCHAR(512) NOT NULL,
    relation_type VARCHAR(64) DEFAULT 'related',
    weight FLOAT DEFAULT 1.0,
    metadata JSONB DEFAULT '{}',
    created_at TIMESTAMPTZ DEFAULT NOW(),
    CONSTRAINT unique_memory_link UNIQUE (agent_id, source_key, target_key)
);

CREATE INDEX IF NOT EXISTS idx_memory_links_agent ON memory_links(agent_id);
CREATE INDEX IF NOT EXISTS idx_memory_links_source ON memory_links(source_key);
CREATE INDEX IF NOT EXISTS idx_memory_links_target ON memory_links(target_key);

GRANT ALL PRIVILEGES ON ALL TABLES IN SCHEMA public TO postgres;
GRANT ALL PRIVILEGES ON ALL SEQUENCES IN SCHEMA public TO postgres;
GRANT EXECUTE ON ALL FUNCTIONS IN SCHEMA public TO postgres;

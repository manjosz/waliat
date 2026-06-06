# Changelog

## v3.0.0

### 变更

- 改为单层会话记忆架构（仅 chats）
- 记忆目录位置统一为 `.waliat/memory/`
- 数据库仅保留 `chat_sessions` 表
- 新增 `summary` 字段（会话概述）
- 新增 `llm_name` 和 `llm_version` 字段
- 清理冗余脚本和文档

### 已删除文件

- `create_memory.py`
- `read_memory.py`
- `update_memory.py`
- `delete_memory.py`
- `search_memory.py`
- `experience_record.py`
- `auto_memory_manager.py`
- `context.schema.json`
- `long-term.schema.json`
# 使用示例

## 示例 1：创建新 Agent 的记忆体架构

**输入**：
```bash
python scripts/create_memory_structure.py --agent-name "My-Agent"
```

**预期输出**：
```
Created directory: .waliat/memory/chats
Created file: .waliat/memory/config.json
Created database: .waliat/memory/memory.sqlite
[OK] 记忆体架构创建成功
   路径: .waliat/memory
   Agent: My-Agent
```

## 示例 2：记录会话

**输入**：
```bash
python scripts/record_session.py '{"user_prompt":"hello","optimized_prompt":"...","llm_thinking":"...","agent_execution":"...","execution_result":"成功","agent_name":"MyAgent","summary":"测试会话","user_input_tokens":10,"llm_output_tokens":20,"execution_time_ms":100,"skills_used":["wl-skl-mem"],"llm_name":"gpt-4","llm_version":"1.0"}'
```

**预期输出**：
```
会话记录成功: .waliat/memory/chats/2026/06/06/session_20260606_120000.json
```

## 示例 3：查询会话

**输入**：
```bash
python scripts/query_sessions.py --date 2024-01-15
```

**预期输出**：
```json
[
  {
    "session_id": "session_20240115_143000",
    "date": "2024-01-15",
    "user_prompt": "用户输入",
    "summary": "会话概述",
    "execution_result": "成功",
    "agent_name": "MyAgent",
    "file_path": ".waliat/memory/chats/2024/01/15/session_20240115_143000.json"
  }
]
```

## 示例 4：验证记忆系统

**输入**：
```bash
python scripts/validate_memory.py
```

**预期输出**：
```
[OK] 记忆系统验证通过
```

## 示例 5：迁移旧记忆

**输入**：
```bash
python scripts/migrate_memory.py --source "MEMORY.md" --target "."
```

**预期输出**：
```
[OK] 迁移完成
```

## Constraints

1. **目录结构**：必须使用 `.waliat/memory/` 单层会话记忆架构
2. **文件格式**：记忆文件必须符合 [memory-schema.json](../../references/memory-schema.json) 规范
3. **版本管理**：记忆系统版本必须与 Agent 版本保持一致
4. **安全要求**：不得在记忆文件中存储敏感信息
5. **性能要求**：单个 JSON 文件大小不宜超过 50KB

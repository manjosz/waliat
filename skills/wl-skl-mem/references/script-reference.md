# 脚本参考文档 v3.0

## 脚本列表

| 脚本名 | 功能 | 示例命令 |
|--------|------|----------|
| `create_memory_structure.py` | 创建会话记忆架构 | `python scripts/create_memory_structure.py --agent-name MyAgent` |
| `record_session.py` | 记录会话 | `python scripts/record_session.py --file session.json` |
| `query_sessions.py` | 查询会话 | `python scripts/query_sessions.py --date 2024-01-15` |
| `validate_memory.py` | 验证记忆系统 | `python scripts/validate_memory.py` |
| `migrate_memory.py` | 迁移记忆 | `python scripts/migrate_memory.py --source old --target new` |
| `optimize_memory.py` | 优化记忆系统 | `python scripts/optimize_memory.py` |

## 详细说明

### create_memory_structure.py

创建会话记忆架构目录结构。

**参数：**
- `--agent-name`：Agent 名称（必填）
- `--path`：基础路径（可选）

**示例：**
```bash
python scripts/create_memory_structure.py --agent-name "project-高级架构师"
python scripts/create_memory_structure.py --agent-name "project-高级架构师" --path "custom/path/"
```

**输出结构：**
```
.waliat/
└── memory/
    ├── memory.sqlite
    ├── config.json
    └── chats/
```

### record_session.py

记录会话聊天记录到 chats 目录。

**参数：**
- `json_data`：JSON 格式的会话数据（直接传字符串）
- `--file`：JSON 文件路径

**示例：**
```bash
# 直接传 JSON 字符串
python scripts/record_session.py '{"user_prompt":"hello","optimized_prompt":"...","llm_thinking":"...","agent_execution":"...","execution_result":"成功","agent_name":"MyAgent","summary":"...","llm":"gpt-4","llm_version":"1.0"}'

# 从文件读取
python scripts/record_session.py --file session_data.json
```

**会话数据字段：**
| 字段 | 必填 | 说明 |
|------|------|------|
| user_prompt | ✅ | 用户原始输入 |
| optimized_prompt | ✅ | 优化后的 prompt |
| llm_thinking | ✅ | LLM 思考过程 |
| agent_execution | ✅ | Agent 执行过程 |
| execution_result | ✅ | 执行结果 |
| agent_name | ✅ | Agent 名称 |
| summary | ✅ | 会话概述 |

### query_sessions.py

查询会话记录。

**参数：**
- `--date`：按日期查询（格式：YYYY-MM-DD）
- `--agent`：按 Agent 名称查询
- `--result`：按执行结果查询（成功/失败）
- `--list-dates`：列出所有有记录的日期
- `--session-id`：按会话ID查询

**示例：**
```bash
python scripts/query_sessions.py --date 2024-01-15
python scripts/query_sessions.py --agent wl-agt-gaga --result 成功
python scripts/query_sessions.py --list-dates
python scripts/query_sessions.py --session-id session_20240115_143000
```

### validate_memory.py

验证记忆系统完整性。

**参数：**
- `--path`：基础路径（可选）

**示例：**
```bash
python scripts/validate_memory.py
python scripts/validate_memory.py --path "custom/path/"
```

**验证项：**
- chats 目录存在
- memory.sqlite 数据库存在
- chat_sessions 表存在
- 索引存在

### migrate_memory.py

迁移旧记忆系统到新架构。

**参数：**
- `--source`：源路径
- `--target`：目标路径

**示例：**
```bash
python scripts/migrate_memory.py --source "MEMORY.md" --target "."
```

### optimize_memory.py

优化记忆系统性能。

**参数：**
- `--path`：基础路径（可选）

**示例：**
```bash
python scripts/optimize_memory.py
```

---

**版本**: v3.0.0（单层会话记忆架构）  
**参考**: [specs.md](specs.md)
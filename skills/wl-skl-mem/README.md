# wl-skl-mem

会话记忆管理技能。

## 功能

- 创建会话记忆架构（`.waliat/memory/`）
- 记录会话聊天记录（按日期归档）
- 查询会话记录
- 验证记忆系统完整性
- 迁移旧记忆系统

## 目录结构

```
.waliat/
└── memory/
    ├── memory.sqlite      # SQLite 索引数据库
    ├── config.json        # 配置文件
    └── chats/             # 会话记录
        └── YYYY/MM/DD/session_{timestamp}.json
```

## 核心脚本

| 脚本 | 功能 |
|------|------|
| `create_memory_structure.py` | 创建记忆架构 |
| `record_session.py` | 记录会话 |
| `query_sessions.py` | 查询会话 |
| `validate_memory.py` | 验证完整性 |
| `migrate_memory.py` | 迁移记忆 |
| `optimize_memory.py` | 优化性能 |

## 会话记录字段

| 字段 | 说明 |
|------|------|
| date | 会话日期 |
| timestamp | 会话时间戳 |
| session_id | 会话唯一标识 |
| user_prompt | 用户输入 |
| optimized_prompt | 优化后的 prompt |
| llm_thinking | LLM 思考过程 |
| agent_execution | Agent 执行过程 |
| execution_result | 执行结果 |
| summary | 会话概述 |
| llm_name | LLM 模型名称 |
| llm_version | LLM 模型版本 |

## 用法

```bash
# 创建记忆架构
python scripts/create_memory_structure.py --agent-name "MyAgent"

# 记录会话
python scripts/record_session.py --file session.json

# 查询会话
python scripts/query_sessions.py --date 2024-01-15

# 验证记忆
python scripts/validate_memory.py
```

## 参考

- [规范文档](references/specs.md)
- [架构设计](references/memory-architecture.md)
- [脚本参考](references/script-reference.md)
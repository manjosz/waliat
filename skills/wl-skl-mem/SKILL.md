---
name: wl-skl-mem
description: "WHEN 用户说'创建记忆体'、'初始化记忆'、'建立记忆架构' OR '迁移记忆'、'导入旧记忆' OR '验证记忆'、'检查记忆完整性' OR '优化记忆'、'清理记忆' OR '记录经验'、'总结经验' OR '读取记忆'、'查询记忆'、'搜索记忆' OR '更新记忆'、'修改记忆' OR '删除记忆' OR '记录会话'、'查询会话' THEN 执行记忆体架构的创建、迁移、验证、优化、会话记录操作"
author: Project Architect
license: Apache-2.0
platforms: [windows, linux, macos]
compatibility: "Requires Python 3.6+"

metadata:
  version: "3.0.0"
  hermes:
    tags: [memory, agent, management, sessions, sqlite]
    category: infrastructure
    difficulty: medium
    requires_toolsets: [filesystem, terminal, sqlite]
    related_skills: []
---

# 记忆管理技能 (wl-skl-mem)

## When to Use
- 用户说"创建记忆体"、"初始化记忆"、"建立记忆架构"时
- 用户说"迁移记忆"、"导入旧记忆"、"验证记忆"、"检查记忆完整性"时
- 用户说"优化记忆"、"清理记忆"、"记录经验"、"总结经验"时
- 用户说"读取记忆"、"查询记忆"、"搜索记忆"、"更新记忆"、"修改记忆"、"删除记忆"时
- 用户说"记录会话"、"查询会话"时

不要用于：
- 编写业务代码或处理非记忆相关任务
- 搜索或管理记忆体之外的外部资源

## Overview
提供 Agent 会话记忆管理功能，包括会话记忆架构的创建、记录、查询、验证和优化。支持 SQLite 索引数据库用于高效查询。

## Step-by-Step Instructions
1. **创建记忆架构**：运行 `python scripts/create_memory_structure.py --agent-name <name>` 建立会话记忆架构
2. **验证记忆**：运行 `python scripts/validate_memory.py` 检查记忆完整性
3. **记录会话**：运行 `python scripts/record_session.py <json_data>` 直接传 JSON，或 `python scripts/record_session.py --file <json_file>` 从文件记录
4. **查询会话**：运行 `python scripts/query_sessions.py --date <date>` 查询会话
5. **迁移记忆**：运行 `python scripts/migrate_memory.py --source <src> --target <dst>` 迁移旧记忆
6. **优化记忆**：运行 `python scripts/optimize_memory.py` 优化记忆系统
7. **长期记忆沉淀**：运行 `python scripts/record_session.py` 记录后，从当次 Session 数据中提炼经验、教训、决策，分类沉淀为 spec、skill、knowledge 等形态，写入相应文档（`SOUL.md`、`SKILL.md`、`specs.md` 等），实现 Agent 自我进化

**重要：Agent 记忆目录结构规范**

记忆目录必须放在 `.waliat/memory/` 下：

```
{项目根目录}/
├── .waliat/                       # waliat 专用目录
│   └── memory/                    # 记忆目录
│       ├── memory.sqlite          # SQLite 索引数据库
│       ├── config.json            # 配置文件
│       └── chats/                 # 会话记忆（按日期归档）
│           └── YYYY/
│               └── MM/
│                   └── DD/
│                       └── session_{timestamp}.json
└── SOUL.md                        # Agent 定义文件
```

**会话记录目录结构**：
```
chats/
├── 2024/
│   ├── 01/
│   │   ├── 01/
│   │   │   └── session_20240101_103000.json
│   │   └── 15/
│   │       ├── session_20240115_090000.json
│   │       └── session_20240115_143000.json
│   └── 02/
│       └── 20/
│           └── session_20240220_160000.json
└── 2025/
    └── ...
```

**禁止行为**：
- ❌ 将记忆目录放在错误的位置（必须在 .waliat/memory/ 下）
- ❌ 省略 chats 目录
- ❌ 省略 memory.sqlite 数据库文件
- ❌ 手动修改记忆文件

## 会话记录字段规范

每个会话记录文件必须包含以下字段：

| 字段 | 类型 | 必填 | 说明 |
|------|------|------|------|
| date | 字符串 | ✅ | 会话日期（格式：YYYY-MM-DD） |
| timestamp | 字符串 | ✅ | 会话时间戳（格式：YYYY-MM-DD HH:MM:SS） |
| session_id | 字符串 | ✅ | 会话唯一标识 |
| user_prompt | 字符串 | ✅ | 用户原始输入的 prompt |
| optimized_prompt | 字符串 | ✅ | 经过优化/处理后的 prompt |
| llm_thinking | 字符串 | ✅ | LLM 的思考过程/推理链 |
| agent_execution | 字符串 | ✅ | Agent 的执行过程描述 |
| execution_result | 字符串 | ✅ | 执行结果（成功/失败） |
| error_summary | 字符串 | ⚠️ | 错误总结（仅当执行失败时必填） |
| summary | 字符串 | ✅ | 会话概述/摘要 |
| user_input_tokens | 数字 | ✅ | 用户输入的 token 数量 |
| llm_output_tokens | 数字 | ✅ | LLM 输出的 token 数量 |
| execution_time_ms | 数字 | ✅ | 执行耗时（毫秒） |
| agent_name | 字符串 | ✅ | 执行会话的 Agent 名称 |
| skills_used | 数组 | ✅ | 使用的 Skill 列表 |
| llm_name | 字符串 | ✅ | 使用的 LLM 模型名称 |
| llm_version | 字符串 | ✅ | 使用的 LLM 模型版本 |

## SQLite 数据库规范

数据库文件位置：`.waliat/memory/memory.sqlite`

**chat_sessions 表结构**：

| 字段名 | 类型 | 说明 |
|--------|------|------|
| id | INTEGER | 主键 |
| session_id | TEXT | 会话唯一标识 |
| date | TEXT | 会话日期 |
| timestamp | TEXT | 会话时间戳 |
| user_prompt | TEXT | 用户输入摘要 |
| summary | TEXT | 会话概述 |
| execution_result | TEXT | 执行结果 |
| agent_name | TEXT | Agent 名称 |
| file_path | TEXT | 会话文件路径 |

## Constraints & Boundaries
- **单层会话记忆架构**（仅 chats）——所有会话记录按日期归档存储
- **SQLite 索引数据库**——必须在 `.waliat/memory/` 目录创建 `memory.sqlite`，用于记录所有会话索引
- **所有文件使用 UTF-8 编码**——跨平台兼容，避免编码导致的乱码和解析错误
- **单文件不超过 50KB**——单文件过大会增加读写开销和检索延迟
- **禁止存储敏感信息**（API Key、密码、个人数据等）——记忆文件可能被共享到版本控制，敏感信息一旦提交几乎无法彻底清除
- **会话记忆默认永久保留**——完整记录所有会话交互，支持追溯分析

## Verification
- 操作返回码为 0（成功）
- 输出文件存在且格式正确
- 无错误信息输出
- 记忆目录结构完整（包含 chats 目录）
- `memory.sqlite` 数据库文件存在且表结构完整
- 会话记录包含所有必填字段
- SQLite 索引与文件系统同步

## Script Reference

| 脚本名 | 功能 |
|--------|------|
| `create_memory_structure.py` | 创建会话记忆架构 |
| `validate_memory.py` | 验证记忆完整性 |
| `record_session.py` | 记录会话聊天记录 |
| `query_sessions.py` | 查询会话记录 |
| `migrate_memory.py` | 迁移旧记忆系统 |
| `optimize_memory.py` | 优化记忆系统性能 |

详细脚本说明请参考 [脚本参考文档](references/script-reference.md)

## Resources
- [技能规范（唯一真理源）](references/specs.md)
- [架构设计](references/memory-architecture.md)
- [脚本参考文档](references/script-reference.md)
- [记忆 Schema](references/memory-schema.json)

## Follow-Up
- 根据验证结果确认任务完成
- 如需进一步操作，请提供更多信息
- 定期运行验证确保记忆系统健康
- 定期优化 SQLite 数据库性能
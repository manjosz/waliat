# 记忆体架构设计 v3.0

## 1. 设计理念

本工程 Agent 采用单层会话记忆架构，专注于会话记录的存储和检索。

## 2. 目录结构

### 2.1 记忆目录位置规范

所有项目的 Agent：
- 记忆目录必须放在 `.waliat/memory/` 下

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

### 2.2 会话记录目录结构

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

## 3. 会话记录规范

### 3.1 会话记录字段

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

> **多交互格式**：当同一 session_id 的多次交互记录到同一文件时，首次写入单条 JSON 对象 `{...}`，后续追加自动转换为数组格式 `[{...}, {...}, ...]`。查询时须兼容两种格式。

### 3.2 会话记录示例

```json
{
    "date": "2024-01-15",
    "timestamp": "2024-01-15 14:30:00",
    "session_id": "session_20240115_143000",
    "user_prompt": "帮我分析这段代码的性能问题",
    "optimized_prompt": "分析以下代码的性能瓶颈，提供优化建议：\n[代码内容]",
    "llm_thinking": "用户要求分析代码性能问题。我需要：1) 读取代码文件；2) 分析时间复杂度；3) 识别性能瓶颈；4) 提供优化建议。",
    "agent_execution": "1. 读取代码文件；2. 使用静态分析工具扫描；3. 分析循环复杂度；4. 识别嵌套循环问题；5. 生成优化报告",
    "execution_result": "成功",
    "error_summary": "",
    "summary": "成功分析了代码性能问题，发现了嵌套循环导致的性能瓶颈，并提供了优化建议",
    "user_input_tokens": 45,
    "llm_output_tokens": 512,
    "execution_time_ms": 2350,
    "agent_name": "wl-agt-gaga",
    "skills_used": ["wl-skl-codex-python", "wl-skl-mem"],
    "llm_name": "gpt-4",
    "llm_version": "1106-preview"
}
```

## 4. SQLite 数据库规范

### 4.1 数据库位置

- 文件名：`memory.sqlite`
- 位置：`.waliat/memory/` 目录下

### 4.2 表结构

**chat_sessions 表**

| 字段名 | 类型 | 约束 | 说明 |
|--------|------|------|------|
| id | INTEGER | PRIMARY KEY AUTOINCREMENT | 主键 |
| session_id | TEXT | NOT NULL UNIQUE | 会话唯一标识 |
| date | TEXT | NOT NULL | 会话日期 |
| timestamp | TEXT | NOT NULL | 会话时间戳 |
| user_prompt | TEXT | NOT NULL | 用户输入摘要 |
| summary | TEXT | | 会话概述 |
| execution_result | TEXT | NOT NULL | 执行结果 |
| agent_name | TEXT | NOT NULL | Agent 名称 |
| file_path | TEXT | NOT NULL | 会话文件路径 |

### 4.3 索引

| 索引名 | 字段 | 用途 |
|--------|------|------|
| idx_session_date | date | 按日期查询 |
| idx_session_result | execution_result | 按结果查询 |
| idx_session_agent | agent_name | 按 Agent 查询 |

## 5. 版本兼容性

| 版本 | 特性 | 兼容性 |
|------|------|--------|
| 1.0.0 | 基础记忆体架构 | 不兼容 |
| 2.0.0 | 三层记忆体架构 | 不兼容 |
| 3.0.0 | 单层会话记忆架构 | 向后兼容 |
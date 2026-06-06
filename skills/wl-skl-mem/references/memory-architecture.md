# 记忆体架构设计 v3.0

> 详细规范请参考 [specs.md §2](specs.md#2-记忆架构规范)（唯一真理源）。本文档仅作架构概览。

## 1. 设计理念

本工程 Agent 采用单层会话记忆架构，专注于会话记录的存储和检索。

## 2. 目录结构

```
.waliat/memory/
├── memory.sqlite     # SQLite 索引数据库
├── config.json       # 配置文件
└── chats/            # 会话记忆（按日期归档）
    └── YYYY/MM/DD/session_{timestamp}.json
```

## 3. 版本兼容性

| 版本 | 特性 | 兼容性 |
|------|------|--------|
| 1.0.0 | 基础记忆体架构 | 不兼容 |
| 2.0.0 | 三层记忆体架构 | 不兼容 |
| 3.0.0 | 单层会话记忆架构 | 向后兼容 |

## 4. 参考资料

- [specs.md](specs.md) — 完整规范（唯一真理源）
- [memory-schema.json](memory-schema.json) — 数据 Schema

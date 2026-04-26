---
name: memory-management
description: "WHEN 用户说'创建记忆体'、'初始化记忆'、'建立记忆架构' OR '迁移记忆'、'导入旧记忆' OR '验证记忆'、'检查记忆完整性' OR '优化记忆'、'清理记忆' OR '记录经验'、'总结经验'、'经验沉淀' OR '自动化记忆'、'自动管理记忆'、'记忆自动清理' OR '读取记忆'、'查询记忆'、'搜索记忆' OR '更新记忆'、'修改记忆' OR '删除记忆' OR 任务类型为 memory-management THEN 执行记忆体架构的创建、读取、更新、删除、检索、验证、优化、经验记录和自动化管理操作"
version: 3.0.0
author: LNS Architect
license: Apache-2.0
platforms: [windows, linux, macos]

metadata:
  hermes:
    tags: [memory, agent, management, crud, search]
    category: infrastructure
    difficulty: medium
    requires_toolsets: [filesystem, terminal]
    related_skills: []
---

# 记忆管理技能 (memory-management)

## When to Use
- 用户说"创建记忆体"、"初始化记忆"、"建立记忆架构"时
- 用户说"迁移记忆"、"导入旧记忆"时
- 用户说"验证记忆"、"检查记忆完整性"时
- 用户说"优化记忆"、"清理记忆"时
- 用户说"记录经验"、"总结经验"、"经验沉淀"时
- 用户说"自动化记忆"、"自动管理记忆"、"记忆自动清理"时
- 用户说"读取记忆"、"查询记忆"、"获取记忆"时
- 用户说"更新记忆"、"修改记忆"、"编辑记忆"时
- 用户说"删除记忆"、"移除记忆"时
- 用户说"搜索记忆"、"查找记忆"、"检索记忆"时
- 任务类型为 `memory-management` 时
- 触发关键词：`记忆体`、`记忆系统`、`长期记忆`、`短期记忆`、`上下文记忆`、`经验记录`、`总结经验`、`经验沉淀`、`自动化记忆`、`自动管理`、`读取记忆`、`查询记忆`、`更新记忆`、`删除记忆`、`搜索记忆`

## Overview
提供 Agent 记忆体管理功能，包括三层记忆架构的创建、CRUD 操作、全文检索、验证、优化、备份和经验记录。该技能确保 Agent 记忆系统的标准化、可维护性和性能优化。

## Capabilities

| 能力 | 描述 | 脚本 |
|------|------|------|
| **记忆体架构创建** | 自动创建符合标准的三层记忆体架构 | `create_memory_structure.py` |
| **记忆内容创建** | 创建新的记忆文档 | `create_memory.py` |
| **记忆内容读取** | 读取指定记忆文档内容 | `read_memory.py` |
| **记忆内容更新** | 更新指定记忆文档内容 | `update_memory.py` |
| **记忆内容删除** | 删除指定记忆文档 | `delete_memory.py` |
| **记忆全文检索** | 根据关键词搜索记忆内容 | `search_memory.py` |
| **记忆内容迁移** | 将旧的记忆系统迁移到新架构 | `migrate_memory.py` |
| **记忆系统验证** | 验证记忆系统的完整性和正确性 | `validate_memory.py` |
| **记忆系统优化** | 优化记忆系统性能 | `optimize_memory.py` |
| **经验记录管理** | 记录和管理 Agent 执行任务的经验教训 | `experience_record.py` |
| **自动化记忆管理** | 自动清理过期记忆、优化存储、备份和健康检查 | `auto_memory_manager.py` |

详细内容请参考 [references/operation-guide.md](references/operation-guide.md)
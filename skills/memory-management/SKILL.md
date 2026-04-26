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

## Overview
提供 Agent 记忆体管理功能，包括三层记忆架构的创建、CRUD 操作、全文检索、验证、优化、备份和经验记录。

## Capabilities

| 能力 | 描述 | 脚本 |
|------|------|------|
| **记忆体架构创建** | 创建标准三层记忆体架构 | `create_memory_structure.py` |
| **记忆内容操作** | 创建/读取/更新/删除记忆 | `create_memory.py` / `read_memory.py` / `update_memory.py` / `delete_memory.py` |
| **记忆检索** | 全文搜索记忆内容 | `search_memory.py` |
| **记忆迁移** | 迁移旧记忆系统到新架构 | `migrate_memory.py` |
| **系统验证** | 验证记忆系统完整性 | `validate_memory.py` |
| **系统优化** | 优化记忆系统性能 | `optimize_memory.py` |
| **经验记录** | 记录管理经验教训 | `experience_record.py` |
| **自动化管理** | 自动清理、备份、健康检查 | `auto_memory_manager.py` |

## Constraints
必须包含三层记忆目录（long-term、context、short-term）；所有文件使用 UTF-8 编码；单文件不超过 100KB；不得存储敏感信息；短期记忆保留 7 天，上下文记忆保留 30 天。

## Resources
`scripts/` - 自动化脚本；`references/` - 扩展文档（架构设计、最佳实践、Schema）；`assets/` - 静态资源和模板。

## Verification
创建成功：生成标准三层目录结构和索引文件；迁移成功：无数据丢失；验证成功：所有检查项通过；优化成功：性能提升且无文件损坏。
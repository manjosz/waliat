---
name: memory-management
description: "WHEN 用户说'创建记忆体'、'初始化记忆'、'建立记忆架构' OR '迁移记忆'、'导入旧记忆' OR '验证记忆'、'检查记忆完整性' OR '优化记忆'、'清理记忆' OR 任务类型为 memory-management THEN 执行记忆体架构的创建、迁移、验证和优化操作"
version: 2.0.0
author: LNS Architect
license: Apache-2.0
platforms: [windows, linux, macos]

metadata:
  hermes:
    tags: [memory, agent, management]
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
- 任务类型为 `memory-management` 时
- 触发关键词：`记忆体`、`记忆系统`、`长期记忆`、`短期记忆`、`上下文记忆`

## Overview
提供 Agent 记忆体管理功能，包括三层记忆架构的创建、管理和维护。该技能确保 Agent 记忆系统的标准化、可维护性和性能优化。

## Capabilities

| 能力 | 描述 | 脚本 |
|------|------|------|
| **记忆体架构创建** | 自动创建符合标准的三层记忆体架构 | `create_memory_structure.py` |
| **记忆内容迁移** | 将旧的记忆系统迁移到新架构 | `migrate_memory.py` |
| **记忆管理** | 提供记忆的读写、更新和维护功能 | 多个脚本协同 |
| **记忆系统验证** | 验证记忆系统的完整性和正确性 | `validate_memory.py` |
| **记忆系统优化** | 优化记忆系统性能 | `optimize_memory.py` |

## Step-by-Step Instructions

### 1. 创建记忆体架构
1. 执行创建脚本，指定 Agent 名称
2. 脚本会自动创建标准的三层记忆体目录结构
3. 生成必要的索引文件和子目录

### 2. 迁移记忆系统
1. 执行迁移脚本，指定源文件和目标目录
2. 脚本会解析旧的 MEMORY.md 文件
3. 将内容按类别迁移到新的三层架构中

### 3. 验证记忆系统
1. 执行验证脚本，指定记忆系统路径
2. 脚本会检查目录结构、文件格式和内容完整性
3. 生成验证报告

### 4. 优化记忆系统
1. 执行优化脚本，指定记忆系统路径
2. 脚本会清理空文件、优化文件结构
3. 提高记忆系统的读写性能

## Best Practices
1. **定期备份**：定期备份记忆系统，防止数据丢失
2. **及时更新**：及时更新记忆内容，确保信息的时效性
3. **规范管理**：遵循记忆管理规范，保持记忆系统的整洁
4. **性能优化**：定期优化记忆系统，提高读写性能
5. **版本控制**：使用 Git 等版本控制系统管理记忆文件的变更

## Examples

### 示例 1：创建新 Agent 的记忆体架构
**输入**：
```bash
python .walilns/skills/memory-management/scripts/create_memory_structure.py --agent-name "My-Agent"
```
**预期输出**：
```
Created directory: memory/long-term/vision
Created directory: memory/long-term/key_decisions
Created directory: memory/long-term/lessons_learned
Created directory: memory/context/current_task
Created directory: memory/context/related_agents
Created directory: memory/short-term/session_notes
Created directory: memory/short-term/pending
Created file: memory/long-term/persistent.json
Created file: memory/context/current.json
Created file: memory/short-term/session.json
```

### 示例 2：迁移旧记忆系统
**输入**：
```bash
python .walilns/skills/memory-management/scripts/migrate_memory.py --source "MEMORY.md" --target "memory/"
```
**预期输出**：
```
Migrating MEMORY.md to memory/...
Extracted vision content to memory/long-term/vision/README.md
Extracted key decisions to memory/long-term/key_decisions/README.md
Extracted lessons learned to memory/long-term/lessons_learned/README.md
Migration completed successfully!
```

## Constraints
1. **目录结构**：必须使用标准的三层记忆体架构
2. **文件格式**：记忆文件必须符合 JSON Schema 规范
3. **版本管理**：记忆系统版本必须与 Agent 版本保持一致
4. **安全要求**：不得在记忆文件中存储敏感信息
5. **性能要求**：单个 Markdown 文件大小不宜超过 100KB

## Script Reference

### 核心脚本
| 脚本名称 | 功能描述 | 命令 |
|---------|----------|------|
| `create_memory_structure.py` | 创建标准的三层记忆体架构 | `python scripts/create_memory_structure.py --agent-name "My-Agent"` |
| `migrate_memory.py` | 迁移旧记忆系统到新架构 | `python scripts/migrate_memory.py --source "MEMORY.md" --target "memory/"` |
| `validate_memory.py` | 验证记忆系统的完整性 | `python scripts/validate_memory.py --path "memory/"` |
| `optimize_memory.py` | 优化记忆系统性能 | `python scripts/optimize_memory.py --path "memory/"` |

## Resources (Skill Structure)

**Important directories and files:**

- `scripts/` - All automation scripts for memory management
- `references/` - Extended documentation:
  - `memory-architecture.md` - Detailed memory architecture design
  - `memory-best-practices.md` - Best practices and usage guidelines
  - `memory-schema.json` - Data structure schema
- `assets/` - Static resources and templates:
  - `templates/` - Memory schema templates

## Verification
如何判断 Skill 执行成功？

1. **创建操作**：成功生成标准的三层记忆体目录结构和索引文件
2. **迁移操作**：旧记忆内容成功迁移到新架构，无数据丢失
3. **验证操作**：验证报告显示所有检查项通过，无错误
4. **优化操作**：记忆系统性能得到提升，无文件损坏

## Related Resources
- [references/memory-architecture.md](references/memory-architecture.md) - 记忆体架构详细设计
- [references/memory-best-practices.md](references/memory-best-practices.md) - 记忆管理最佳实践
- [references/memory-schema.json](references/memory-schema.json) - 记忆体数据结构 Schema
- [JSON Schema 规范](https://json-schema.org/)
- [Markdown 语法指南](https://www.markdownguide.org/)
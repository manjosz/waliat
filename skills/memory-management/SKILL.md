---
name: memory-management
description: "WHEN 用户说'创建记忆体'、'初始化记忆'、'建立记忆架构' OR '迁移记忆'、'导入旧记忆' OR '验证记忆'、'检查记忆完整性' OR '优化记忆'、'清理记忆' OR '记录经验'、'总结经验' OR '读取记忆'、'查询记忆'、'搜索记忆' OR '更新记忆'、'修改记忆' OR '删除记忆' THEN 执行记忆体架构的创建、迁移、验证、优化、经验记录操作"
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
- 用户说"迁移记忆"、"导入旧记忆"、"验证记忆"、"检查记忆完整性"时
- 用户说"优化记忆"、"清理记忆"、"记录经验"、"总结经验"时
- 用户说"读取记忆"、"查询记忆"、"搜索记忆"、"更新记忆"、"修改记忆"、"删除记忆"时

## Overview
提供 Agent 记忆体管理功能，包括三层记忆架构的创建、CRUD 操作、全文检索、验证、优化和经验记录。

## Step-by-Step Instructions
1. 读取输入参数和配置
2. 验证输入数据格式
3. 执行对应的记忆操作（创建/读取/更新/删除/检索/验证/优化）
4. 验证执行结果
5. 返回操作状态和结果

## ⚠️ CRITICAL: Constraints & Boundaries
- **必须**包含三层记忆目录（long-term、context、short-term）
- **必须**所有文件使用 UTF-8 编码
- **必须**单文件不超过 100KB
- **禁止**存储敏感信息（API Key、密码、个人数据等）
- **约束**短期记忆保留 7 天，上下文记忆保留 30 天
- **禁止**手动修改记忆文件，必须通过脚本操作

## Verification
- 操作返回码为 0（成功）
- 输出文件存在且格式正确
- 无错误信息输出
- 记忆目录结构完整

## Script Reference

| 脚本名 | 功能 |
|--------|------|
| `create_memory_structure.py` | 创建记忆体架构 |
| `create_memory.py` | 创建记忆 |
| `read_memory.py` | 读取记忆 |
| `update_memory.py` | 更新记忆 |
| `delete_memory.py` | 删除记忆 |
| `search_memory.py` | 搜索记忆 |

详细脚本说明请参考 [脚本参考文档](scripts/script-reference.md)

## Resources
- [技能规范（唯一真理源）](references/specs.md)
- [架构设计](references/memory-architecture.md)
- [最佳实践](references/memory-best-practices.md)
- [经验记录标准](references/experience-record-standard.md)
- [脚本参考](scripts/script-reference.md)

## Follow-Up
- 根据验证结果确认任务完成
- 如需进一步操作，请提供更多信息
- 定期运行验证确保记忆系统健康
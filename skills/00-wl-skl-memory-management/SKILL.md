---
name: wl-skl-memory-management
description: "WHEN 用户说'创建记忆体'、'初始化记忆'、'建立记忆架构' OR '迁移记忆'、'导入旧记忆' OR '验证记忆'、'检查记忆完整性' OR '优化记忆'、'清理记忆' OR '记录经验'、'总结经验' OR '读取记忆'、'查询记忆'、'搜索记忆' OR '更新记忆'、'修改记忆' OR '删除记忆' THEN 执行记忆体架构的创建、迁移、验证、优化、经验记录操作"
author: Project Architect
license: Apache-2.0
platforms: [windows, linux, macos]

metadata:
  version: "3.0.0"
  hermes:
    tags: [memory, agent, management, crud, search]
    category: infrastructure
    difficulty: medium
    requires_toolsets: [filesystem, terminal]
    related_skills: []
---

# 记忆管理技能 (wl-skl-memory-management)

## When to Use
- 用户说"创建记忆体"、"初始化记忆"、"建立记忆架构"时
- 用户说"迁移记忆"、"导入旧记忆"、"验证记忆"、"检查记忆完整性"时
- 用户说"优化记忆"、"清理记忆"、"记录经验"、"总结经验"时
- 用户说"读取记忆"、"查询记忆"、"搜索记忆"、"更新记忆"、"修改记忆"、"删除记忆"时

## Overview
提供 Agent 记忆体管理功能，包括三层记忆架构的创建、CRUD 操作、全文检索、验证、优化和经验记录。

## Step-by-Step Instructions
1. **创建记忆**：运行 `python scripts/create_memory.py <args>` 建立新记忆条目
2. **读取记忆**：运行 `python scripts/read_memory.py --key <key>` 查询指定记忆
3. **更新记忆**：运行 `python scripts/update_memory.py --key <key> <value>` 修改已有记忆
4. **删除记忆**：运行 `python scripts/delete_memory.py --key <key>` 移除记忆
5. **搜索记忆**：运行 `python scripts/search_memory.py --query <text>` 全文检索
6. **验证记忆**：运行 `python scripts/validate_memory.py` 检查记忆完整性
7. **记录经验**：运行 `python scripts/experience_record.py <content>` 沉淀开发经验
8. **优化清理**：运行 `python scripts/optimize_memory.py` 清理过期记忆

## Constraints & Boundaries
- **三层记忆目录**（long-term、context、short-term）——分层存储使记忆可分级检索，短期记忆可自动过期，长期记忆持久保留
- **所有文件使用 UTF-8 编码**——跨平台兼容，避免编码导致的乱码和解析错误，Windows 下同样可用
- **单文件不超过 100KB**——单文件过大会增加读写开销和检索延迟，大内容应拆分存储
- **禁止存储敏感信息**（API Key、密码、个人数据等）——记忆文件可能被共享到版本控制，敏感信息一旦提交几乎无法彻底清除
- **短期记忆保留 7 天，上下文记忆保留 30 天**——定期过期防止记忆膨胀，同时保留足够的历史上下文用于决策参考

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

详细脚本说明请参考 [脚本参考文档](references/script-reference.md)

## Resources
- [技能规范（唯一真理源）](references/specs.md)
- [架构设计](references/memory-architecture.md)
- [经验记录标准](references/experience-record-standard.md)
- [脚本参考文档](references/script-reference.md)

## Follow-Up
- 根据验证结果确认任务完成
- 如需进一步操作，请提供更多信息
- 定期运行验证确保记忆系统健康

# 最佳实践

## Best Practices

### 操作规范
1. **定期备份**：定期备份记忆系统，防止数据丢失（建议每周一次）
2. **及时更新**：及时更新记忆内容，确保信息的时效性
3. **规范管理**：遵循记忆管理规范，保持记忆系统的整洁
4. **性能优化**：定期优化记忆系统，提高读写性能（建议每月一次）
5. **版本控制**：使用 Git 等版本控制系统管理记忆文件的变更

### 安全规范
6. **敏感信息**：不得在记忆文件中存储敏感信息（API Key、密码等）
7. **访问控制**：限制记忆目录的访问权限
8. **加密存储**：重要记忆内容应加密存储

### 维护规范
9. **定期审计**：定期审计记忆系统的健康状态
10. **过期清理**：及时清理过期的短期记忆
11. **完整性验证**：定期验证记忆系统的完整性

## Constraints（边界约束汇总）

| 约束类型 | 约束内容 |
|----------|----------|
| **目录结构** | 必须包含三层记忆目录：long-term、context、short-term |
| **文件编码** | 所有文件必须使用 UTF-8 编码 |
| **文件大小** | 单个 Markdown 文件不超过 100KB |
| **记录数量** | 经验记录最大支持 999 条（三位序号） |
| **备份策略** | 自动备份保留最近 30 天 |
| **数据保留** | 短期记忆保留 7 天，上下文记忆保留 30 天 |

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
| `experience_record.py` | 记录和管理经验教训 | `python scripts/experience_record.py create --title "经验标题" --description "任务描述"` |
| `test_memory_management.py` | 测试记忆管理功能 | `python scripts/test_memory_management.py` |

## Resources (Skill Structure)

**Important directories and files:**

- `scripts/` - All automation scripts for memory management:
  - **CRUD Operations:**
    - `create_memory.py` - 创建记忆文档
    - `read_memory.py` - 读取记忆文档
    - `update_memory.py` - 更新记忆文档
    - `delete_memory.py` - 删除记忆文档
    - `search_memory.py` - 全文检索记忆
  - **Architecture Management:**
    - `create_memory_structure.py` - 创建记忆体架构
    - `migrate_memory.py` - 迁移记忆系统
    - `validate_memory.py` - 验证记忆系统
    - `optimize_memory.py` - 优化记忆系统
    - `auto_memory_manager.py` - 自动化记忆管理
  - **Experience Records:**
    - `experience_record.py` - 经验记录管理
    - `test_memory_management.py` - 测试脚本
- `references/` - Extended documentation:
  - `memory-architecture.md` - Detailed memory architecture design
  - `memory-best-practices.md` - Best practices and usage guidelines
  - `memory-schema.json` - Data structure schema
  - `experience-record-standard.md` - 经验记录标准规范
- `assets/` - Static resources and templates:
  - `templates/` - Memory schema templates:
    - `context.schema.json` - Context memory schema
    - `long-term.schema.json` - Long-term memory schema
    - `short-term.schema.json` - Short-term memory schema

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
- [references/experience-record-standard.md](references/experience-record-standard.md) - 经验记录标准规范
- [JSON Schema 规范](https://json-schema.org/)
- [Markdown 语法指南](https://www.markdownguide.org/)


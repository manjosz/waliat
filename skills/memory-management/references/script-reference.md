# 脚本参考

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


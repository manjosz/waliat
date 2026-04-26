# Memory Management Script Reference

## Overview
This document describes all scripts in the memory-management skill.

## Script List

| Script Name | Description | Command |
|-------------|-------------|---------|
| `auto_memory_manager.py` | 自动记忆管理 | `python scripts/auto_memory_manager.py` |
| `create_memory.py` | 创建记忆 | `python scripts/create_memory.py --type <type> --content <content>` |
| `create_memory_structure.py` | 创建记忆体架构 | `python scripts/create_memory_structure.py --agent-name <name>` |
| `delete_memory.py` | 删除记忆 | `python scripts/delete_memory.py --id <id>` |
| `experience_record.py` | 记录经验 | `python scripts/experience_record.py --content <content>` |
| `migrate_memory.py` | 迁移记忆 | `python scripts/migrate_memory.py --source <src> --target <dst>` |
| `optimize_memory.py` | 优化记忆系统 | `python scripts/optimize_memory.py --path <path>` |
| `read_memory.py` | 读取记忆 | `python scripts/read_memory.py --id <id>` |
| `search_memory.py` | 搜索记忆 | `python scripts/search_memory.py --query <query>` |
| `update_memory.py` | 更新记忆 | `python scripts/update_memory.py --id <id> --content <content>` |
| `validate_memory.py` | 验证记忆系统 | `python scripts/validate_memory.py --path <path>` |

## Usage Examples

### Create Memory Structure
```bash
python scripts/create_memory_structure.py --agent-name "my-agent"
```

### Search Memory
```bash
python scripts/search_memory.py --query "lesson learned"
```

### Validate Memory
```bash
python scripts/validate_memory.py --path "memory/"
```
# 脚本参考文档

## 脚本列表

| 脚本名 | 功能 | 示例命令 |
|--------|------|----------|
| `create_memory_structure.py` | 创建记忆体架构 | `python scripts/create_memory_structure.py --agent-name MyAgent` |
| `create_memory.py` | 创建记忆 | `python scripts/create_memory.py --type long-term --content "..."` |
| `read_memory.py` | 读取记忆 | `python scripts/read_memory.py --type long-term --id xxx` |
| `update_memory.py` | 更新记忆 | `python scripts/update_memory.py --id xxx --content "..."` |
| `delete_memory.py` | 删除记忆 | `python scripts/delete_memory.py --id xxx` |
| `search_memory.py` | 搜索记忆 | `python scripts/search_memory.py --query "关键词"` |
| `migrate_memory.py` | 迁移记忆 | `python scripts/migrate_memory.py --source old_path --target new_path` |
| `validate_memory.py` | 验证记忆系统 | `python scripts/validate_memory.py` |
| `optimize_memory.py` | 优化记忆系统 | `python scripts/optimize_memory.py` |
| `experience_record.py` | 记录经验 | `python scripts/experience_record.py create --title "..."` |
| `auto_memory_manager.py` | 自动管理 | `python scripts/auto_memory_manager.py --action clean` |

## 详细说明

### create_memory_structure.py

创建记忆体架构目录结构。

**参数：**
- `--agent-name`：Agent 名称（必填）

**示例：**
```bash
python scripts/create_memory_structure.py --agent-name MyAgent
```

### create_memory.py

创建新的记忆记录。

**参数：**
- `--type`：记忆类型（long-term/short-term/working）
- `--content`：记忆内容

**示例：**
```bash
python scripts/create_memory.py --type long-term --content "学习了新的技能"
```

### read_memory.py

读取指定的记忆记录。

**参数：**
- `--type`：记忆类型
- `--id`：记忆ID

**示例：**
```bash
python scripts/read_memory.py --type long-term --id xxx
```

### update_memory.py

更新现有记忆记录。

**参数：**
- `--id`：记忆ID（必填）
- `--content`：新内容

**示例：**
```bash
python scripts/update_memory.py --id xxx --content "更新后的内容"
```

### delete_memory.py

删除指定的记忆记录。

**参数：**
- `--id`：记忆ID（必填）

**示例：**
```bash
python scripts/delete_memory.py --id xxx
```

### search_memory.py

搜索记忆内容。

**参数：**
- `--query`：搜索关键词

**示例：**
```bash
python scripts/search_memory.py --query "关键词"
```

### migrate_memory.py

迁移记忆数据。

**参数：**
- `--source`：源路径
- `--target`：目标路径

**示例：**
```bash
python scripts/migrate_memory.py --source old_path --target new_path
```

### validate_memory.py

验证记忆系统完整性。

**示例：**
```bash
python scripts/validate_memory.py
```

### optimize_memory.py

优化记忆系统。

**示例：**
```bash
python scripts/optimize_memory.py
```

### experience_record.py

记录经验教训到长期记忆。

**参数：**
- `create`：创建新记录
- `--title`：标题

**示例：**
```bash
python scripts/experience_record.py create --title "学习经验"
```

### auto_memory_manager.py

自动管理记忆系统。

**参数：**
- `--action`：操作类型（clean/backup/restore）

**示例：**
```bash
python scripts/auto_memory_manager.py --action clean
```

---

**版本**: v3.7.0（组织增强版）  
**参考**: [Skill Protocol（唯一真理源）](skill-protocol.md)
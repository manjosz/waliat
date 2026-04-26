# 记忆管理脚本目录

## 概述

本目录包含记忆管理技能的所有自动化脚本，按照功能分为以下几类：

## CRUD 操作脚本

### create_memory.py

**功能**：创建新的记忆文档。

**命令**：
```bash
python scripts/create_memory.py --layer <层级> --title <标题> --content <内容>
```

**参数**：
- `--layer`: 记忆层级（long-term/context/short-term）
- `--title`: 记忆标题
- `--content`: 记忆内容

**边界约束**：
- title 最大长度 100 字符
- content 最大长度 10000 字符

### read_memory.py

**功能**：读取记忆文档内容或列出指定层级的所有记忆。

**命令**：
```bash
# 读取指定记忆
python scripts/read_memory.py --layer <层级> --filename <文件名>

# 列出所有记忆
python scripts/read_memory.py --layer <层级> --list
```

### update_memory.py

**功能**：更新记忆文档内容。

**命令**：
```bash
python scripts/update_memory.py --layer <层级> --filename <文件名> [--title <新标题>] [--content <新内容>]
```

**参数**：
- `--title`: 新标题（可选）
- `--content`: 新内容（可选）

### delete_memory.py

**功能**：删除记忆文档。

**命令**：
```bash
# 删除指定记忆
python scripts/delete_memory.py --layer <层级> --filename <文件名>

# 删除所有记忆
python scripts/delete_memory.py --layer <层级> --all

# 强制删除（跳过确认）
python scripts/delete_memory.py --layer <层级> --filename <文件名> --force
```

### search_memory.py

**功能**：全文检索记忆内容。

**命令**：
```bash
# 搜索所有层级
python scripts/search_memory.py --query <关键词>

# 搜索指定层级
python scripts/search_memory.py --query <关键词> --layer <层级>

# 大小写敏感搜索
python scripts/search_memory.py --query <关键词> --case-sensitive
```

## 架构管理脚本

### create_memory_structure.py

**功能**：创建标准的三层记忆体架构。

**命令**：
```bash
python scripts/create_memory_structure.py --agent-name <Agent名称> [--path <路径>]
```

### migrate_memory.py

**功能**：将旧的 MEMORY.md 迁移到新架构。

**命令**：
```bash
python scripts/migrate_memory.py --source <源文件> --target <目标目录>
```

### validate_memory.py

**功能**：验证记忆系统的完整性。

**命令**：
```bash
python scripts/validate_memory.py [--path <路径>]
```

### optimize_memory.py

**功能**：优化记忆系统性能。

**命令**：
```bash
python scripts/optimize_memory.py [--path <路径>]
```

### auto_memory_manager.py

**功能**：自动化记忆管理（清理、优化、备份、健康检查）。

**命令**：
```bash
# 运行所有自动化任务
python scripts/auto_memory_manager.py run

# 单独清理
python scripts/auto_memory_manager.py clean

# 单独优化
python scripts/auto_memory_manager.py optimize

# 单独备份
python scripts/auto_memory_manager.py backup

# 健康检查
python scripts/auto_memory_manager.py health

# 查看/修改配置
python scripts/auto_memory_manager.py config [--short-term-retention <天数>] [--context-retention <天数>]
```

## 经验记录脚本

### experience_record.py

**功能**：记录和管理经验教训。

**命令**：
```bash
# 创建经验记录
python scripts/experience_record.py create --title <标题> [--description <描述>] [--analysis <分析>]

# 列出经验记录
python scripts/experience_record.py list
```

### test_memory_management.py

**功能**：测试记忆管理功能。

**命令**：
```bash
python scripts/test_memory_management.py
```

## 目录结构

```
scripts/
├── README.md                     # 脚本目录说明
├── create_memory.py              # 创建记忆文档
├── read_memory.py                # 读取记忆文档
├── update_memory.py              # 更新记忆文档
├── delete_memory.py              # 删除记忆文档
├── search_memory.py              # 全文检索记忆
├── create_memory_structure.py    # 创建记忆体目录结构
├── migrate_memory.py             # 迁移记忆数据
├── optimize_memory.py            # 优化记忆体结构
├── validate_memory.py            # 验证记忆体结构
├── experience_record.py          # 经验记录管理
├── auto_memory_manager.py        # 自动化记忆管理
└── test_memory_management.py     # 测试脚本
```

## 标准规范

所有脚本必须遵循以下规范：

1. **编码**：UTF-8 without BOM
2. **头部**：必须包含 `#!/usr/bin/env python3` 和 `# -*- coding: utf-8 -*-`
3. **文档字符串**：必须包含功能说明、使用方法和边界约束
4. **错误处理**：必须包含边界检查和错误提示
5. **输出格式**：使用统一的 ✅ 成功、⚠️ 警告、❌ 错误标识
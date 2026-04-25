# 脚本目录

## 目录功能

`scripts/` 目录用于存放记忆管理技能的可执行 Python 脚本，实现记忆体架构的创建、迁移、优化和验证功能。

## 文件说明

### create_memory_structure.py

**功能**：创建记忆体目录结构。

**命令**：`python scripts/create_memory_structure.py <目标路径>`

**用途**：
- 在指定路径下创建完整的记忆体目录结构
- 初始化 long-term、context、short-term 三层目录

### migrate_memory.py

**功能**：迁移记忆数据。

**命令**：`python scripts/migrate_memory.py <源路径> <目标路径>`

**用途**：
- 将记忆数据从旧结构迁移到新结构
- 支持跨目录迁移

### optimize_memory.py

**功能**：优化记忆体结构。

**命令**：`python scripts/optimize_memory.py <目标路径>`

**用途**：
- 清理无效数据
- 压缩过期数据
- 整理碎片文件

### validate_memory.py

**功能**：验证记忆体结构。

**命令**：`python scripts/validate_memory.py <目标路径>`

**用途**：
- 验证记忆体目录结构是否符合规范
- 检查 JSON Schema 合规性
- 生成验证报告

## 目录结构

```
scripts/
├── README.md                     # 脚本目录说明
├── create_memory_structure.py   # 创建记忆体目录结构
├── migrate_memory.py            # 迁移记忆数据
├── optimize_memory.py           # 优化记忆体结构
└── validate_memory.py           # 验证记忆体结构
```

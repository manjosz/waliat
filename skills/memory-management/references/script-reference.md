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
- `--path`：自定义路径（可选）

**示例：**
```bash
# 为特定 Agent 创建记忆体架构
python scripts/create_memory_structure.py --agent-name "SoloPark-高级架构师"

# 指定自定义路径
python scripts/create_memory_structure.py --agent-name "SoloPark-高级架构师" --path "custom/path/"
```

**边界约束：**
- 路径必须是绝对路径
- 每个目录必须包含 README.md
- 最大支持创建 100 个记忆体目录
- 不允许在系统目录创建

### create_memory.py

创建新的记忆记录。

**参数：**
- `--type`：记忆类型（long-term/context/short-term）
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

**边界约束：**
- 删除操作需要确认
- 记录文件大小不超过 100KB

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
python scripts/migrate_memory.py --source "MEMORY.md" --target "memory/"
```

**边界约束：**
- 源文件必须是有效的 Markdown 文件
- 目标目录必须存在且为空
- 仅迁移 Markdown 格式的内容
- 最大支持迁移 1000 条记录

### validate_memory.py

验证记忆系统完整性。

**参数：**
- `--path`：记忆系统路径

**示例：**
```bash
python scripts/validate_memory.py --path "memory/"
```

**边界约束：**
- 验证目录必须存在
- 必须包含三层记忆目录结构
- 文件编码必须为 UTF-8

### optimize_memory.py

优化记忆系统性能。

**参数：**
- `--path`：记忆系统路径

**示例：**
```bash
python scripts/optimize_memory.py --path "memory/"
```

**边界约束：**
- 优化目录必须存在
- 不删除任何有内容的文件
- 仅优化空目录和重复文件
- 最大支持优化 10000 个文件

### experience_record.py

记录经验教训到长期记忆。

**参数：**
- `create`：创建新记录
- `--title`：标题
- `--description`：任务描述

**示例：**
```bash
python scripts/experience_record.py create --title "经验标题" --description "任务描述"
```

**边界约束：**
- 标题不能为空
- 记录文件大小不超过 100KB
- 遵循标准记录格式（13个字段）

### auto_memory_manager.py

自动管理记忆系统，执行清理、优化、备份和健康检查。

**参数：**
- `--action`：操作类型（clean/backup/health/check）
- `--path`：记忆系统路径

**示例：**
```bash
# 清理过期记忆
python scripts/auto_memory_manager.py --action clean --path "memory/"

# 执行健康检查
python scripts/auto_memory_manager.py --action health --path "memory/"
```

**边界约束：**
- 短期记忆默认保留 7 天
- 上下文记忆默认保留 30 天
- 备份文件存储在 memory/backups/ 目录

## 操作指南

### 1. 创建记忆体架构
1. 执行创建脚本，指定 Agent 名称
2. 脚本会自动创建标准的三层记忆体目录结构（long-term、context、short-term）
3. 生成必要的索引文件和 README.md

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

### 5. 经验记录管理
1. 执行经验记录脚本，指定记录参数
2. 脚本会自动生成序号和记录ID
3. 将经验记录保存到长期记忆的 lessons_learned 目录

## 最佳实践

### 操作规范
1. **定期备份**：定期备份记忆系统，防止数据丢失（建议每周一次）
2. **及时更新**：及时更新记忆内容，确保信息的时效性
3. **规范管理**：遵循记忆管理规范，保持记忆系统的整洁
4. **性能优化**：定期优化记忆系统，提高读写性能（建议每月一次）
5. **版本控制**：使用 Git 等版本控制系统管理记忆文件的变更

### 安全规范
1. **敏感信息**：不得在记忆文件中存储敏感信息（API Key、密码等）
2. **访问控制**：限制记忆目录的访问权限
3. **加密存储**：重要记忆内容应加密存储

### 维护规范
1. **定期审计**：定期审计记忆系统的健康状态
2. **过期清理**：及时清理过期的短期记忆
3. **完整性验证**：定期验证记忆系统的完整性

## 故障排除

### 常见问题

| 问题 | 原因 | 解决方案 |
|------|------|----------|
| 目录结构不完整 | 脚本执行失败 | 重新运行 create_memory_structure.py |
| JSON 文件格式错误 | 手动编辑错误 | 运行 validate_memory.py 检查并修复 |
| 记忆文件为空 | 未及时更新 | 运行 optimize_memory.py 清理空文件 |
| 性能下降 | 文件过多或过大 | 定期清理和优化记忆系统 |

### 诊断步骤
1. 运行 `validate_memory.py` 检查系统完整性
2. 检查目录结构和文件存在性
3. 验证 JSON 文件格式
4. 检查文件权限和访问控制
5. 分析系统性能瓶颈

---

**版本**: v3.7.0（组织增强版）  
**参考**: [specs.md](specs.md)
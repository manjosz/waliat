# Memory Management

## 项目介绍

Memory Management 是一个用于管理 Agent 记忆系统的技能模块，支持创建、读取、更新、删除、搜索、迁移、验证和优化记忆数据。本技能实现了三层记忆架构（长期记忆、上下文记忆、短期记忆），为 Agent 提供完整的记忆管理能力。

## 功能特点

- ✅ 创建记忆体和记忆架构
- ✅ 读取、查询和搜索记忆
- ✅ 更新和修改记忆内容
- ✅ 删除不需要的记忆
- ✅ 迁移和导入旧记忆
- ✅ 验证记忆完整性
- ✅ 优化和清理记忆
- ✅ 自动记忆管理和备份

## 使用说明

### 依赖环境

- Python 3.12+

### 基本使用

```bash
# 创建记忆体架构
python scripts/create_memory_structure.py --agent-name "MyAgent" --path "/path/to/memory"

# 创建记忆
python scripts/create_memory.py --layer long-term --title "重要决策" --content "决策内容"

# 查询记忆
python scripts/read_memory.py --layer long-term --filename "20240101_000000_重要决策.md"

# 搜索记忆
python scripts/search_memory.py --query "关键词"

# 更新记忆
python scripts/update_memory.py --layer long-term --filename "file.md" --content "新内容"

# 删除记忆
python scripts/delete_memory.py --layer short-term --filename "file.md"

# 验证记忆完整性
python scripts/validate_memory.py --path "memory/"

# 优化记忆系统
python scripts/optimize_memory.py --path "memory/"

# 迁移记忆
python scripts/migrate_memory.py --source "old_MEMORY.md" --target "memory/"

# 自动化管理
python scripts/auto_memory_manager.py run
```

### 触发条件

- 用户说"创建记忆体"、"读取记忆"、"更新记忆"、"删除记忆"时自动触发
- 需要管理记忆数据时

## 目录结构

```
wl-skl-memory-management/
├── README.md                    # 项目说明文档
├── CHANGELOG.md                 # 版本变更记录
├── SKILL.md                     # 元数据 + 执行指令
├── scripts/                     # 可执行脚本
├── references/                  # 参考文档
├── tests/                       # 测试用例
└── assets/                      # 静态资源
```

## 核心规则

- **禁止手动操作**：禁止直接修改、删除或创建任何记忆文件
- **唯一入口**：所有记忆操作必须通过本技能完成
- **安全约束**：不得在记忆文件中存储敏感信息（API Key、密码、个人数据等）

## 许可证

Apache-2.0 License

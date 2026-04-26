# Memory Management

> 基于 [Skill Protocol v3.7.0](references/skill-protocol.md) 构建

## 功能简介

Memory Management 是一个用于管理 Agent 记忆系统的技能模块，支持创建、读取、更新、删除、搜索、迁移、验证和优化记忆数据。

## 主要特性

- ✅ 创建记忆体和记忆架构
- ✅ 读取、查询和搜索记忆
- ✅ 更新和修改记忆内容
- ✅ 删除不需要的记忆
- ✅ 迁移和导入旧记忆
- ✅ 验证记忆完整性
- ✅ 优化和清理记忆

## 目录结构

```
memory-management/
├── README.md                    # 项目说明文档
├── CHANGELOG.md                 # 版本变更记录
├── SKILL.md                     # 元数据 + 执行指令
├── scripts/                     # 可执行脚本
├── references/                  # 参考文档
│   ├── skill-protocol.md        # 技能协议规范
│   ├── constraints.md           # 约束规范
│   └── best-practices.md        # 最佳实践
├── tests/                       # 测试用例（推荐）
└── assets/                      # 静态资源
```

## 快速开始

### 依赖环境

- Python 3.12+

### 基本使用

```bash
# 创建记忆体
python scripts/create_memory.py --name my-memory --type semantic

# 查询记忆
python scripts/query_memory.py --query "search term"

# 更新记忆
python scripts/update_memory.py --id memory-id --content "new content"

# 验证记忆完整性
python scripts/validate_memory.py
```

## 触发条件

- 用户说"创建记忆体"、"读取记忆"、"更新记忆"、"删除记忆"时自动触发
- 需要管理记忆数据时

## 核心规则

- **禁止手动操作**：禁止直接修改、删除或创建任何记忆文件
- **唯一入口**：所有记忆操作必须通过本技能完成
- **安全约束**：不得在记忆文件中存储敏感信息（API Key、密码、个人数据等）

## 许可证

Apache-2.0 License
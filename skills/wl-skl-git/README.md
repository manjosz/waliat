# wl-skl-git - Git 版本控制技能

## 概述

提供完整的 Git 版本控制能力，包括 Git 操作脚本、Git 规范文档、分支策略、提交规范等，确保 Git 操作的一致性和规范性。

## 功能特点

- **跨平台支持**：基于 Python 实现，支持 Windows/Linux/macOS，无平台特定命令
- **Git 操作脚本**：提供便捷的 Git 操作工具，支持完整工作流
- **组合操作**：一键完成暂存、扫描、提交、推送的完整流程
- **敏感信息扫描**：自动检测暂存区中的敏感信息（API Key、密码、私钥等）
- **规范文档**：完整的 Git 版本控制规范
- **分支策略**：清晰的分支管理策略
- **提交规范**：Conventional Commits 标准
- **子模块管理**：支持 Git 子模块操作

## 目录结构

```
wl-skl-git/
├── README.md
├── CHANGELOG.md
├── SKILL.md
├── scripts/
│   ├── git_operations.py    # 核心 Git 操作工具（跨平台）
│   └── check_git_status.py
├── references/
│   ├── specs.md
│   ├── specs-audit.md
│   ├── specs-closure-checklist.md
│   └── script-reference.md
├── tests/
│   └── test_git_skills.py
└── assets/
    ├── data/
    │   └── audit_reports/
    └── examples/
        └── git_workflow_example.md
```

## 快速开始

### 检查 Git 状态

```bash
python scripts/check_git_status.py
```

### 使用 Git 操作工具（跨平台安全）

#### 基础操作

```bash
# 检查状态
python scripts/git_operations.py --status

# 查看可提交的文件
python scripts/git_operations.py --suggest

# 暂存指定文件（自动扫描敏感信息）
python scripts/git_operations.py --stage file1.py file2.py

# 提交更改
python scripts/git_operations.py --commit "feat: add new feature"

# 安全推送（自动处理非快进拒绝）
python scripts/git_operations.py --push-safe

# 拉取
python scripts/git_operations.py --pull

# 创建分支
python scripts/git_operations.py --branch feat/new-feature

# 初始化仓库
python scripts/git_operations.py --init
```

#### 组合操作（推荐，跨平台安全）

```bash
# 一键暂存所有修改 + 敏感信息扫描 + 提交
python scripts/git_operations.py --commit-all "feat: add new feature"

# 一键完成完整工作流：暂存 + 扫描 + 提交 + 安全推送
python scripts/git_operations.py --push-all "feat: add new feature"
```

## 跨平台特性

- **无 shell 依赖**：所有 Git 操作通过 Python subprocess 封装，避免 PowerShell/Bash 语法差异
- **自动平台检测**：自动识别 Windows/Linux/macOS
- **统一编码处理**：UTF-8 编码支持
- **路径分隔符适配**：使用 pathlib 处理路径

## 敏感信息扫描

脚本会自动扫描暂存区中的敏感信息模式：
- 私钥（Private Key）
- API Key
- 密码（password/passwd/pwd）
- 密钥/Token（secret/token）
- Stripe Secret Key
- GitHub Personal/OAuth Token
- AWS Access Key
- 证书文件
- JWT Token
- 聊天工具 Token（Slack/Discord/Teams）

## 规范文档

详细的 Git 规范请参考：
- [Git 规范文档](references/specs.md)
- [脚本参考](references/script-reference.md)
- [工作流程示例](assets/examples/git_workflow_example.md)

## 许可证

Apache-2.0 License


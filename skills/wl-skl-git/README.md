# wl-skl-git - Git 版本控制技能

## 概述

提供完整的 Git 版本控制能力，包括 Git 操作脚本、Git 规范文档、分支策略、提交规范等，确保 Git 操作的一致性和规范性。

## 功能特点

- **Git 操作脚本**：提供便捷的 Git 操作工具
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
│   ├── git_operations.py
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

### 使用 Git 操作工具

```bash
# 检查状态
python scripts/git_operations.py --status

# 提交更改
python scripts/git_operations.py --commit "feat: add new feature"

# 推送
python scripts/git_operations.py --push

# 拉取
python scripts/git_operations.py --pull

# 创建分支
python scripts/git_operations.py --branch feat/new-feature
```

## 规范文档

详细的 Git 规范请参考：
- [Git 规范文档](references/specs.md)
- [脚本参考](references/script-reference.md)
- [工作流程示例](assets/examples/git_workflow_example.md)

## 许可证

Apache-2.0 License


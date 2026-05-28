---
name: wl-skl-git
description: "WHEN 需要管理 Git 版本控制、执行 Git 操作、查看 Git 相关规范时 THEN 使用此 Skill，提供完整的 Git 操作能力和规范文档"
license: Apache-2.0
compatibility: Requires Python 3.8+. Designed for Windows, Linux, and macOS.
allowed-tools: Bash Read Write
metadata:
  version: "1.1.0"
  requires_toolsets: [python_executor, filesystem]
  tags: [git, version-control, devops]
  category: devops
---

# Git 版本控制技能

## When to Use
- 需要执行 Git 操作（提交、推送、拉取、分支管理等）时
- 需要查看 Git 版本控制规范和最佳实践时
- 需要管理 Git 仓库和子模块时
- **不适用**：非 Git 版本控制系统操作

## Overview
提供完整的 Git 版本控制能力，包括 Git 操作脚本、Git 规范文档、分支策略、提交规范等，确保 Git 操作的一致性和规范性。

## Step-by-Step Instructions
1. **检查当前状态**：运行 `python scripts/git_operations.py --status` 确认工作区状态
2. **添加变更文件**：运行 `git add <file>` 逐个添加需提交的文件（避免 `git add .` 误加无关文件）
3. **提交变更**：运行 `python scripts/git_operations.py --commit "feat: 提交描述"`，提交信息遵循 Conventional Commits 规范（类型+作用域+描述）
4. **推送远程**：运行 `python scripts/git_operations.py --push` 推送到远程
5. **验证结果**：运行 `git log --oneline -3` 确认提交记录

## Constraints & Boundaries
- **使用 Conventional Commits 规范写提交信息**——结构化提交信息使 CHANGELOG 可自动生成，团队协作时可快速定位变更类型（feat/fix/docs/refactor 等）
- **主分支保护**：默认分支为 main，禁止直接推送到 main——通过 PR 合并可以触发代码审查和 CI 验证，降低引入缺陷的风险
- **禁止强制推送（force push）到受保护分支**——强制推送会覆盖远程历史，协作者拉取时会产生合并冲突，多人协作场景下破坏性极大
- **禁止提交敏感信息（API Key、密码、Token 等）**——Git 历史中删除敏感信息非常困难，一旦推送几乎无法彻底清除；提交前用 `git diff --cached` 自查

## Verification
- Git 命令退出码为 0（所有操作成功）
- 提交信息格式匹配 Conventional Commits 正则：`^(feat|fix|docs|style|refactor|perf|test|chore)(\(.+\))?: .+`
- `git log --oneline -3` 显示最近的提交记录，提交信息符合规范
- 推送后远程仓库提交记录与本地一致

## Script Reference

### git_operations.py

通用 Git 操作工具，支持状态检查、提交、推送、拉取、分支管理。

**参数：**
- `--status`：检查 Git 状态（无需参数）
- `--commit <message>`：提交所有变更，需提供提交信息（必填）
- `--push`：推送到远程（无需参数）
- `--pull`：拉取最新变更（无需参数）
- `--branch <name>`：创建并切换到新分支（必填）

**示例：**
```bash
python scripts/git_operations.py --status
python scripts/git_operations.py --commit "feat: 添加用户认证模块"
python scripts/git_operations.py --push
python scripts/git_operations.py --pull
python scripts/git_operations.py --branch feature/user-auth
```

**输出：**
- 控制台输出 Git 命令执行结果
- 退出码 0 表示成功，非 0 表示失败

### check_git_status.py

快速检查 Git 仓库状态（简化版）。

**参数：**
- `--path`：目标仓库路径（可选，默认为当前目录）

**示例：**
```bash
python scripts/check_git_status.py
python scripts/check_git_status.py --path ../other-repo
```

**输出：**
- 控制台输出文件变更列表和分支信息

## Resources
- [Git 规范文档（唯一真理源）](references/specs.md)
- [审计评分细则](references/specs-audit.md)
- [Skill Creator 规范](../../wl-skl-skill-creator/references/specs.md)

## Follow-Up
任务完成后，询问用户："Git 操作已完成，是否需要其他 Git 相关操作？"


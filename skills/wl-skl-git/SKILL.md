---
name: wl-skl-git
description: "WHEN 需要执行 Git 操作（提交、推送、拉取、分支管理、子模块管理）、查看 Git 规范时 THEN 使用此 Skill，提供完整的 Git 操作能力和规范文档"
license: Apache-2.0
compatibility: Requires Python 3.8+. Designed for Windows, Linux, and macOS.
allowed-tools: Bash Read Write
metadata:
  version: "1.2.0"
  requires_toolsets: [python_executor, filesystem]
  tags: [git, version-control, devops]
  category: devops
---

# Git 版本控制技能

## When to Use
- **执行 Git 操作时**：提交、推送、拉取、分支管理、子模块更新
- **查看 Git 规范时**：需要查阅分支策略、提交规范、版本管理最佳实践
- **不适用**：非 Git 版本控制系统（SVN、Mercurial 等）；需要 GitHub Actions / CI 配置管理

## Overview
提供完整的 Git 版本控制能力，包括 Git 操作脚本、Git 规范文档、分支策略、提交规范等，确保 Git 操作的一致性和规范性。

## Step-by-Step Instructions
1. **检查当前状态**：运行 `python scripts/git_operations.py --status` 确认工作区状态（分支、未提交变更、最近提交）
2. **创建/切换分支**（如需）：运行 `python scripts/git_operations.py --branch feat/xxx` 创建并切换到新分支
3. **添加变更文件**：运行 `git add <file1> <file2>` 逐个添加需提交的文件，提交前用 `git diff --cached` 自查有无敏感信息
4. **提交变更**：运行 `python scripts/git_operations.py --commit "feat(scope): 描述"`，提交信息遵循 Conventional Commits
5. **推送远程**：运行 `python scripts/git_operations.py --push` 推送到远程
6. **验证结果**：运行 `git log --oneline -3` 确认提交记录与预期一致

## Constraints & Boundaries
- **使用 Conventional Commits 规范写提交信息**——结构化提交信息使 CHANGELOG 可自动生成，团队协作时可快速定位变更类型（feat/fix/docs/refactor 等）
- **主分支保护**：遵循项目约定的主分支保护策略，禁止直接推送到受保护分支——通过 Pull Request / Merge Request 合并可以触发代码审查和 CI 验证，降低引入缺陷的风险
- **禁止强制推送（force push）到受保护分支**——强制推送会覆盖远程历史，协作者拉取时会产生合并冲突，多人协作场景下破坏性极大
- **禁止提交敏感信息（API Key、密码、Token 等）**——Git 历史中删除敏感信息非常困难，一旦推送几乎无法彻底清除；提交前用 `git diff --cached` 自查
- **本 Skill 自身应遵循 Skill Creator 规范**——SKILL.md 的 frontmatter、章节结构、质量要求应符合 [Skill Creator 规范](../../wl-skl-skill-creator/references/specs.md)

## Verification
- `python scripts/git_operations.py --status` 退出码为 0（基础操作成功）
- `git log --oneline -3` 显示最近的提交记录，提交信息匹配正则：`^(feat|fix|docs|style|refactor|perf|test|chore)(\(.+\))?: .+`
- 推送前 `git status` 显示 working tree clean（无待提交变更）
- 无需验证远程一致性（推送失败由脚本退出码非 0 体现，不影响本地提交的正确性）

## Script Reference

### git_operations.py

通用 Git 操作工具，支持状态检查、提交、推送、拉取、分支管理。

**参数：**
- `--status`：检查 Git 状态（无需参数）
- `--commit <message>`：提交已暂存的变更，需提供提交信息（必填）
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


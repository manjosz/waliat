---
name: wl-skl-git
description: "WHEN 需要执行 Git 操作（提交、推送、拉取、分支管理、子模块管理）、查看 Git 规范时 THEN 使用此 Skill，提供完整的 Git 操作能力和规范文档"
license: Apache-2.0
compatibility: Requires Python 3.8+. Designed for Windows, Linux, and macOS.
allowed-tools: Bash Read Write
metadata:
  version: "1.3.0"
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
> **注意**：以下命令需在 SKILL 所在目录执行。SKILL 路径由 IDE 在调用时提供。
> 也可直接使用项目相对路径：`python third-party/waliat-codex/skills/wl-skl-git/scripts/git_operations.py <args>`

1. **查看工作区状态**：
   ```bash
   cd <skill_dir> && python scripts/git_operations.py --status
   ```
   或使用项目相对路径：
   ```bash
   python third-party/waliat-codex/skills/wl-skl-git/scripts/git_operations.py --status
   ```

2. **列出可提交文件**（可选）：
   ```bash
   python third-party/waliat-codex/skills/wl-skl-git/scripts/git_operations.py --suggest
   ```

3. **创建/切换分支**（如需）：
   ```bash
   python third-party/waliat-codex/skills/wl-skl-git/scripts/git_operations.py --branch feat/xxx
   ```

4. **暂存文件 + 自动安全扫描**：运行 `--stage` 暂存指定文件，脚本自动执行 git add 并扫描敏感信息
   ```bash
   python third-party/waliat-codex/skills/wl-skl-git/scripts/git_operations.py --stage file1.py file2.py
   ```

5. **提交变更**：
   ```bash
   python third-party/waliat-codex/skills/wl-skl-git/scripts/git_operations.py --commit "feat(scope): 描述"
   ```

6. **推送远程**：`--push-safe` 自动推送（遇 non-fast-forward 自动 pull --rebase 后重试）
   ```bash
   python third-party/waliat-codex/skills/wl-skl-git/scripts/git_operations.py --push-safe
   ```

7. **验证结果**：
   ```bash
   python third-party/waliat-codex/skills/wl-skl-git/scripts/git_operations.py --log 3
   ```

8. **子模块操作**：使用 `--cwd` 指定子模块目录
   ```bash
   python third-party/waliat-codex/skills/wl-skl-git/scripts/git_operations.py --cwd ../submodule-repo --push-all "feat: ..."
   ```

## Constraints & Boundaries
- **使用 Conventional Commits 规范写提交信息**——结构化提交信息使 CHANGELOG 可自动生成，团队协作时可快速定位变更类型（feat/fix/docs/refactor 等）
- **主分支保护**：遵循项目约定的主分支保护策略，禁止直接推送到受保护分支——通过 Pull Request / Merge Request 合并可以触发代码审查和 CI 验证，降低引入缺陷的风险
- **禁止强制推送（force push）到受保护分支**——强制推送会覆盖远程历史，协作者拉取时会产生合并冲突，多人协作场景下破坏性极大
- **禁止提交敏感信息（API Key、密码、Token 等）**——Git 历史中删除敏感信息非常困难，一旦推送几乎无法彻底清除；使用 `--stage` 时会自动扫描暂存区的敏感信息（`--check-sensitive` 可单独调用）
- **本 Skill 自身应遵循 Skill Creator 规范**——SKILL.md 的 frontmatter、章节结构、质量要求应符合 [Skill Creator 规范](../../wl-skl-skill-creator/references/specs.md)

## Verification
- `python scripts/git_operations.py --log 3` 显示最近的提交记录，提交信息匹配正则：`^(feat|fix|docs|style|refactor|perf|test|chore)(\(.+\))?: .+`
- `python scripts/git_operations.py --push-safe` 退出码为 0（推送成功）
- `python scripts/git_operations.py --check-sensitive` 返回"未检测到敏感信息"（可选安全验证）

## Script Reference

### git_operations.py

完整的 Git 工作流工具，支持从状态检查到推送验证的全流程。仅依赖 Python 标准库，**跨平台**（Windows/Linux/macOS）。

**参数：**

| 参数 | 功能 | 链入步骤 |
|------|------|----------|
| `--cwd <path>` | 指定 Git 工作目录（默认当前目录，用于子模块等非当前目录操作） | 任意步骤前 |
| `--status` | 检查 Git 状态（分支、未提交变更） | Step 1 |
| `--suggest` | 列出可暂存/提交的文件及数量统计 | Step 2 |
| `--branch <name>` | 创建并切换到新分支（分支已存在则仅切换） | Step 3 |
| `--stage <file> [...file]` | 暂存指定文件 + **自动扫描敏感信息**（API Key、私钥、Token 等 12 种模式） | Step 4 |
| `--check-sensitive` | 单独扫描已暂存文件的敏感信息（不暂存） | 安全验证 |
| `--commit <msg>` | 提交已暂存的变更，提交前检查是否有内容，无内容时给出智能提示 | Step 5 |
| `--push` | 推送到远程，推送失败时给出智能诊断（认证/非快进/无远程） | — |
| `--push-safe` | **安全推送**：先尝试 push，遇到 non-fast-forward 自动 git pull --rebase 后重试 | Step 6 |
| `--pull` | 拉取最新变更，冲突时给出解决方案提示 | — |
| `--log [N]` | 查看最近 N 次提交（默认 3），无提交记录时友好提示 | Step 7 |
| `--amend <msg>` | 修改最后一次提交的 commit message | 修正 |

**完整工作流示例：**
```bash
# 从项目根目录运行（推荐使用完整项目路径）
python third-party/waliat-codex/skills/wl-skl-git/scripts/git_operations.py --status
python third-party/waliat-codex/skills/wl-skl-git/scripts/git_operations.py --suggest
python third-party/waliat-codex/skills/wl-skl-git/scripts/git_operations.py --stage src/main.py src/utils.py
python third-party/waliat-codex/skills/wl-skl-git/scripts/git_operations.py --commit "feat: 添加用户认证模块"
python third-party/waliat-codex/skills/wl-skl-git/scripts/git_operations.py --push-safe
python third-party/waliat-codex/skills/wl-skl-git/scripts/git_operations.py --log 3
```

> **跨平台提示**：Windows PowerShell 下如果 heredoc (`<<'EOF'`) 报错，请直接使用双引号包裹的 commit message。建议 `--commit` 和 `--push-all` 直接传字符串参数，避免使用 shell heredoc。

**输出：**
- 控制台输出可读的执行过程和结果
- 退出码 0 表示全部成功，非 0 表示有操作失败
- 敏感信息扫描结果直接显示在 stage 输出中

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


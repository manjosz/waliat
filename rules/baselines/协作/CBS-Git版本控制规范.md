---
name: CBS-Git版本控制规范
description: LNS 体系 Git 分支管理与提交规范
license: Apache-2.0
compatibility: Git 2.30+
metadata:
  version: 1.0
  author: LNS Architect
  status: Active
---

# CBS-Git版本控制规范

## 1. 核心目的 (Purpose)
Git 是现代软件开发的协作基石。统一的分支策略和提交规范，能确保代码历史清晰可追溯，减少合并冲突，并自动化 CI/CD 流程（如根据 Commit Message 生成 Changelog）。

## 2. 解决的核心问题 (Problem Solved)
-   **一致性**: 统一使用 `main` 作为默认分支，废除 `master`。
-   **可追溯**: 强制 Conventional Commits，使提交历史语义化。
-   **稳定性**: 规范分支合并流程（PR/MR），确保主分支永远可部署。

### 1.1 历史背景 (Background)
在未规范前，仓库中存在 `master`, `main`, `dev`, `release` 等多种主分支命名，造成混乱。Commit Message 随意（如 "fix bug", "update"），无法通过历史记录定位问题。

## 3. 适用场景 (When to Use)
1.  **初始化**: 新建仓库时设置默认分支为 `main`。
2.  **提交**: 使用符合规范的消息，如 `feat: add user login`。
3.  **合并**: 必须通过 Pull Request (PR) 或 Merge Request (MR) 合并代码，禁止直接 Push 到 `main`。

## 5. 使用相关示例
```bash
# 1. 初始化仓库
git init
git checkout -b main

# 2. 开发功能分支
git checkout -b feat/user-login

# 3. 提交代码 (遵循 Conventional Commits)
git add .
git commit -m "feat(auth): implement jwt login logic"

# 4. 推送并创建 PR
git push origin feat/user-login
```

## 6. 标准与约束
### 6.1 分支策略 (Branching Strategy)
-   **主分支 (Default Branch)**:
    -   **必须**: 命名为 **`main`**。
    -   **状态**: 必须受保护 (Protected)，禁止强制推送 (Force Push)，禁止直接提交。
    -   **性质**: 永远处于可部署状态 (Deployable)。
-   **辅助分支**:
    -   `feat/{name}`: 功能开发分支。
    -   `fix/{name}`: Bug 修复分支。
    -   `chore/{name}`: 杂项任务（构建、依赖更新）。
    -   `release/{version}`: 发布准备分支。

### 6.2 提交规范 (Commit Convention)
-   **格式**: `<type>(<scope>): <subject>`
-   **Type 列表**:
    -   `feat`: 新功能
    -   `fix`: 修复 Bug
    -   `docs`: 文档变更
    -   `style`: 格式调整（不影响逻辑）
    -   `refactor`: 代码重构
    -   `perf`: 性能优化
    -   `test`: 测试用例
    -   `chore`: 构建过程或辅助工具变动
-   **示例**:
    -   ✅ `feat(user): add login api`
    -   ✅ `fix(ui): resolve button alignment issue`
    -   ❌ `update code`
    -   ❌ `fixed bug`

### 6.3 协作规范
-   **Rebase**: 推荐在本地开发分支使用 `git rebase main` 保持历史线性，合并回 main 时推荐 `Squash and Merge`。
-   **CR**: 代码合并前必须经过至少 1 人 Code Review。

# Git 版本控制规范

## 1. 核心目的
Git 是现代软件开发的协作基石。统一的分支策略和提交规范，能确保代码历史清晰可追溯，减少合并冲突，并自动化 CI/CD 流程（如根据 Commit Message 生成 Changelog）。

## 2. 解决的核心问题
- **一致性**：统一使用 `main` 作为默认分支，废除 `master`。
- **可追溯**：强制 Conventional Commits，使提交历史语义化。
- **稳定性**：规范分支合并流程（PR/MR），确保主分支永远可部署。

## 3. 历史背景
在未规范前，仓库中存在 `master`、`main`、`dev`、`release` 等多种主分支命名，造成混乱。Commit Message 随意（如 "fix bug"、"update"），无法通过历史记录定位问题。

## 4. 适用场景
1. **初始化**：新建仓库时设置默认分支为 `main`。
2. **提交**：使用符合规范的消息，如 `feat: add user login`。
3. **合并**：必须通过 Pull Request (PR) 或 Merge Request (MR) 合并代码，禁止直接 Push 到 `main`。

## 5. 分支策略
### 5.1 主分支（Default Branch）
- **必须**：命名为 **`main`**。
- **状态**：必须受保护（Protected），禁止强制推送（Force Push），禁止直接提交。
- **性质**：永远处于可部署状态（Deployable）。

### 5.2 辅助分支
- `feat/{name}`：功能开发分支。
- `fix/{name}`：Bug 修复分支。
- `chore/{name}`：杂项任务（构建、依赖更新）。
- `release/{version}`：发布准备分支。

## 6. 提交规范（Commit Convention）
### 6.1 格式
```
<type>(<scope>): <subject>
```

### 6.2 Type 列表
| Type | 说明 |
|------|------|
| `feat` | 新功能 |
| `fix` | 修复 Bug |
| `docs` | 文档变更 |
| `style` | 格式调整（不影响逻辑） |
| `refactor` | 代码重构 |
| `perf` | 性能优化 |
| `test` | 测试用例 |
| `chore` | 构建过程或辅助工具变动 |

### 6.3 示例
- ✅ `feat(user): add login api`
- ✅ `fix(ui): resolve button alignment issue`
- ❌ `update code`
- ❌ `fixed bug`

## 7. 协作规范
- **Rebase**：推荐在本地开发分支使用 `git rebase main` 保持历史线性，合并回 main 时推荐 `Squash and Merge`。
- **CR**：代码合并前必须经过至少 1 人 Code Review。

## 8. 推送规范
- 确保本地提交后立即推送到远程仓库
- 推送前确认所有变更都已提交，避免遗漏
- 定期拉取远程仓库的最新变更，避免冲突

## 9. 提交前验证
- 在每次生成产物后，必须进行审计和验证，确保构建产物无问题
- 验证内容包括：编译是否成功、可执行文件是否生成、功能是否正常
- 确认无误后立即进行提交和推送

## 10. 边界约束
### 10.1 必须（MUST）
1. 使用 Conventional Commits 规范提交信息
2. 主分支为 main，禁止直接推送
3. 所有变更通过 Pull Request 合并
4. 代码合并前必须经过 Code Review
5. 使用 UTF-8 编码，文件格式统一

### 10.2 禁止（MUST NOT）
1. 强制推送（force push）到受保护分支
2. 提交敏感信息到 Git 仓库
3. 直接推送到 main 分支
4. 使用不规范的提交信息

## 11. 子模块管理
### 11.1 子模块是独立仓库
每个子模块有自己的 .git 目录，必须单独管理

### 11.2 提交顺序
先子模块，后主仓库；顺序不能反

### 11.3 引用更新
必须执行 `git add <submodule-path>` 更新子模块引用

### 11.4 双重检查
主仓库 `git status` 显示 "new commits" 表示子模块有更新需提交


# Git 工作流程示例

## 1. 初始化仓库

```bash
git init
# 创建并切换到默认分支，名称由项目约定（如 main、master 等）
git checkout -b <default-branch>
```

## 2. 创建功能分支

```bash
git checkout -b feat/user-login
```

## 3. 开发并提交

```bash
# 编辑文件
git add .
git commit -m "feat(auth): implement jwt login logic"
```

## 4. 推送并创建 Pull Request

```bash
git push <remote-name> feat/user-login
```

## 5. 同步最新变更

```bash
git checkout <default-branch>
git pull <remote-name>
```

## 6. 提交信息示例

### 功能新增
```
feat(user): add login api
feat(auth): implement jwt authentication
```

### Bug 修复
```
fix(ui): resolve button alignment issue
fix(db): correct connection pooling
```

### 文档更新
```
docs: update README
docs(api): add api documentation
```

### 代码重构
```
refactor: reorganize module structure
refactor(test): improve test coverage
```

### 性能优化
```
perf: optimize query performance
perf(cache): improve cache hit rate
```

### 测试相关
```
test: add unit tests
test(e2e): add end-to-end tests
```

### 构建/工具
```
chore: update dependencies
chore(ci): update github actions
```


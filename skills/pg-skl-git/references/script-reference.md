# Git 技能脚本参考文档

## 脚本列表

### git_operations.py
**功能**：通用 Git 操作工具

**使用示例**：
```bash
python scripts/git_operations.py --status
python scripts/git_operations.py --commit "feat: add new feature"
python scripts/git_operations.py --push
python scripts/git_operations.py --pull
```

**参数说明**：
- `--status`：检查 Git 状态
- `--commit <message>`：提交更改
- `--push`：推送到远程
- `--pull`：拉取最新变更
- `--branch <name>`：创建新分支

### check_git_status.py
**功能**：检查 Git 仓库状态

**使用示例**：
```bash
python scripts/check_git_status.py
```

**输出**：
- 当前分支
- 未提交的更改
- 子模块状态

## 脚本通用要求
1. 所有脚本支持 Windows、Linux、macOS
2. 使用 UTF-8 编码
3. 有完善的错误处理
4. 提供清晰的帮助信息


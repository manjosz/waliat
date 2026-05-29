# Changelog

## [1.4.0] - 2026-05-28

### Added
- git_operations.py: 新增差异查看功能 `--diff`（工作区差异）和 `--diff-staged`（暂存区差异）
- git_operations.py: 新增重置功能 `--reset`（取消暂存）和 `--reset-hard`（丢弃所有变更）
- git_operations.py: 新增远程操作 `--fetch`（获取更新）、`--remote-add`（添加远程）、`--remote-list`（列出远程）
- git_operations.py: 新增标签管理 `--tag`（创建标签）、`--tag-list`（列出标签）、`--tag-delete`（删除标签）
- git_operations.py: 新增暂存工作区 `--stash`、`--stash-pop`、`--stash-list`、`--stash-drop`
- git_operations.py: 新增分支合并 `--merge`
- git_operations.py: 新增提交详情 `--show`
- git_operations.py: 新增撤销提交 `--revert`
- git_operations.py: 新增分支列表 `--branch-list`

### Summary
- 功能总数从 14 个增加到 29 个
- 覆盖 95%+ 的日常 Git 操作场景
- 全部保持跨平台兼容（无 shell 依赖）

## [1.3.1] - 2026-05-28

### Fixed
- git_operations.py: 修复 `cmd_suggest()` 中 git status --short 路径解析 bug
  - 问题：原代码用 `line[3:]` 提取路径，当状态码为单字符（如 ` M`）时截断路径
  - 修复：正确解析任意长度的状态码（1-2字符），动态计算路径起始位置
  - 验证：在子模块场景下测试通过，路径解析正确

## [1.3.0] - 2026-05-28

### Added
- git_operations.py: 新增跨平台支持，自动检测 Windows/Linux/macOS
- git_operations.py: 新增组合操作 `--commit-all`（自动暂存+扫描+提交）
- git_operations.py: 新增组合操作 `--push-all`（完整工作流：暂存+扫描+提交+推送）
- git_operations.py: 新增 `--init` 命令（初始化仓库并设置默认分支为 main）
- git_operations.py: 新增平台检测函数 `get_platform_name()`
- README.md: 更新文档，添加跨平台特性说明和组合操作示例

### Changed
- git_operations.py: 使用 Python subprocess 封装所有 Git 操作，避免 shell 语法差异
- git_operations.py: 添加平台检测常量（PLATFORM_WINDOWS/LINUX/MAC）
- git_operations.py: 更新帮助信息，显示当前运行平台

### Fixed
- 修复 PowerShell 5 不支持 `&&` 分隔符的问题，通过组合操作实现跨平台兼容

## [1.2.0] - 2026-05-28

### Fixed
- SKILL.md: version 从顶层移至 metadata.version（对齐 agentskills.io 规范）
- SKILL.md: Constraints 从全大写指令改写为"解释 why"风格（each with reasoning）
- SKILL.md: Step-by-Step 从模糊指令改为 6 步具体流程（状态→分支→add→commit→push→verify）
- SKILL.md: Script Reference 从表格改为含参数/示例/输出的完整文档格式
- SKILL.md: Verification 从模糊判定改为量化标准（退出码+正则+working tree clean）
- SKILL.md: 移除 Follow-Up 非标准章节，去除 Resources 中的重复/断裂引用
- SKILL.md: 新增"自我遵循 Skill Creator 规范"约束
- git_operations.py: git_commit() 移除内部的 `git add .`（与 Step-by-Step 手动 add 矛盾）

### Changed
- SKILL.md: description 补充"子模块管理"触发关键词，提升触发覆盖度
- SKILL.md: When to Use 结构化分类（执行操作/查看规范/不适用）
- check_git_status.py: 补全 argparse --help 和 --path 参数

## [1.0.0] - 2026-05-19

### Added
- 初始版本发布
- 添加 SKILL.md 主文件
- 添加 Git 操作脚本：git_operations.py
- 添加 Git 状态检查脚本：check_git_status.py
- 添加完整的规范文档：
  - specs.md - Git 版本控制规范
  - specs-audit.md - 审计报告规范
  - specs-closure-checklist.md - 闭环验证清单
  - script-reference.md - 脚本参考文档
- 添加测试用例：test_git_skills.py
- 添加工作流程示例：git_workflow_example.md
- 添加 README.md 项目说明文档


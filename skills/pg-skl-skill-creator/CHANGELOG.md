# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

### Added
- 添加强制目录结构规范（scripts/、references/、tests/、assets/）
- 添加必需文件规范（scripts/script-reference.md、references/specs.md、tests/test_*.py）
- 添加 assets/data/audit_reports/ 目录存放审计报告
- 添加 assets/examples/ 目录存放示例文档
- 添加 assets/templates/、assets/media/、assets/libs/、assets/bin/ 按需目录
- 添加 requirements.txt 依赖声明文件
- 创建 scripts/script-reference.md 脚本参考文档
- 创建 tests/test_skill_creator.py 测试脚本
- 添加示例文件位置检查（references/ 不应包含示例文件）
- 添加 BOM 字符检测（U+FEFF）

### Changed
- 更新 specs.md 完善目录结构规范和约束边界
- 更新 specs.md 添加文档分离原则和内容边界约束
- 更新 specs.md 添加文件类型与目录映射表
- 更新 audit_engine.py 支持新的强制目录检查
- 更新 audit_engine.py 修复 docstring 检测逻辑（支持 shebang 和编码声明）
- 更新 audit_engine.py 修复 open() 编码检测逻辑（只检测未指定编码的情况）
- 更新 audit_engine.py 添加示例文件位置检查
- 更新 audit_engine.py 添加 BOM 字符检测
- 更新 audit_engine.py 添加测试脚本位置检查（不应放在 scripts/）
- 更新 create_skill.py 创建符合新规范的目录结构
- 更新 fix_skill.py 修复缺失的必需目录和文件
- 更新 README.md 反映新的目录结构
- 修复脚本的控制台编码问题
- 移动 skl-example.md 从 references/ 到 assets/examples/
- 成功审计并修复 memory-management 技能（从 45/100 提升到 100/100）

### Renamed
- `skill-creator/` → `pg-skl-skill-creator/`（符合 pg-skl- 前缀命名规范）
- `test_skill-creator.py` 删除（与 test_skill_creator.py 重复且命名不规范）
- skill-protocol.md → specs.md（核心协议规范）
- audit-specs.md → specs-audit.md（审计报告规范）
- closure-checklist.md → specs-closure-checklist.md（闭环验证清单）

### Removed
- `scripts/__pycache__/` 及 `.pyc` 文件（project_rules 禁止提交）

## [3.7.0] - 2026-04-26

### Added
- 支持 Skill Protocol v3.7.0（组织增强版）
- 添加强制闭环验证
- 添加全量测试强制要求

## [3.50] - 2026-04-25

### Added
- 支持 Skill Protocol v3.50

## [1.0.0] - 2026-04-01

### Added
- 初始版本创建
- 基础功能实现
---
name: wl-skl-compliance-checker
description: "WHEN 需要检查项目是否符合 工程规范 THEN 使用此 Skill，自动进行编码检查、命名检查、脚本规范检查、文件编码检查等，生成详细合规报告"
license: Apache-2.0
platforms: [windows, linux, macos]
metadata:
  version: "1.0.0"
  hermes:
    tags: [quality, audit, compliance, 本工程]
    category: infrastructure
    difficulty: medium
    requires_toolsets: [python_executor, filesystem]
---

# 工程合规检查器

## When to Use
- 需要检查项目是否符合 工程规范时
- 编码提交前进行预检查时
- CI/CD 流程中进行合规验证时

## Overview
自动检查项目是否符合 本体系的各项规范，包括：
- 脚本规范检查（Python >= 3.12、shebang、PEP 8 等）
- 命名规范检查
- 文件编码检查（UTF-8 without BOM）
- 目录结构检查
- 中文优先原则检查

## Step-by-Step Instructions
1. **准备环境**：确保项目目录符合要求
2. **运行检查**：执行 `python scripts/check_compliance.py` 进行全维度合规扫描
3. **查看报告**：阅读生成的合规报告
4. **修复问题**：根据报告中的建议修复违规项
5. **重新验证**：再次运行 `python scripts/check_compliance.py` 确认修复

## Constraints & Boundaries
- 检查器是只读工具，不会自动修复违规项
- 所有检查必须基于 本工程.md 中的规范定义
- 报告生成后必须人工审核确认

## Verification
- 检查脚本成功运行无错误
- 生成的报告包含完整检查项
- 所有高优先级违规都被识别

## Script Reference

### check_compliance.py

执行完整的合规检查，包括编码检查、命名检查、脚本规范检查等，生成详细合规报告。

**参数：**
- `--target`：项目目录路径（必填）
- `--output`：报告输出路径（可选）

**示例：**
```bash
python scripts/check_compliance.py --target . --output compliance_report.md
```

**输出：**
- 控制台输出合规检查结果（错误、警告、提示）
- 可选：生成 Markdown 格式的合规报告
- 退出码：0 = 无错误，1 = 有错误

## Resources
- [本项目标准规范](../../本工程.md)

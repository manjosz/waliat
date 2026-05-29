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
- 脚本规范检查（Python >= 3.14、shebang、PEP 8 等）
- 命名规范检查
- 文件编码检查（UTF-8 without BOM）
- 目录结构检查
- 中文优先原则检查

## Step-by-Step Instructions
1. **准备环境**：确保项目目录符合要求
2. **注入相关知识**（可选）：运行 `python scripts/inject_knowledge.py --keywords "cpp streaming"` 从 knowledge/ 检索与任务相关的知识文档，结果可作为 LLM 上下文
3. **运行检查**：执行 `python scripts/check_compliance.py --target .` 进行全维度合规扫描
4. **查看报告**：阅读生成的合规报告
5. **修复问题**：根据报告中的建议修复违规项
6. **重新验证**：再次运行 `python scripts/check_compliance.py` 确认修复

## Constraints & Boundaries
- 检查器是只读工具，不会自动修复违规项
- 所有检查必须基于项目规范定义
- 报告生成后必须人工审核确认
- 知识注入（inject_knowledge）是可选的前置步骤，仅在需要领域知识时执行

## Verification
- 检查脚本成功运行无错误
- 生成的报告包含完整检查项
- 所有高优先级违规都被识别

## Script Reference

### check_compliance.py

执行完整的合规检查，包括编码检查、命名检查、脚本规范检查等，生成详细合规报告。

**参数：**
- `--keywords`：检索关键词，空格分隔（必填）
- `--knowledge-dir`：knowledge/ 目录路径（可选，自动检测）
- `--max-results`：最大返回文档数（默认 5）
- `--max-lines`：每篇文档最大摘要行数（默认 15）

**示例：**
```bash
python scripts/inject_knowledge.py --keywords "rtmp cpp streaming"
python scripts/inject_knowledge.py --keywords "srs" --max-results 3
python scripts/inject_knowledge.py --keywords "memory management" --max-lines 10
```

**输出：**
- 结构化知识上下文（Markdown），可直接注入 LLM 提示词
- 包含匹配文档的路径、标签、匹配分和内容摘要
- 退出码：0 = 有匹配，1 = 无匹配
- 纯 Python 标准库，跨平台可用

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
- 项目规范：AGENTS.md §§9-13
- 目录规则：rules/project_rules.md §2

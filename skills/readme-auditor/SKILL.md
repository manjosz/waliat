---
name: readme-auditor
description: "WHEN 需要创建或审计 README.md 文档 THEN 使用本技能确保符合标准规范，生成审计报告并提供优化建议"
version: 1.0.0
author: LNS Architect
license: Apache-2.0
platforms: [windows, linux, macos]

metadata:
  hermes:
    tags: [readme, audit, documentation, quality]
    category: infrastructure
    difficulty: medium
    requires_toolsets: [filesystem, terminal]
    related_skills: []
---

# README文档审计专家 (readme-auditor)

## When to Use
- 需要创建标准化的 README.md 文档时
- 需要审计现有 README.md 是否符合规范时
- 需要生成 README 审计报告时
- 需要获取 README 优化建议时

## Overview
提供 README.md 文档的创建和审计能力，确保文档符合标准规范，帮助用户创建高质量的项目说明文档。

## Step-by-Step Instructions
1. 解析输入参数和配置
2. 验证输入数据格式
3. 执行对应的操作（创建/审计 README）
4. 生成审计报告或创建文档
5. 返回操作状态和结果

## ⚠️ CRITICAL: Constraints & Boundaries
- **必须**使用 UTF-8 编码
- **必须**使用 GFM (GitHub Flavored Markdown) 格式
- **约束**审计得分需达到 100/100 才算通过
- **禁止**创建不符合规范的 README 文档

## Capabilities

| Scenario | Action | Resource/Script |
| :--- | :--- | :--- |
| **创建 README** | 基于标准模板生成 README.md 文档 | `scripts/create_readme.py` |
| **审计 README** | 检查 README.md 是否符合规范并生成审计报告 | `scripts/audit_readme.py` |
| **获取规范** | 查看 README.md 标准规范 | `references/specs.md` |

## Verification
- 操作返回码为 0（成功）
- 输出文件存在且格式正确
- 无错误信息输出
- 审计报告生成完整

## Script Reference

| 脚本名 | 功能 |
|--------|------|
| `audit_readme.py` | 审计 README.md 文件 |
| `create_readme.py` | 创建标准 README.md 文件 |

## Resources
- [技能规范（唯一真理源）](references/specs.md)
- [审计规范](references/specs-audit.md)
- [闭环验证检查清单](references/specs-closure-checklist.md)
- [脚本参考文档](references/script-reference.md)

## Follow-Up
- 根据审计报告确认任务完成
- 如需进一步优化，请提供更多信息
- 定期运行审计确保文档质量

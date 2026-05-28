---
name: wl-skl-doc-readme-auditor
description: "WHEN 需要创建或审计 README.md 文档 THEN 使用本技能确保符合标准规范，生成审计报告并提供优化建议"
author: LNS Architect
license: Apache-2.0
platforms: [windows, linux, macos]

metadata:
  version: "2.0.0"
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
提供 README.md 文档的创建和审计能力，确保文档符合 README Auditor Specification v2.0.0 标准，帮助用户创建高质量的项目说明文档。

**标准规范**：
- 36 项检查项，100 分满分
- 通过标准：>=85分 且 无违规项 且 自检清单>=3/5

## Step-by-Step Instructions

### 创建 README.md
```bash
python scripts/create_readme.py <项目名称> <项目描述> [特性1] [特性2] ...
```

### 审计 README.md
```bash
python scripts/audit_readme.py <README.md 文件路径>
```

## ⚠️ CRITICAL: Constraints & Boundaries

### 基本属性（必须遵守）
- **必须**使用 UTF-8 编码（without BOM）
- **必须**使用 GFM (GitHub Flavored Markdown) 格式
- **必须**位于项目根目录（不得在 docs/、doc/ 等子目录）
- **必须**文件名为 `README.md`（全大写）

### 严格边界（禁止越界）
- ❌ 禁止详细 API 文档（应放在 docs/api.md）
- ❌ 禁止更新日志（应放在 CHANGELOG.md）
- ❌ 禁止长篇教程（超过 5 步骤应移至 docs/tutorials/）
- ❌ 禁止内部团队信息
- ❌ 禁止过时信息
- ❌ 禁止冗长无关内容

### 审计通过标准
- **必须**达到 85/100 以上
- **禁止**有任何"严格边界"违规
- **必须**通过 30 秒自检清单（至少 3/5）

## Capabilities

| Scenario | Action | Resource/Script |
| :--- | :--- | :--- |
| **创建 README** | 基于标准模板生成 README.md 文档 | `scripts/create_readme.py` |
| **审计 README** | 检查 README.md 是否符合规范并生成审计报告 | `scripts/audit_readme.py` |
| **获取规范** | 查看 README.md 标准规范 | `references/specs.md` |

### 审计评分结构

| 类别 | 分值 | 检查项数 |
|------|------|----------|
| 基本属性 | 20 | 5 |
| 核心内容结构 | 45 | 15 |
| 严格边界 | 20 | 6（每违一项-3分） |
| 加分项 | 10 | 5 |
| 自检清单 | 5 | 5 |
| **总计** | **100** | **36** |

### 评分等级

| 等级 | 分数范围 | 说明 |
|------|----------|------|
| 优秀 (A) | 95-100 | 完全符合标准，可直接发布 |
| 良好 (B) | 85-94 | 符合标准，有少量改进空间 |
| 一般 (C) | 70-84 | 基本符合，有明显改进空间 |
| 需改进 (D) | 50-69 | 部分符合，需要较大改进 |
| 不合格 (F) | 0-49 | 不符合标准，禁止发布 |

## Verification

- 操作返回码为 0（成功）
- 输出文件存在且格式正确
- 无错误信息输出
- 审计报告生成完整
- 审计得分 >= 85
- 无违规项
- 自检清单 >= 3/5

## Script Reference

| 脚本名 | 功能 | 覆盖标准 |
|--------|------|----------|
| `audit_readme.py` | 审计 README.md 文件 | 100% 覆盖 specs.md |
| `create_readme.py` | 创建标准 README.md 文件 | 符合 specs.md 模板 |

## Resources

- [技能规范（唯一真理源）](references/specs.md)
- [审计规范](references/specs-audit.md)
- [闭环验证检查清单](references/specs-closure-checklist.md)
- [脚本参考文档](references/script-reference.md)

## Follow-Up

- 根据审计报告确认任务完成
- 如需进一步优化，请提供更多信息
- 定期运行审计确保文档质量

## 自检清单（30秒测试）

发布前确认：
- [ ] 这个项目是做什么的？解决了什么问题？（一句话价值主张）
- [ ] 我怎么快速把它安装并跑起来？（快速上手章节）
- [ ] 项目当前状态如何？（状态标注）
- [ ] 我去哪里找到更详细的文档或 API？（文档链接）
- [ ] 示例代码是否可直接复制运行？（可用示例代码）

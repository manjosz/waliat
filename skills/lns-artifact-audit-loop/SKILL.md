---
name: lns-artifact-audit-loop
description: WHEN 需要审计文档或代码的合规性 THEN 运行此 Skill 以检查 CBS 标准符合度。
---

# LNS 产物闭环审计器

## Overview
本 Skill 用于**执行** LNS 体系的审计标准。它不定义标准，而是作为标准的执行器，确保所有大模型产物（文档、代码、Agent定义等）符合工程化合规标准。

## Index
本 Skill 严格遵循以下 SSOT（唯一事实来源）：
- **[CBS-大模型产物审计](../../../rules/baselines/大模型规范/CBS-大模型产物审计.md)**
  - 定义了 100 分评分标准。
  - 定义了反幻觉与事实约束。
  - 定义了闭环评审迭代流程。
  - 定义了强制质量约束与关键要素。

## Capabilities
- **输入**: 任意 Markdown 文件或代码目录。
- **输出**: 符合 SSOT 定义的审计报告 (Score, Issues, Fixes)。
- **执行**: 调用 `scripts/audit_cbs.py` 进行静态扫描。

## Acceptance
本 Skill 自身的验收标准遵循 `CBS-Agent-Skill` 规范。
- **功能**: 能准确识别缺失强制要素的文档并返回 0 分。
- **输出**: 审计结果必须包含具体的违规项和修复建议。

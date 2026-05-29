---
name: wl-skl-migration
description: "WHEN 需要将现有项目迁移到 工程规范 THEN 使用此 Skill，包含审计评估、违规识别、分批迁移、验证等完整流程"
license: Apache-2.0
platforms: [windows, linux, macos]
metadata:
  version: "1.0.0"
  hermes:
    tags: [migration, refactor, 本工程]
    category: infrastructure
    difficulty: medium
    requires_toolsets: [python_executor, filesystem]
---

# 本项目迁移器

## When to Use
- 需要将现有项目迁移到 工程规范时
- 项目重构以符合标准时

## Overview
提供完整的项目迁移流程，包括：
- 审计评估：识别项目不符合规范的地方
- 违规分类：按优先级（P0/P1/P2）分类违规项
- 分批迁移：提供分批迁移计划
- 验证：每批迁移后验证合规性
- 例外申请：记录无法立即修复的违规项

## Step-by-Step Instructions
1. **评估阶段**：运行 `python scripts/audit_project.py --target <dir>` 生成审计报告
2. **规划阶段**：运行 `python scripts/plan_migration.py <report>` 根据报告制定迁移计划
3. **执行阶段**：分批迁移，每批后运行合规检查
4. **例外处理**：记录无法立即修复的违规并申请例外
5. **验证阶段**：所有违规修复或申请例外，运行完整 CI

## Constraints & Boundaries
- **迁移必须分批进行，每批后验证**——单次大规模迁移风险高，发现问题后回滚成本大；分批执行可控制每批的影响范围
- **例外申请必须记录并符合工程例外机制**——未记录的例外会变成历史遗留问题，后续无人知晓当初为什么跳过
- **重大结构变更必须备份后进行**——不可逆的结构变更一旦出错，没有备份将无法恢复

## Verification
- 审计报告准确识别所有违规项
- 迁移计划合理且优先级正确
- 最终状态：违规修复或例外申请完成
- CI 检查完整通过

## Script Reference

### audit_project.py

审计项目是否符合工程规范，生成违规报告。

**参数：**
- `--target`：项目目录路径（必填）
- `--output`：报告输出路径（可选）

**示例：**
```bash
python scripts/audit_project.py --target . --output audit_report.md
```

**输出：**
- 控制台输出审计结果
- 可选：生成 Markdown 格式的审计报告

---

### plan_migration.py

根据审计报告生成分批迁移计划。

**参数：**
- `--report`：审计报告路径（必填）
- `--batch-size`：每批处理的违规数量（可选，默认：5）
- `--output`：计划输出路径（可选）

**示例：**
```bash
python scripts/plan_migration.py --report audit_report.md --batch-size 5 --output migration_plan.json
```

**输出：**
- 控制台输出迁移计划
- 可选：生成 JSON 格式的迁移计划文件

## Resources
- [本项目标准规范](../../AGENTS.md)
- [wl-skl-compliance-checker](../wl-skl-compliance-checker/)

---
name: wl-skl-subagent-creator
description: "WHEN 创建 Sub Agent 目录结构、审计 Sub Agent 合规性、修复 Sub Agent 结构问题、CI/CD 批量质量门禁 THEN 按 Agent 规范执行全生命周期管理"
license: MIT
compatibility: Windows, Linux, macOS
allowed-tools: Bash Read Write
metadata:
  version: 2.0.0
  tags: [agent, audit, create, fix, ci-cd, compliance]
---

# Sub Agent 生成与审计器

## When to Use

**适用场景**：
- 创建新的 Agent 角色目录结构时（"新建 Agent""初始化 Agent"）
- 检查 Agent 是否符合 Agent 规范时（"审计 Agent""Agent 合规检查"）
- 修复 Agent 存在的结构问题时（"修复 Agent""Agent 不合规"）
- Git 提交前或发布前进行质量门禁时（"CI/CD 检查""批量审计"）

**不适用场景**：
- 修改 Agent 的业务逻辑内容（应直接编辑 AGENTS.md）
- 管理 Agent 记忆体（应使用 wl-skl-memory-management Skill）
- 创建 Skill（应使用 wl-skl-skill-creator Skill）

## Overview

管理 Agent 全生命周期，确保符合 Agent 规范。强制使用记忆管理 Skill，审计判断由 LLM 完成，脚本仅负责目录扫描和文件读写等调度操作。

## Step-by-Step Instructions

### 场景 A：创建 Agent

1. **验证名称**：运行 `python scripts/create_agent.py --validate <name>` 检查名称合规性
2. **创建目录结构**：运行 `python scripts/create_agent.py --create <name>` 生成 Agent 目录 + 必需文件模板
3. **LLM 填充内容**：根据用户需求填充 AGENTS.md 的业务逻辑内容
4. **写入** AGENTS.md 中 Skills 章节必须引用 wl-skl-memory-management
5. **输出**创建统计（文件数 + 目录数）和下一步操作指引

### 场景 B：审计 Agent

1. **定位并扫描**：运行 `python scripts/audit_agent.py --target <agent-name>` 扫描目录结构并识别缺失项
2. **读取** AGENTS.md 内容，提取 YAML frontmatter 和章节结构
3. **LLM 审计**：检查命名规范、frontmatter 完整性、必需章节、代码块禁止、链接有效性
4. **根据** Agent 名称/内容匹配专业领域专家，执行专项分析
5. **生成**审计报告（评分 + 通过项 + 失败项 + 改进建议），写入 `assets/data/audit_reports/`

### 场景 C：修复 Agent

1. **读取**审计报告，提取失败项和改进建议
2. **确认**每项修复的可行性（自动修复 / 需人工确认 / 无法自动修复）
3. **自动修复**：运行 `python scripts/fix_agent.py --fix <agent-name> <issue-list>` 处理可自动修复项
4. **提示**需人工确认项：禁止目录处理、内容归并、记忆体初始化
5. **输出**修复结果摘要（已修复项 + 待人工处理项）

### 场景 D：CI/CD 批量审计

1. **批量扫描**：运行 `python scripts/ci_check.py --scan` 扫描 `agents/` 目录下所有 Agent
2. **汇总结果**：运行 `python scripts/ci_check.py --report` 生成汇总统计
3. **逐个**执行 LLM 审计流程（场景 B）
4. **输出**汇总报告，返回退出码（0=全部通过，1=存在失败）

## Constraints & Boundaries

- **闭环强制**：操作完成后必须执行验证，审计报告评分 100 分才算完成
- **SSOT**：Agent 规范的唯一来源是 `references/specs.md`，所有判断以此为准
- **脚本纯调度**：脚本仅负责目录扫描和文件读写，审计判断由 LLM 完成
- **内容归属**：约束写入位置遵循"执行时挡路→SKILL.md，审计时对照→specs.md"（详见 specs.md §3.4）
- **必须**使用 wl-skl-memory-management Skill 管理 Agent 记忆体
- **禁止** Agent 目录包含 `data/` 目录
- **禁止** AGENTS.md 中包含可执行代码块

## Verification

- **创建**：目标 Agent 目录存在且包含 AGENTS.md + README.md + CHANGELOG.md；AGENTS.md Skills 章节包含 wl-skl-memory-management 引用
- **审计**：审计报告覆盖 100% 评分项；报告文件存在于 `assets/data/audit_reports/`
- **修复**：自动修复项 100% 执行完毕；待人工处理项明确列出
- **CI/CD**：所有 Agent 目录均已审计；退出码正确（0 或 1）

## Script Reference

| 脚本 | 功能 | 参数 | 示例 |
|------|------|------|------|
| `create_agent.py` | 创建 Agent 目录结构 | `name`（必须）, `--title`, `--desc`, `--author` | `python create_agent.py my-agent --title "My Agent" --desc "描述"` |
| `audit_agent.py` | 扫描 Agent 并输出结构数据 | `agent_path`（必须）, `--report-dir`, `--json` | `python audit_agent.py agents/my-agent --json` |
| `fix_agent.py` | 修复 Agent 结构问题 | `--target`（必须）, `--dry-run`, `--batch` | `python fix_agent.py --target agents/my-agent --dry-run` |
| `ci_check.py` | 批量审计 agents/ 目录 | `[root_dir]`（可选，默认项目根目录） | `python ci_check.py /path/to/project` |

**输出格式**：`--json` 参数输出 JSON 格式到 stdout；默认输出人类可读文本。

## Resources

- [Agent 规范](references/specs.md)
- [审计评分细则](references/specs-audit.md)

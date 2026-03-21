---
name: agent-skill-construction-protocol
description: 定义 Agent Skill 全生命周期工程规范，确保零幻觉与可执行性。
license: Apache-2.0
compatibility: LNS v3.0+
metadata:
  version: 3.24
  author: LNS Maintainer
---

# Agent Skill 构建元协议

## Overview

本协议定义 Agent Skill 的全生命周期工程规范，从目录结构、文档编写到验收审计，建立可执行、可验证的标准体系。

**适用场景**: Create (创建) / Modify (修改) / Audit (审计) / Upgrade (升级) Skill

---

## 1. 目录结构 (Directory Structure)

### 1.1 标准结构

```
{skill-name}/
├── SKILL.md          # [Required] Skill 定义入口
├── scripts/          # [Tools] Python 可执行脚本
├── references/       # [Knowledge] 参考文档、标准
├── assets/           # [Materials] 模板、示例、静态数据
├── setup/            # [Optional] 安装/部署脚本（允许放代码）
└── tests/            # [Optional] 测试用例和测试脚本
```

### 1.2 目录边界（强制）

| 目录 | 用途 | 允许 | 禁止 |
|:---|:---|:---|:---|
| **SKILL.md** | 定义入口 | 元数据、使用说明 | 代码、数据文件 |
| **scripts/** | 可执行脚本 | **仅 Python (.py)** | Shell/Batch/PowerShell |
| **references/** | 参考知识 | Markdown 文档 | 可执行代码 |
| **assets/** | 静态资源 | 模板、示例、配置 | 可执行代码、敏感数据 |
| **setup/** | 安装/部署 | 配置文件、安装脚本、Python 代码 | 敏感数据 |
| **tests/** | 测试用例 | Python 测试脚本、测试数据 | 敏感数据 |

### 1.3 脚本规范（强制）

**必须**:
- ✅ Python >= 3.14
- ✅ 脚本头部: `#!/usr/bin/env python3`
- ✅ 使用标准库或 requirements.txt 声明依赖

**禁止**:
- ❌ Shell/Batch/PowerShell 脚本

---

## 2. SKILL.md 规范

### 2.1 元数据 (Front Matter)

```yaml
---
name: skill-id-kebab-case        # [Required] kebab-case 英文
description: WHEN <场景> THEN <动作>  # [Required] 中文
disabled: false
---
```

### 2.2 语言规范（强制）

| 元素 | 要求 |
|:---|:---|
| H1 标题 | 中文 |
| description | 中文，`WHEN...THEN` 格式 |
| 章节标题 | 英文 (`## Overview`, `## Workflow`) |
| 正文内容 | 中文 |

### 2.3 结构模板

```markdown
# {技能名称}

## Overview
[1-2 句描述功能，禁止自我指涉]

## Capabilities / Workflow
| Scenario | Action | Script |
| :--- | :--- | :--- |
| **场景A** | 动作描述 | `scripts/a.py` |

## Constraints
1. **SSOT**: [标准引用] 是唯一真理源。

## Resources
- **Scripts**: [scripts/README.md](scripts/README.md)
- **Standards**: [references/README.md](references/README.md)

## Verification
验证标准: [CBS-大模型输出质量审计标准](../../../rules/baselines/大模型规范/CBS-大模型输出质量审计标准.md)
```

### 2.4 技能模式

| 模式 | 适用场景 | 结构 |
|:---|:---|:---|
| **Workflow** | 复杂闭环任务 | Overview → Workflow → Checklist |
| **Task-Based** | 工具集合 | Overview → Capabilities → Usage |
| **Reference** | 知识检索 | Overview → Index → Query Rules |

---

## 3. 质量审计标准

### 3.1 三维度检查

| 维度 | 权重 | 检查项 | 致命伤 |
|:---|:---:|:---|:---|
| **A. 幻觉诱发风险** | 40% | 概念/路径显式定义、无模糊词、引用可验证、有边界条件 | 未定义实体、无效引用 |
| **B. 潜在风险 & Bug** | 30% | 逻辑一致、条件明确、无安全隐患、覆盖边缘Case | 逻辑矛盾、安全隐患 |
| **C. LLM 友好度** | 30% | 结论前置、结构化、精确无歧义、简洁高密度 | 大段纯文本、信息散落 |

### 3.2 评分规则

```
总分 = (A × 0.4) + (B × 0.3) + (C × 0.3)
```

| 等级 | 分数 | 处理 |
|:---|:---:|:---|
| 优秀 | 85-100 | 可直接发布 |
| 可接受 | 60-84 | 小修后发布 |
| 需重写 | <60 | 必须重构 |

### 3.3 Skill 特定检查

| 维度 | 权重 | 检查项 |
|:---|:---:|:---|
| **Context Hygiene** | 30% | 无废话元数据、无叙述章节、description 格式正确 |
| **Directory Structure** | 20% | 仅含 scripts/references/assets、命名规范 |
| **Anti-Hallucination** | 30% | 相对路径引用、Scenario Mapping 表格 |
| **Code & Verify** | 20% | Python 优先、Pre-Review 执行 |

### 3.4 审计报告

**必填字段**:
```yaml
---
audit_target: "skills/skill-name/SKILL.md"
total_score: 92
status: PASS
timestamp: "2026-02-15T10:00:00+08:00"
---
```

**存放路径**: `{wali-lns}/records/audit_reports/`

**命名规范**: `审计报告_{skill-name}_{日期}.md`

---

## 4. Context Hygiene 原则

1. **No Fluff**: 禁止 Author/Version/History 等无用元数据（仅允许在 Front Matter）
2. **No Narrative**: 禁止 Purpose/Background 等叙述性章节
3. **Relative Paths**: 所有引用使用相对路径
4. **Scenario Mapping**: 使用表格明确上下文，禁止模糊推荐

---

## 5. 数据存储规范

所有 Skill 持久化存储**必须**使用 PostgreSQL，通过 `skl-agents-memory` Skill 访问。

**禁止**: JSON 文件存储、SQLite、直接文件操作

**参考**: [CBS-Agent-Memory.md](./CBS-Agent-Memory.md)

---

## 6. 版本记录

| 版本 | 日期 | 变更 |
|:---|:---|:---|
| v3.24 | 2026-02-15 | 轻量化重构，删除冗余叙述，保留 skill-creator 必需规范 |
| v3.23 | 2026-02-12 | 引入 CBS-大模型输出质量审计标准 |
| v3.22 | 2026-02-11 | Context Hygiene 原则，4 种 Skill Patterns |

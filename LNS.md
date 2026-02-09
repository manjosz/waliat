---
name: engineering-system-standard
description: LNS (LLM-Native Standards) 体系的底层“操作系统”规范，定义目录结构、命名规范、合规审计标准与自检流程。
license: Apache-2.0
compatibility: LNS v3.0+
compliance: core-baselines/CBS-大模型生成质量与合规审计规范.md
metadata:
  version: 1.4
  author: LNS Architect
  status: Published
---

# LNS 体系总纲 (LNS Constitution) v1.4

> **定位**: LNS (LLM-Native Standards) 体系的底层“操作系统”规范与最高宪法。
> **功能**: 定义目录结构、命名规范、合规审计标准与自检流程。
> **强制约束**: 所有 LNS 项目必须以此为工程根基。

---

# Part 0: 定义与愿景 (Definition & Vision)

## 0.1 什么是 LNS？
**LNS (LLM-Native Standards)** 是一套专为 **大语言模型 (LLM)** 与 **人类工程师** 高效协作而设计的 **工程化标准协议栈**。
它不是简单的文档集合，而是一个 **“中间件” (Middleware)**，位于人类模糊的自然语言意图与机器精确的代码执行之间，通过 **结构化上下文 (Structured Context)** 与 **声明式约束 (Declarative Constraints)** 来确保交付质量。

## 0.2 起源背景 (Origin & Background)
随着 GitHub Copilot, Cursor, Trae 等 AI 辅助编程工具的普及，软件工程进入了 **AI-Native** 时代。然而，工程团队面临着严重的 **“最后一公里” (Last Mile)** 问题：
1.  **AI 能力的不可控**: 模型具备强大的编码能力，但缺乏对项目整体架构、隐式规范和业务背景的深刻理解。
2.  **上下文窗口限制**: 即使 Context Window 越来越大，向模型灌输海量非结构化文档依然会导致注意力分散 (Attention Dilution) 和理解偏差。
3.  **人类意图的模糊性**: 工程师习惯于口语化、模糊的指令（如“优化一下性能”），而机器需要精确的量化指标。

## 0.3 解决的核心痛点 (Core Pain Points Solved)
LNS 旨在彻底解决以下四大工程痛点：
1.  **幻觉 (Hallucination)**:
    -   *痛点*: 模型喜欢臆造不存在的 API、版本号或参数。
    -   *解法*: 通过 `LNS-Compliance-Guard` 强制注入 **反幻觉审计** 与 **单一真理源引用**。
2.  **上下文丢失 (Context Missing)**:
    -   *痛点*: 多轮对话后，模型忘记了项目核心架构或隐式约束。
    -   *解法*: 提供 **高密度、结构化** 的 CBS (Core Baselines) 文档，确保模型在有限窗口内获取最高价值的上下文。
3.  **不可维护 (Unmaintainable)**:
    -   *痛点*: AI 生成的代码风格迥异，缺乏统一标准，导致代码库迅速腐化。
    -   *解法*: 建立 **What-Only** 的静态工程标准，强制 AI 遵循统一的命名、架构与设计模式。
4.  **非标准化交付 (Non-Standard Delivery)**:
    -   *痛点*: 同样的任务，不同模型或不同时间的输出结果千差万别。
    -   *解法*: 定义严格的 **输出模板 (Templates)** 与 **验收评分卡 (Scorecard)**，实现流水线式的标准化交付。

## 0.4 设计初衷 (Design Purpose)
LNS 的设计初衷是 **让大模型不仅是“超级实习生”，更成为“资深架构师”**。
通过将资深工程师的 **判断力 (Judgment)**、**决策树 (Decision Tree)** 和 **最佳实践 (Best Practices)** 固化为 LNS 文档，我们赋予了 AI 模型以下能力：
-   **拒绝盲从**: 能够识别并拒绝人类不合理的模糊指令。
-   **主动纠错**: 在生成代码前，先进行架构审计与风险评估。
-   **对齐标准**: 确保每一行生成的代码都符合团队最高工程标准。

## 0.5 核心愿景 (Core Vision)
**从模糊的人类意图 (Vague Intent) 到可执行的机器现实 (Executable Reality)。**
建立人机协作的 **通用语言 (Lingua Franca)**，实现 **Zero-Shot** 高质量交付。

---

# Part 1: 结构基准 (Structure Baseline)
> **Intent**: 定义物理存储规范与命名法则。

## 1.1 核心原则 (Core Principles)
1.  **机制与策略分离 (Separation of Mechanism and Policy)**:
    -   **策略 (Policy/What)**: CBS 文档仅定义静态标准、结构与验收模型。
    -   **机制 (Mechanism/How)**: 执行流程、生成指令与审计逻辑由 Skill/Agent 动态接管，严禁硬编码在标准文档中。
2.  **中文优先 (Chinese-First)**:
    -   在不影响工程工具（如 Git, CI/CD）兼容性的前提下，文件内容与命名推荐使用中文，以降低资深母语者的认知成本。
3.  **Kebab-case 风格**:
    -   **强制**: 目录名和文件名使用 **中划线 (-)** 连接。
    -   **LNS 一级目录**: 必须采用 **全小写 (lowercase)** + **Kebab-case** (e.g., `core-baselines`)。
    -   **特殊例外**: 遵循 `1.3 命名与归档规范` 中定义的特定命名格式（如 `CBS-{中文描述}.md`）。
4.  **单一真理 (Single Source of Truth)**:
    -   严禁重复定义，必须使用引用。
5.  **文件编码**:
    -   **强制**: **UTF-8 without BOM**。严禁使用 GBK 或 UTF-8 with BOM。
6.  **LNS 至上原则 (LNS Supremacy)**:
    -   **强制**: 任何针对 `standards/LNS` 目录下文档或文件的操作、优化与维护，**必须严格遵守** 本文档 (`LNS.md`) 中定义的标准、规范与约束。
    -   **记忆点**: `LNS.md` 是 LNS 体系的最高宪法，具有绝对的解释权与约束力。

## 1.2 标准目录树 (Standard Directory Structure)
仅一级目录强制全英文规范，其他目录推荐 Kebab-case。

```text
LNS/
├── LNS.md                         # [Core] 体系总纲 (本文档)
├── core-baselines/                # [Core] 核心基准与元协议 (Unified)
│   ├── CBS-Agent-Skill.md         # [Meta] Agent-Skill构建元协议
│   ├── CBS-大模型生成质量与合规审计规范.md         # [Audit] 最高审计标准
│   ├── CBS-SSRD.md                # [Workflow] SSRD全栈标准
│   ├── ...
├── templates/                     # [Tools] 标准化模板库
│   ├── PRD模板.md
│   ├── ...
├── knowledge-base/                # [Data] 知识库与背景资料
│   ├── 职责.md
│   ├── ...
└── scripts/                       # [Auto] 自动化脚本库 (可选)
    ├── rename-files.py
    ├── ...
```

## 1.3 命名与归档规范 (Naming & Filing)
| 文件类型 | 归档位置 | 命名规则 | 示例 |
| :--- | :--- | :--- | :--- |
| **总纲** | `LNS/` | `LNS.md` | `LNS.md` |
| **CBS基线** | `core-baselines/` | `CBS-{中文描述}.md` | `CBS-大模型生成质量与合规审计规范.md` |
| **模板** | `templates/` | `{中文描述}模板.md` | `PRD模板.md` |
| **知识库** | `knowledge-base/` | `{中文描述}.md` | `HTTP协议详解.md` |
| **脚本** | `scripts/` | `kebab-case.py` | `rename-files.py` |

---

# Part 2: 审计基准 (Audit Baseline)
> **Intent**: 定义“合规”的最高标准 (Meta-Protocol)。

## 2.1 核心哲学 (Core Philosophy)
**What-Only Principle**: 标准文档应仅关注“是什么”。
1.  **高内聚 (High Cohesion)**: 标准不依赖具体 Agent 实现，仅允许 CBS 间互相引用。
2.  **通用性 (Universality)**: 建立人机通用的工程规范，消除 AI 专用术语。
3.  **纯净度 (Purity)**: 严禁包含冗余的“系统指令”或 CoT 引导。

## 2.2 强制约束 (Mandatory Constraints)
1.  **反幻觉 (Anti-Hallucination)**:
    -   所有断言必须有出处 (Source)。
    -   严禁臆造版本号或参数。
2.  **拒绝模糊 (No Ambiguity)**:
    -   禁止 "适当"、"灵活" -> 转化为量化指标。
3.  **关键要素 (Mandatory Elements)**:
    -   文档必须包含: `0.1 Purpose`, `0.2 Problem Solved`, `0.3 When to Use`。
4.  **100分原则 (100-Point Rule)**:
    -   **Pass Line**: 100/100。
    -   任何 Fatal Error (如死链、伪造数据) = 0分。

## 2.3 文档能力标准 (Document Capability Standards)
位于 `core-baselines/` 的文档必须具备以下三大能力：
1.  **结构化定义 (Structured Definition)**:
    -   必须提供清晰的模型定义与 Markdown 结构模板。
2.  **审计与修复能力 (Audit & Remediation)**:
    -   必须定义清晰的“验收标准 (Scorecard)”和“违规案例 (Anti-Patterns)”。
3.  **认知可读性 (Cognitive Accessibility)**:
    -   结构扁平，低认知负荷，消除模棱两可的词汇。

---

# Part 3: 验收基准 (Acceptance Baseline)
> **Intent**: 具体的评分卡 (Scorecard)。

| 维度 | 权重 | 检查项 (Checklist) | 致命伤 |
| :--- | :--- | :--- | :--- |
| **结构合规** | 30% | - [ ] 目录/命名符合 Part 1<br>- [ ] 编码为 UTF-8 without BOM | - 目录混乱<br>- 命名含下划线<br>- 使用 GBK |
| **内容真实** | 40% | - [ ] 无幻觉 (有出处)<br>- [ ] 引用有效 (无死链) | - 伪造数据<br>- 引用无效 |
| **逻辑闭环** | 30% | - [ ] 无模糊词<br>- [ ] 具备 Prompt/Scorecard 能力 | - 逻辑断裂<br>- 无法执行 |

---

# Part 4: 优化与迁移基准 (Optimization Baseline)
> **Intent**: 修复非标资产。

## 4.1 诊断与修复 (Diagnose & Fix)
1.  **Scan**: 扫描全库文件。
2.  **Rename**: 将 `file_name.md` -> `file-name.md`。
3.  **Move**: 将散落文件归档至 `core-baselines/`, `templates/` 或 `knowledge-base/`。
4.  **Enrich**: 为缺失 `Purpose` 的文档自动生成补充章节。

## 4.2 脏数据清理 (Dirty Data Protocol)
-   **定义**: 未被引用的临时文件、空目录。
-   **动作**: 备份后强制删除。

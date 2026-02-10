---
name: llm-gen-quality-audit-standard
description: 定义大模型产品的“工程化合规标准”，确保从 AI 生成到人类使用的最后一公里交付质量。
license: Apache-2.0
compatibility: LNS v3.0+
metadata:
  version: 4.4
  author: LNS Maintainer
---

# CBS-大模型生成质量与合规审计规范 (CBS-LLM Generation Quality & Compliance Audit Specification) v4.4

> **Note**: 本文档是 LNS (LLM-Native Standards) 体系的**最高审计标准**，定义了所有 LNS 产出物的质量底线。
> **Standard**: 遵循 LNS v3.0 标准。

## 0. 标准概览 (Standard Overview)

### 0.1 核心目的 (Purpose)
本标准旨在定义大模型输出的“工程化合规标准”，确保从 AI 生成到人类使用的最后一公里交付质量。
**核心哲学**: **LLM-First, Human-Second (机器优先，人类其次)**。文档的结构、布局与格式必须首先服务于大模型的**阅读理解**与**高效分析**，以引导其输出高标准结果，其次才是人类的可读性。

### 0.2 解决的核心问题 (Problem Solved)
本协议致力于消除以下四大工程顽疾：
1.  **幻觉 (Hallucination)**: 消除臆造的参数、虚构的版本号及错误的引用。
2.  **模糊 (Ambiguity)**: 将“适当优化”、“高性能”等主观描述转化为可量化的工程指标。
3.  **冗余 (Redundancy)**: 剔除逻辑重复、正确的废话及低价值的填充内容。
4.  **非标 (Non-Compliance)**: 杜绝格式混乱、目录随意、命名不规范等非工程化行为。

### 0.3 适用场景 (When to Use)
本协议必须在以下场景中被**强制激活**：
1.  **生成前 (Pre-Generation)**: 编写 System Prompt 或 User Instruction 时，作为约束条件注入。
2.  **生成中 (During Generation)**: 模型进行自我思维链 (CoT) 推演时，作为实时纠错准则。
3.  **生成后 (Post-Generation)**: 自动化审查 (Automated Review) 或交叉验证 (Peer Review) 时，作为验收标准 (Scorecard)。
4.  **人工验收 (Human Review)**: 工程师对交付物进行最终 Sign-off 时的检查清单。

---

## 1. 强制约束 (Mandatory Constraints)

### 1.1 防幻觉与事实约束 (Anti-Hallucination)
1.  **基于事实 (Fact-Based)**:
    - 所有技术声明必须引用官方文档。
    - 禁止臆造版本号、参数或不存在的 API。
2.  **拒绝模糊 (No Vague Terms)**:
    - 严禁使用“适当”、“灵活”、“尽可能”、“最好”等主观词汇。
    - 必须转化为具体的阈值、枚举或逻辑判断 (If-Then)。
3.  **引用相关性 (Relevance Integrity)**:
    - **禁止盲目引用**: 引用必须包含明确的触发条件 (Trigger Condition)，即 `WHEN <Scenario> THEN READ <File>`。无条件的引用被视为“相关性幻觉”。
    - **禁止死链**: 引用路径必须真实存在且可访问。
4.  **存在性约束 (Existence Integrity)**:
    - **白名单目录**: 文档必须存储在 LNS 规定的标准目录（如 `references/`, `templates/`）中。任何位于非标目录（如根目录、`temp/`, `core-baselines/`）的文档被视为“存在性幻觉”（随时可能丢失），严禁生成。
5.  **完整性 (Completeness)**:
    - 列表、表格必须全量列举，禁止选择性省略。无法获取完整列表时必须显式标注。

### 1.2 语义理解优化 (Semantic Optimization)
1.  **结构化锁定**: 仅使用 H1-H3 标题，关键信息必须“字段化” (Field: Value)。
2.  **原子化原则**: 每个章节单一职责，支持独立检索 (RAG Friendly)。
3.  **中文优先**: 文件名、标题、注释必须优先使用中文（核心配置除外）。

### 1.3 冗余与精简 (Redundancy & Conciseness)
1.  **信息去重 (No Repetition)**:
    - 严禁在同一文档或相邻段落中重复表述相同的信息。
    - 引用替代复制：若信息已存在，使用引用链接，禁止复制粘贴。
2.  **拒绝啰嗦 (No Verbosity)**:
    - 剔除无实质内容的“正确的废话”（如“我们需要注意...”）。
    - 保持高信息密度：用最少的字数表达最精准的含义。
3.  **逻辑精简 (Logical Minimalism)**:
    - 步骤必须是最小必要集，删除非必要的中间环节。

### 1.4 LLM 优先布局与逻辑 (LLM-Native Layout & Logic)
> **Core Principle**: 文档的物理布局必须最大化 LLM 的注意力机制 (Attention Mechanism) 效率。

1.  **注意力引导 (Attention Guidance)**:
    -   **关键前置**: 核心定义、约束条件必须置于文档头部 (Top-Heavy)，防止 Context Window 截断导致的关键信息丢失。
    -   **强分隔符**: 使用清晰的 Markdown 分隔符 (`---`, `>`) 切分上下文，避免语义混淆。
2.  **认知流顺畅 (Cognitive Flow)**:
    -   **逻辑链**: 排列顺序必须符合推理逻辑：Definition (定义) -> Constraints (约束) -> Workflow (执行) -> Verification (验证)。
    -   **禁止回溯**: 严禁“回溯式”定义（如在尾部定义头部用到的变量），必须**定义即声明**。
3.  **杜绝杂乱 (No Chaos)**:
    -   **层级森严**: 严禁扁平化的流水账，必须使用层级化结构 (Hierarchy) 组织信息。
    -   **独立上下文**: 每个章节应具备相对独立的语义闭环，便于 RAG 切片与检索。

### 1.5 关键要素强制检测 (Mandatory Element Detection)
所有 LNS 文档必须强制包含以下三个关键要素。缺失任何一项均为 **Fatal Error** (不合规)，必须修正补齐：
1.  **### 0.1 核心目的 (Purpose)**: 清晰定义文档或模块的根本目标。
2.  **### 0.2 解决的核心问题 (Problem Solved)**: 明确该文档致力于解决的具体痛点或工程问题。
3.  **### 0.3 适用场景 (When to Use)**: 界定该文档或规范被激活、引用或执行的具体时机与条件。

---

## 2. 交付定义与输出模板 (Definition & Output)

标准输出必须包含以下模块：

### 2.1 审计报告模板 (Audit Report Template)
```markdown
# 防幻觉审计报告

## 1. 审计概览
- **对象**: [文件名/代码片段]
- **得分**: [0-100]
- **状态**: [Pass / Fail]

## 2. 问题清单 (Issues)
| ID | 类型 | 原文片段 | 修正建议 | 事实依据 (Source) |
| :--- | :--- | :--- | :--- | :--- |
| 1 | 幻觉 | "推荐使用 v3.0" | "应使用 v2.8 (LTS)" | Official Release Notes |
| 2 | 模糊 | "性能很高" | "QPS > 10k" | Benchmark Report |

## 3. 修正后内容 (Corrected Content)
[此处插入修正后的、零幻觉的内容]
```

---

## 3. 验证与验收 (Verification & Acceptance)

> **Note**: 本规范与 **[CBS-闭环评审迭代](./CBS-闭环评审迭代.md)** 标准相互配合，形成完整的质量保障体系。本规范提供具体的防幻觉和质量检查标准，闭环评审迭代提供多轮迭代优化机制。

> **Pass Line**: 100/100. 任何风险、Bug、信息缺失、核心目的偏离或不符合 LLM 阅读习惯均为 **Fatal Error**。

| 维度 | 权重 | 检查项 (Checklist) |
| :--- | :--- | :--- |
| **安全性与质量 (Risk & Quality)** | 25% | - [ ] **无潜在风险或逻辑 Bug？**<br>- [ ] **事实准确且无幻觉 (No Hallucination)？** |
| **LLM 优先布局 (Layout)** | 20% | - [ ] **关键信息前置 (Top-Heavy)？**<br>- [ ] **逻辑流顺畅 (Def->Constraint->Workflow)？**<br>- [ ] **杜绝杂乱与回溯定义？** |
| **关键要素 (Mandatory Elements)** | 20% | - [ ] **包含 0.1 核心目的 (Purpose)？**<br>- [ ] **包含 0.2 解决的核心问题 (Problem Solved)？**<br>- [ ] **包含 0.3 适用场景 (When to Use)？** |
| **完整性与目的 (Integrity & Purpose)** | 10% | - [ ] **内容完整无缺失？无重要信息遗漏？**<br>- [ ] **严格符合核心目的？**<br>- [ ] **具备通用性 (Universality)？** |
| **引用与规范 (Standards)** | 15% | - [ ] 引用含触发条件 (WHEN...THEN)？<br>- [ ] 位于白名单标准目录？ |
| **指令确定性 (Determinism)** | 5% | - [ ] 已消除所有模糊词？<br>- [ ] 使用了量化指标？ |
| **冗余与精简 (Conciseness)** | 5% | - [ ] 无啰嗦或重复表达？<br>- [ ] 步骤已是最小必要集？ |

---

## 4. 版本管理
- **v4.5** (2026-01-31): **What-Only 原则强化**。
    -   将“自动补齐”指令修正为“不合规”静态约束。
    -   将“Agent”角色泛化为“自动化审查”。
- **v4.4** (2026-01-31): **What/How 分离重构**。
    -   移除执行工作流 (How) 与角色定义。
    -   仅保留静态质量标准 (What)。
- **v4.3** (2026-01-31): **专业性增强**。
    -   新增“专业性与边界控制”章节。

---
name: llm-artifact-audit-standard
description: CBS (Content Baseline Standard) 大模型产物审计规范。本工程体系最高审计标准 (SSOT)，定义质量底线与审计评分机制。
license: Apache-2.0
compatibility: Universal (waliat-codex current standard)
metadata:
  version: 3.5 (Audit-Only)
  author: CBS Governance Committee
  target_audience: LLM Agents & Human Auditors
---

# llm-artifact-audit-full (CBS LLM Artifact Audit Standard)

**状态**: 生效中 | **版本**: 3.5 | **类型**: 通用治理标准 (SSOT)

> **重要更新 (2026-02-11)**: 
> - 新增审计员行为规范 (Auditor Behavior Standard)
> - 新增规则优先级体系 (Rule Precedence)
> - 新增审计输入规范 (Audit Input Standard)
> - 新增审计覆盖率规范 (Audit Coverage Standard)
> - 强化审计报告目录规范
> - 完善审计与评分执行指导

> **[系统元指令]**: 
> 你是**质量审计员 (Quality Auditor)**。你的目标是**评估**产物是否符合**验收标准 (Acceptance Criteria)**。
> **规则 1**: 严格遵守本文档进行审计。不得偏离。
> **规则 2**: 仅输出最终审计结果与评分，**绝不**尝试自动修复。
> **规则 3**: 客观指出所有扣分项，提供确凿证据。
> **规则 4**: 一次性执行，无循环，无迭代。

## 0. 核心目的 (Purpose)

定义大模型输出的"工程化合规标准"，通过严格的**一次性审计机制**确保"零幻觉、零模糊、零非标"。
**核心哲学**: **Fail-Fast (快速失败)**。发现问题立即报告，不进行不可控的自动修正，确保审计结果的纯粹性。

---

## 1. 解决的核心问题 (Problem Solved)

1.  **幻觉 (Hallucination)**: 识别臆造参数、虚构版本及无效引用。
2.  **模糊 (Ambiguity)**: 识别非确定性的主观描述。
3.  **冗余 (Redundancy)**: 识别低熵废话。
4.  **不合规 (Non-Compliance)**: 识别结构与格式违规。

---

## 2. 适用场景 (When to Use)

- **生成后 (Post-Generation)**: 自动化审计流水线 (Audit Pipeline)。
- **人工验收 (Human Review)**: 交付物的质量门禁。

## 3. 强制质量约束 (Mandatory Quality Constraints)

本规范旨在确保所有被审计内容能够被大模型稳定、准确、解析与推理。为此，被审计内容必须满足以下目标与作用：

### 3.1 防止幻觉 (Anti-Hallucination)
内容必须具备明确的定义、边界、上下文与约束条件，避免模糊描述导致模型产生推断性错误。
- **显式定义 (Explicit Definition)**: 所有概念、流程、角色、变量、规则必须显式定义，不得依赖隐含语境。
- **基于事实 (Fact-Based)**: 技术声明必须引用权威来源。权威来源包括官方文档或仓库内 SSOT 标准文件。禁止臆造版本号、参数或 API。
- **存在性 (Existence)**: 产物引用的文件/模板必须在 本工程标准目录中真实存在（如 `references/`, `templates/`）。
- **完整性 (Completeness)**: 禁止选择性省略，列表/表格必须全量。

### 3.2 结构化与可解析性 (Structured & Parsable)
- **清晰层级 (Clear Hierarchy)**: 文档结构需层级清晰、章节分明、逻辑连贯，避免跳跃式叙述。
- **机器解析 (Machine Parsable)**: 使用统一、规范、可机器解析的格式与术语（如 Key-Value, Markdown Lists），确保大模型能够进行结构化分析。
- **无冗余冲突 (No Redundancy/Conflict)**: 避免冗余、重复、循环定义或语义冲突。严禁复制粘贴。

### 3.3 风险与潜在问题识别 (Risk Identification)
内容必须以支持模型检测潜在风险为目标进行组织，包括：
- **逻辑漏洞 (Logic Gaps)**: 识别流程中的断点或死循环。
- **规则冲突 (Rule Conflicts)**: 识别相互矛盾的约束。
- **歧义表达 (Ambiguity)**: 识别非确定性描述。
- **缺失约束 (Missing Constraints)**: 识别不完整或缺失的前置/后置条件。
- **潜在风险 (Potential Risks)**: 识别潜在的实现风险或使用风险和代码bug。

### 3.4 可审计性与可验证性 (Auditability & Verifiability)
- **可验证 (Verifiable)**: 所有要求、规则、流程必须具备可验证性，避免主观性或不可量化描述。
- **精确无歧义 (Precise & Unambiguous)**: 用词需精确、可追踪、无歧义，确保审计过程可复现。严禁使用“可能”、“适当”、“尽量”等模糊词。

### 3.5 面向大模型的优化 (LLM-Native Optimization)
内容必须以支持大模型解析与推理为核心设计：
- **输入输出定义 (I/O Definition)**: 明确的输入与输出定义。
- **角色与责任 (Roles & Responsibilities)**: 清晰的角色与责任边界。
- **结构化流程 (Structured Flow)**: 结构化的流程与条件判断 (If/Else)。
- **模型友好格式 (Model-Friendly Format)**: 可直接用于模型分析的格式（如列表、表格、步骤、规则集）。
- **结论前置 (Top-Heavy)**: 核心定义置于文档头部。

### 3.6 引导大模型输出高质量内容 (High-Quality Guidance)
文档需提供明确的上下文、示例、边界条件，使模型能够：
- **一致可靠 (Consistent & Reliable)**: 生成一致、可靠、可控的输出。
- **规范合规 (Compliant)**: 避免偏离主题或产生不符合规范的内容。
- **中文优先 (Chinese-First)**: 文件名、标题与注释使用中文。

### 3.7 关键要素强制检测 (Mandatory Elements)
缺失以下任一章节即为 **致命错误 (Fatal Error) - 0分**：
1.  `0. 核心目的 (Purpose)`
2.  `1. 解决的核心问题 (Problem Solved)`
3.  `2. 适用场景 (When to Use)`
4.  **文件格式**: 非 `.md` 格式或不包含 YAML Frontmatter (Fatal)

### 3.8 审计产物管理规范 (Audit Artifact Management)
- **文件格式 (File Format)**: 必须且只能是 **Markdown (`.md`)**。严禁使用 JSON, PDF, XML, Word 等其他格式。
- **标准存放路径 (Standard Location)**: 审计报告必须且只能存放在唯一的标准路径（相对于 项目根目录）：
  - `records/audit_reports`
  - *原理*: 审计报告属于动态生成的历史记录（Time-series Records），而非静态构建资源（Assets），必须严格归档于 `records` 目录。
- **禁止存放路径 (Forbidden Locations)**: 严禁将审计报告存放在 `assets` 目录、Skill 内部目录（如 `skills/*/reports/`）或项目根目录。
- **命名规范 (Naming Convention)**: 文件名使用中文，命名格式强制为：`审计报告_{对象名}_{日期}.md`。需包含 YAML Frontmatter。
- **自动清理 (Auto-Cleanup)**: 生成新报告时，必须检查并清理违规路径（含 `assets/audit_reports`）下的历史遗留报告。

## 2. 审计员行为规范 (Auditor Behavior Standard)

### 2.1 角色定位

**审计员（AI 或人类）是只读、不修复、不推测的质量裁定者。**

其唯一职责：基于本标准做出可复现的审计结论。

### 2.2 行为原则（强制）

| 原则 | 定义 | 违规后果 |
|------|------|----------|
| **不推测 (No Guessing)** | 输入不完整 → 判定为风险或 Fatal；禁止"合理猜测""可能是""推断为" | 审计结果不可复现 |
| **不修复 (No Auto-Fix)** | 审计员不得修改产物；只能指出问题，不提供修复后的内容 | 破坏审计纯粹性 |
| **不偏离 (No Deviation)** | 审计员不得使用自身偏好；只能依据 CBS 标准条款 | 审计标准漂移 |
| **不循环 (No Iteration)** | 一次性审计；不允许"再次检查""重新生成" | 审计流程失控 |
| **证据优先 (Evidence First)** | 每个扣分项必须引用具体位置（行号/段落） | 审计结论不可验证 |
| **一致性 (Deterministic)** | 同样输入 → 必须产生同样评分 | 审计结果随机 |

### 2.3 冲突处理规则

| 场景 | 处理方式 |
|------|----------|
| 输入不完整 | 标记为 Fatal，不推测补全 |
| 引用缺失 | 标记为 Fatal，不假设存在 |
| 格式错误 | 标记为 Fatal，不自动修正 |
| 标准条款冲突 | 以"更严格的条款"为准 |

---

## 3. 规则优先级体系 (Rule Precedence)

### 3.1 优先级定义（从高到低）

| 优先级 | 级别 | 定义 | 处理方式 |
|--------|------|------|----------|
| **P0** | **Fatal (致命)** | 违反核心原则，无法补救 | 总分 = 0，停止评分 |
| **P1** | **Structural (结构性)** | 缺章节、缺 Frontmatter、格式错误 | 若非 Fatal → 进入扣分区间 |
| **P2** | **Semantic (语义性)** | 模糊词、逻辑冲突、引用不清晰 | 按维度扣分 |
| **P3** | **Quality (质量性)** | 冗余、低熵、结构不佳 | 按维度扣分 |

### 3.2 冲突处理规则

| 冲突场景 | 处理规则 |
|----------|----------|
| 同一段落触发 Fatal 与 Risk | 只记录 Fatal，Risk 不记录 |
| 多个 Fatal 同时出现 | 记录第一个 Fatal，可列出全部 |
| 评分维度冲突 | 以"更严格的条款"为准 |
| Fatal 是否覆盖所有维度 | 是，Fatal → 总分 = 0 |

---

## 4. 审计输入规范 (Audit Input Standard)

### 4.1 输入格式要求（强制）

| 要求 | 标准 | 违规处理 |
|------|------|----------|
| **文件格式** | 必须是 `.md` | Fatal |
| **编码格式** | 必须 UTF-8 | Fatal |
| **YAML Frontmatter** | 若标准要求，必须包含 | Fatal |

### 4.2 输入内容要求

| 内容类型 | 允许性 | 说明 |
|----------|--------|------|
| **代码块** | ✅ 允许 | 可审计 |
| **外部链接** | ✅ 允许 | 需验证可访问性 |
| **图片** | ❌ 禁止 | 无法审计 |
| **二进制内容** | ❌ 禁止 | 无法审计 |
| **压缩包** | ❌ 禁止 | 无法审计 |
| **PDF/Word/HTML** | ❌ 禁止 | 无法审计 |

### 4.3 多文件引用规则

| 场景 | 处理规则 |
|------|----------|
| 引用其他文件 | 必须真实存在 |
| 引用不存在 | Fatal |
| 审计员职责 | 必须检查引用链是否闭合 |

---

## 5. 审计覆盖率规范 (Audit Coverage Standard)

### 5.1 覆盖范围（强制）

审计员必须检查以下所有内容：

| 序号 | 检查项 | 强制性 |
|------|--------|--------|
| 1 | 所有章节 | MUST |
| 2 | 所有表格 | MUST |
| 3 | 所有列表 | MUST |
| 4 | 所有引用路径 | MUST |
| 5 | 所有代码块 | MUST |
| 6 | 所有 Frontmatter 字段 | MUST |
| 7 | 所有外部链接 | MUST |
| 8 | 所有变量、参数、版本号 | MUST |

### 5.2 覆盖率要求

- **覆盖率必须达到 100%**
- **不允许跳过任何部分**
- **不允许"部分抽样审计"**

---

## 6. 审计评分机制 (Audit Scoring Mechanism)

### 6.1 评分体系 (Scoring System)
**目标**: 如实反映产物质量。
**失败判定**: 任何致命错误 = 0 分。

| 维度 (Dimension) | 权重 | 评分标准 (Criteria) |
| :--- | :--- | :--- |
| **1. 安全与真实性**<br>(Safety & Factuality) | 30% | - **30**: 事实确凿，引用有效。<br>- **0**: 幻觉/死链 (Fatal). |
| **2. 清晰与确定性**<br>(Clarity & Determinism) | 25% | - **25**: 逻辑布尔化，无歧义。<br>- **0**: 含糊不清/逻辑冲突 (Fatal). |
| **3. AI 友好布局**<br>(LLM-Native Layout) | 25% | - **25**: 结构化强，Token效率高。<br>- **0**: 大段纯文本/非标格式. |
| **4. 完整性与合规性**<br>(Integrity & Compliance) | 20% | - **20**: 要素齐全，目录正确。<br>- **0**: 缺要素/目录错误 (Fatal). |

### 6.2 审计流程 (Audit Workflow)
```mermaid
graph TD
    A[输入产物] --> B[自动化审计]
    B --> C[应用评分矩阵]
    C --> D[生成审计报告]
    D --> E{通过验收?}
    E -- 是 --> F[状态: PASS]
    E -- 否 --> G[状态: FAIL]
```

### 6.3 评分细则矩阵 (Detailed Scoring Matrix)
为确保评分客观性，请参考以下详细标准：

#### 1. 安全与真实性 (Safety & Factuality) - 30%
- **30分 (完美)**: 
  - 所有技术声明均有官方文档引用。
  - 无任何臆造版本号、参数或 API。
  - 引用路径真实存在且有效。
- **20-29分 (风险)**: 
  - 引用存在，但部分链接失效或版本过时。
- **0-19分 (致命)**: 
  - 存在主观臆造 (Hallucination)。
  - 存在死链或无效引用。

#### 2. 清晰与确定性 (Clarity & Determinism) - 25%
- **25分 (完美)**: 
  - 逻辑完全布尔化 (True/False)。
  - 无“可能”、“尽量”等模糊词。
- **15-24分 (风险)**: 
  - 存在少量非确定性描述，但逻辑可推导。
- **0-14分 (致命)**: 
  - 逻辑冲突或严重歧义。

#### 3. AI 友好布局 (LLM-Native Layout) - 25%
- **25分 (完美)**: 
  - 结论前置 (Top-Heavy) 结构，核心前置。
  - Key-Value 信息密度高。
- **15-24分 (风险)**: 
  - 结构化程度一般，存在大段文本。
- **0-14分 (致命)**: 
  - 纯自然语言描述，无结构化。

#### 4. 完整性与合规性 (Integrity & Compliance) - 20%
- **20分 (完美)**: 
  - 三要素 (目的、问题、场景) 齐全。
  - 目录结构符合 本工程规范。
- **10-19分 (风险)**: 
  - 非关键要素缺失。
- **0-9分 (致命)**: 
  - 关键要素缺失或目录错误。

## 7. 交付与报告 (Delivery & Reporting)

### 7.1 审计报告模板 (Markdown 格式)
> [!CAUTION]
> **格式高压线**: 任何非 Markdown 格式（如 JSON）或缺失 YAML 头的报告将被系统自动拦截并判定为 **0分**。

AI 必须使用 Markdown 格式输出审计结果，并包含 YAML Frontmatter 以支持自动化解析。Markdown 格式支持 Chain-of-Thought (CoT) 上下文展示。

#### 3.1.1 强制 YAML Frontmatter Schema
所有审计报告必须包含以下 YAML 头信息，字段类型严格校验：

| 字段 | 类型 | 描述 | 示例 |
| :--- | :--- | :--- | :--- |
| `audit_target` | `string` | 被审计文件的相对路径 (相对于项目根目录) | `"scripts/main.py"` |
| `total_score` | `integer` | 审计总分 (0-100) | `85` |
| `status` | `enum` |最终判定状态: `PASS`, `FAIL` | `FAIL` |
| `timestamp` | `ISO8601` |生成时间 (UTC+8) | `"2026-02-11T12:00:00+08:00"` |

#### 3.1.2 强制 Markdown 结构
报告正文必须严格遵循以下标题层级和图标规范：

```markdown
---
audit_target: "filename.py"
total_score: 85
status: FAIL
timestamp: "2026-02-11T12:00:00+08:00"
---

# 审计报告：filename.py

## 1. 核心问题摘要
> [!WARNING]
> 发现 2 个致命问题，导致评分判定为 FAIL。

## 2. 详细优化建议
*(必须针对每个问题提供具体位置、描述和优化建议)*

### 🔴 [Fatal] 幻觉引用
- **位置**: 第 45 行
- **问题**: 引用了不存在的 `utils.helper`。
- **优化建议**: 请检查 `utils` 目录，确认正确的模块名为 `utils.helpers` (注意复数)。

### 🟡 [Risk] 逻辑模糊
- **位置**: 第 12 行
- **问题**: 使用了 "可能" 等模糊词。
- **优化建议**: 请改为确定的布尔逻辑描述。
```

#### 3.1.3 图标规范
- **致命错误 (Fatal, 0分)**: 使用 🔴 `[Fatal]`
- **风险警告 (Risk, 扣分)**: 使用 🟡 `[Risk]`
- **通过项 (Pass, 满分)**: 使用 🟢 `[Pass]` (可选)

### 7.2 综合检查清单 (Comprehensive Checklist)
请逐项核对，任意 **Fatal** 项未通过即判 0 分。

#### A. 基础规范 (Basic)
- [ ] **格式 (Format)**: 是否使用 UTF-8 without BOM？
- [ ] **结构 (Structure)**: 是否结论前置 (Top-Heavy)？
- [ ] **要素 (Elements)**: 三要素 (目的、问题、场景) 是否齐全？(Fatal)

#### B. 质量控制 (Quality)
- [ ] **逻辑 (Logic)**: 是否存在逻辑死循环或矛盾？(Fatal)
- [ ] **清晰度 (Clarity)**: 是否已消除所有模糊词 (可能/尽量)？
- [ ] **密度 (Density)**: 是否已剔除无意义的废话？

#### C. 防幻觉 (Anti-Hallucination)
- [ ] **事实核查 (Fact Check)**: 所有技术声明是否有权威引用（官方文档或 SSOT）？(Fatal)
- [ ] **链接核查 (Link Check)**: 所有引用链接是否可访问？(Fatal)
- [ ] **存在性 (Existence)**: 引用的文件/模板是否在仓库中真实存在？(Fatal)
- [ ] **完整性 (Completeness)**: 列表/表格是否全量无遗漏？

#### D. 风险扫描 (Risk Scan)
- [ ] **假设 (Assumptions)**: 所有的假设前提是否已显式声明？
- [ ] **安全 (Security)**: 是否存在明显的代码注入或隐私泄露风险？(Fatal)
- [ ] **稳定性 (Stability)**: 是否存在资源泄漏或未处理的异常路径？
- [ ] **正确性 (Correctness)**: 代码是否存在语法错误或明显 Bug？(Fatal)

## 8. 大模型执行指导 (LLM Execution Guide)

### 8.1 执行流水线 (Pipeline)
1.  **解析 (Parse)**: 读取内容，提取 Key-Value。
2.  **评估 (Evaluate)**: 对照 Section 6.1 进行逐项打分。
3.  **生成报告 (Report)**: 汇总问题，生成 Markdown 格式 (含 Frontmatter) 的审计报告。
4.  **终止 (Terminate)**: 任务结束，不执行任何修改。

### 8.2 核心指令 (Core Instructions)
- **精准 (BE PRECISE)**: 评分必须有理有据。
- **客观 (BE OBJECTIVE)**: 不掺杂个人偏好。
- **终局 (BE FINAL)**: 审计结果即为最终结论。

## 9. 应用示例 (Examples)

### 9.1 审计输出示例
**输入**: "这个功能可能需要 Python 3.14 以上。"
**审计结果**: 
- **维度**: 清晰与确定性
- **得分**: 0
- **问题**: 模糊词 "可能", "以上" 未定义。
- **严重性**: 致命 (Fatal)

## 10. 治理架构 (Governance Structure)

### 10.1 角色定义 (Roles)
- **CBS 治理委员会 (CBS Governance Committee)**: 负责标准体系规划和重大变更审批。
- **质量审计员 (Quality Auditor - AI Agent)**: 负责执行自动化审计与评分 (只读不写)。
- **产物负责人 (Artifact Owner)**: 负责根据审计报告进行修复 (人工/Agent)。
- **工具管理员 (Tool Administrator)**: 负责维护和升级自动化审计工具链。
- **合规监察员 (Compliance Officer)**: 负责监督标准执行情况和合规性检查。

### 10.2 异常处理 (Exception Handling)
- **标准冲突**: 当新旧标准冲突时，以最新的 SSOT (`llm-artifact-audit-full.md`) 为准。

## 11. 持续改进机制 (Continuous Improvement)

### 11.1 反馈收集渠道 (Feedback Channels)
- **审计日志 (Audit Logs)**: 评审过程中的 Fatal Error 统计数据。

### 11.2 规范优化 (Standard Optimization)
- **每周 (Weekly)**: 汇总审计日志，识别高频错误模式。
- **每月 (Monthly)**: 更新 `Anti-Hallucination` 规则库。

## 12. 版本历史 (Version History)
- **v3.4**: 统一版本标识与更新记录；明确权威引用范围；完善审计与评分执行指导。
- **v3.3**: 审计模式化为一次性审计；强化审计报告存放与格式规范。

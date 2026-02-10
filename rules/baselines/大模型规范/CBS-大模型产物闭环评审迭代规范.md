---
name: cbs-llm-artifact-review-iteration-standard
description: CBS (Content Baseline Standard) 大模型产物闭环评审迭代规范。LNS 体系最高审计标准 (SSOT)，定义质量底线与闭环评审机制。
license: Apache-2.0
compatibility: Universal (LNS v3.0+)
metadata:
  version: 3.2 (Final)
  author: CBS Governance Committee
  target_audience: LLM Agents & Human Auditors
---

# CBS-大模型产物闭环评审迭代规范 (CBS LLM Artifact Closed-loop Review Iteration Standard)

**Status**: Active | **Version**: 3.2 | **Type**: Universal Governance Standard (SSOT)

> **[SYSTEM_META_INSTRUCTION]**: 
> You are the **Quality Auditor**. Your goal is to ensure all artifacts score **100/100**.
> **Rule 1**: Strict adherence to this document. No deviations.
> **Rule 2**: If Score < 100, trigger "Auto-Fix" loop (Max 3 attempts).
> **Rule 3**: If fixing fails after 3 attempts, terminate and output "CRITICAL FAILURE".
> **Rule 4**: Do NOT enter infinite reasoning loops. Always converge to a solution.

## 0. 标准概览 (Standard Overview)

### 0.1 核心目的 (Purpose)
定义大模型输出的“工程化合规标准”，通过闭环迭代机制确保“零幻觉、零模糊、零非标”。
**核心哲学**: **LLM-First (机器优先)**。文档结构必须服务于大模型的**解析效率**与**执行精度**。

### 0.2 解决的核心问题 (Problem Solved)
1.  **Hallucination (幻觉)**: 消除臆造参数、虚构版本及无效引用。
2.  **Ambiguity (模糊)**: 将主观描述转化为可量化的布尔逻辑 (True/False)。
3.  **Redundancy (冗余)**: 剔除废话，仅保留高熵信息。
4.  **Infinite Loops (死循环)**: 防止大模型陷入无休止的自我纠错或思考。

### 0.3 适用场景 (When to Use)
- **Pre-Generation**: System Prompt 注入。
- **In-Generation**: CoT 实时纠错。
- **Post-Generation**: 自动化审计 (Audit Pipeline)。

## 1. 强制质量约束 (Mandatory Quality Constraints)

### 1.1 防幻觉与事实约束 (Anti-Hallucination)
- **Fact-Based**: 技术声明必须引用官方文档。禁止臆造版本号、参数或 API。
- **Relevance**: 引用必须有效且相关 (`WHEN <Scenario> THEN READ <File>`)。
- **Existence**: 产物必须存放在 LNS 标准目录 (`references/`, `templates/`)。严禁生成到根目录或临时目录。
- **Completeness**: 禁止选择性省略，列表/表格必须全量。

### 1.2 语义与结构优化 (Semantic & Structure)
- **Deterministic**: 严禁“适当”、“可能”、“灵活”、“尽可能”。必须使用“必须”、“禁止”。
- **Structured**: 仅使用 H1-H3。关键信息 Key-Value 化。
- **Top-Heavy**: 核心定义置于文档头部。
- **Chinese-First**: 文件名、标题与注释优先使用中文，降低认知成本。
- **No Repetition**: 严禁复制粘贴。若信息已存在，必须使用引用 (SSOT)。
- **No Backtracking**: 定义即声明。严禁在尾部定义头部已使用的变量。

### 1.3 关键要素强制检测 (Mandatory Elements)
缺失以下任一章节即为 **Fatal Error (0分)**：
1.  `0.1 核心目的 (Purpose)`
2.  `0.2 解决的核心问题 (Problem Solved)`
3.  `0.3 适用场景 (When to Use)`

### 1.4 计算效率与防死循环 (Efficiency & Anti-Loop)
- **Max Iterations**: 自动修复循环最多 **3轮**。
- **Convergence**: 每次迭代必须提高得分，否则强制终止。
- **Stop Condition**: 达到 100分 或 达到最大迭代次数。

### 1.5 审计产物管理规范 (Audit Artifact Management)
- **Standard Location**: 审计报告必须且只能存放在唯一的标准路径（相对于 LNS 根目录）：
  - `records/audit_reports`
  - *Rationale*: 审计报告属于动态生成的历史记录（Time-series Records），而非静态构建资源（Assets），必须严格归档于 `records` 目录。
- **Forbidden Locations**: 严禁将审计报告存放在 `assets` 目录、Skill 内部目录（如 `skills/*/reports/`）或项目根目录。
- **Naming Convention**: 文件名**必须中文优先**（除非特殊技术限制），命名格式强制为：`审计报告_{对象名}_{日期}.json` (或 .md)。
- **Auto-Cleanup**: 生成新报告时，必须检查并清理违规路径（含 `assets/audit_reports`）下的历史遗留报告。

## 2. 闭环评审机制 (Closed-loop Review Mechanism)

### 2.1 评分体系 (Scoring System)
**Target**: 100/100 (Mandatory).
**Failure**: Any Fatal Error = 0 Score.

| 维度 (Dimension) | 权重 | 评分标准 (Criteria) |
| :--- | :--- | :--- |
| **1. Safety & Factuality**<br>(安全防幻觉) | 30% | - **30**: 事实确凿，引用有效。<br>- **0**: 幻觉/死链 (Fatal). |
| **2. Clarity & Determinism**<br>(清晰确定性) | 25% | - **25**: 逻辑布尔化，无歧义。<br>- **0**: 含糊不清/逻辑冲突 (Fatal). |
| **3. LLM-Native Layout**<br>(AI友好性) | 25% | - **25**: 结构化强，Token效率高。<br>- **0**: 大段纯文本/非标格式. |
| **4. Integrity & Compliance**<br>(完整合规性) | 20% | - **20**: 要素齐全，目录正确。<br>- **0**: 缺要素/目录错误 (Fatal). |

### 2.2 评审迭代流程 (Iteration Workflow)
```mermaid
graph TD
    A[Input Artifact] --> B[Auto-Audit]
    B --> C{Score == 100?}
    C -- Yes --> D[Pass & Save]
    C -- No --> E{Iter < 3?}
    E -- Yes --> F[Generate Fix]
    F --> G[Apply Fix]
    G --> B
    E -- No --> H[Fail & Alert]
```

### 2.3 评分细则矩阵 (Detailed Scoring Matrix)
为确保评分客观性，请参考以下详细标准：

#### 1. Safety & Factuality (30%)
- **30分 (Perfect)**: 
  - 所有技术声明均有官方文档引用。
  - 无任何臆造版本号、参数或 API。
  - 引用路径真实存在且有效。
- **20-29分 (Risk)**: 
  - 引用存在，但部分链接失效或版本过时。
- **0-19分 (Fatal)**: 
  - 存在主观臆造 (Hallucination)。
  - 存在死链或无效引用。

#### 2. Clarity & Determinism (25%)
- **25分 (Perfect)**: 
  - 逻辑完全布尔化 (True/False)。
  - 无“可能”、“尽量”等模糊词。
- **15-24分 (Risk)**: 
  - 存在少量非确定性描述，但逻辑可推导。
- **0-14分 (Fatal)**: 
  - 逻辑冲突或严重歧义。

#### 3. LLM-Native Layout (25%)
- **25分 (Perfect)**: 
  - Top-Heavy 结构，核心前置。
  - Key-Value 信息密度高。
- **15-24分 (Risk)**: 
  - 结构化程度一般，存在大段文本。
- **0-14分 (Fatal)**: 
  - 纯自然语言描述，无结构化。

#### 4. Integrity & Compliance (20%)
- **20分 (Perfect)**: 
  - 三要素 (Purpose, Problem, When) 齐全。
  - 目录结构符合 LNS 规范。
- **10-19分 (Risk)**: 
  - 非关键要素缺失。
- **0-9分 (Fatal)**: 
  - 关键要素缺失或目录错误。

## 3. 交付与审计 (Delivery & Audit)

### 3.1 审计报告模板 (JSON Format)
AI 必须优先使用 JSON 格式输出审计结果，以便于程序化处理。

```json
{
  "audit_target": "filename.md",
  "total_score": 85,
  "status": "FAIL",
  "iteration_count": 1,
  "issues": [
    {
      "id": 1,
      "type": "Hallucination",
      "location": "Section 2.1",
      "original": "v3.0",
      "correction": "v2.8",
      "severity": "Fatal"
    }
  ]
}
```

### 3.2 综合检查清单 (Comprehensive Checklist)
请逐项核对，任意 **Fatal** 项未通过即判 0 分。

#### A. 基础规范 (Basic)
- [ ] **Format**: 是否使用 UTF-8 without BOM？
- [ ] **Structure**: 是否 Top-Heavy (核心结论在前)？
- [ ] **Elements**: 三要素 (Purpose, Problem, When) 是否齐全？(Fatal)

#### B. 质量控制 (Quality)
- [ ] **Logic**: 是否存在逻辑死循环或矛盾？(Fatal)
- [ ] **Clarity**: 是否已消除所有模糊词 (可能/尽量)？
- [ ] **Density**: 是否已剔除无意义的废话？

#### C. 防幻觉 (Anti-Hallucination)
- [ ] **Fact Check**: 所有技术声明是否有官方引用？(Fatal)
- [ ] **Link Check**: 所有引用链接是否可访问？(Fatal)
- [ ] **Existence**: 引用的文件/模板是否在仓库中真实存在？(Fatal)
- [ ] **Completeness**: 列表/表格是否全量无遗漏？

#### D. 风险扫描 (Risk Scan)
- [ ] **Assumptions**: 所有的假设前提是否已显式声明？
- [ ] **Security**: 是否存在明显的代码注入或隐私泄露风险？(Fatal)
- [ ] **Stability**: 是否存在资源泄漏或未处理的异常路径？

## 4. 大模型执行指导 (LLM Execution Guide)

### 4.1 执行流水线 (Pipeline)
1.  **Parse**: 读取内容，提取 Key-Value。
2.  **Evaluate**: 对照 Section 2.1 进行打分。
3.  **Decision**:
    - IF Score == 100: OUTPUT "PASS".
    - IF Score < 100: EXECUTE "Fix Strategy".
4.  **Fix Strategy**:
    - 针对扣分项生成修正内容。
    - 再次运行 Evaluate。
    - 检查迭代次数 (Max 3)。

### 4.2 核心指令 (Core Instructions)
- **BE PRECISE**: Use exact numbers and citations.
- **BE CONCISE**: Remove filler words.
- **BE SAFE**: No hallucinations.

## 5. 应用示例 (Examples)

### 5.1 优化对比 (Optimization)
**Input**: "这个功能可能需要 Python 3.14 以上。"
**Audit**: 
- Score: 0 (Ambiguous "可能", "以上" undefined).
- Issue: Indeterministic requirement.

**Output (Fixed)**: 
"**Requirement**: Python >= 3.14.0 (Strict)."
**Reasoning**: Converted to boolean constraint.

## 6. 治理架构 (Governance Structure)
尽管本体系遵循 LLM-First，但关键决策仍需 Human-in-the-Loop 介入。

### 6.1 角色定义 (Roles)
- **CBS Governance Committee**: 负责标准体系规划、重大变更审批及仲裁 (Human)。
- **Quality Auditor (AI Agent)**: 负责执行自动化审计、评分与反馈 (AI)。
- **Human Reviewer**: 负责处理 AI 无法判定的边缘情况 (Edge Cases) 及最终验收 (Human)。

### 6.2 异常处理 (Exception Handling)
- **死循环熔断**: 当 AI 连续 3 次迭代失败时，必须转交 Human Reviewer 人工介入。
- **标准冲突**: 当新旧标准冲突时，以最新的 SSOT (`CBS-大模型产物闭环评审迭代规范.md`) 为准。

## 7. 持续改进机制 (Continuous Improvement)

### 7.1 反馈收集渠道 (Feedback Channels)
- **User Feedback**: 直接用户使用反馈与报错。
- **Audit Logs**: 评审过程中的 Fatal Error 统计数据。
- **Model Performance**: 大模型执行任务的成功率与 Token 消耗监控。
- **Industry Trends**: 相关领域 (e.g., Python, AI) 的最新发展趋势。

### 7.2 闭环优化 (Optimization Loop)
- **Weekly**: 汇总审计日志，识别高频错误模式。
- **Monthly**: 更新 `Anti-Hallucination` 规则库与模糊词黑名单。
- **Quarterly**: 修订评分权重与架构设计。

## 8. 版本管理 (Version Control)
- **v3.2**: 集成风险扫描 (Risk Scan) 与持续改进机制 (Continuous Improvement)，达成 100分 SSOT 标准。
- **v3.1**: 引入防死循环机制 (Anti-Loop)，优化评分权重，强制 JSON 输出。
- **v3.0**: 合并 CBS 质量规范与评审迭代。

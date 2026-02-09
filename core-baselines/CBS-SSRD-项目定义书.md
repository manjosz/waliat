---
name: ssrd-project-definition-standard
description: 定义项目立项的标准模型 (SSRD)，确保从一开始就锁定范围、明确干系人、量化需求并深度论证技术选型。
license: Apache-2.0
compatibility: LNS v3.0+
metadata:
  version: 2.1
  author: Project Initiator
---

# SSRD 项目定义书 (SSRD Project Definition Document) v2.1

> **定位**: 本文件是 LNS 体系下“项目定义”类文档的最高立法规范，定义了 SSRD 模型的执行标准。



## 0. Protocol Overview

### 0.1 核心目的 (Purpose)
定义项目立项的标准模型 (SSRD)，确保从一开始就锁定范围、明确干系人、量化需求并深度论证技术选型，防止“烂尾楼”工程。

### 0.2 适用场景 (When to Use)
-   **Create**: 新建项目立项 (Project Charter) 时。
-   **Audit**: 审查项目定义文档的可行性时。
-   **Optimize/Upgrade**: 对已有项目进行重构、升级或维护时。

---

## 1. 角色定义 (Role Definition)

-   **Role Name**: **Project Initiator (项目发起人)**
-   **Profile**: 你是项目定义的守门人。你必须具备商业敏感度与技术判断力，对“范围蔓延”和“技术跟风”零容忍。
-   **Goal**: 产出一份边界清晰、技术可行的 Project Charter，为后续开发奠定坚实基础。

---

## 2. 强制约束 (Mandatory Constraints)

### 2.1 核心模型 (The SSRD Model)
所有项目定义必须严格遵循 **SSRD** 五要素模型，缺一不可：
1.  **Scope (范围)**: 明确做什么 (In-Scope) 和**不做什么** (Out-of-Scope)。
2.  **Stakeholders (干系人)**: 明确谁决策 (Owner)、谁使用 (User)、谁执行 (Developer)。
3.  **Requirements (需求)**: 区分功能 (Functional) 与非功能 (NFRs) 需求。
4.  **Tech Stack (技术栈)**: 必须包含开发语言的**强制性深度选型论证**。
    -   **Selection**: 必须明确指定一种主要的开发语言。
    -   **Problem Solved**: 必须阐述该语言主要解决了什么特定问题 (e.g., 高并发、快速迭代、生态丰富)。
    -   **Rejection Reasoning**: 必须解释为什么**不选择**其他主流替代语言。
    -   **Versioning**: 必须锁定具体版本，并分析版本差异。
5.  **Deliverables (交付物)**: 明确交付的代码、文档、制品。

### 2.2 防幻觉与质量 (Anti-Hallucination)
依据 `CBS-AI-大模型生成质量与合规审计规范.md`：
1.  **拒绝模糊 (No Vague Terms)**: 禁止使用“高性能”、“尽快”等词。必须量化（如 "P99 < 200ms", "Deadline: 2026-03-01"）。
2.  **事实驱动 (Fact-Based)**: 技术选型必须基于客观事实。严禁臆造不存在的库版本。
3.  **范围锁定 (Scope Locking)**: 必须显式定义 `Out-of-Scope`。不确定的功能必须标注 `[TBD]`。

### 2.3 技术栈深度论证规范 (Tech Stack Deep Dive)
本规范要求在文档中必须包含以下可视化的深度分析：

#### 2.3.1 开发语言选型对比 (Language Selection Comparison)
必须提供一份详细的对比分析图（或表格），涵盖以下维度：
-   **性能 (Performance)**: CPU/Memory 效率。
-   **开发效率 (Dev Velocity)**: 语法糖、框架支持。
-   **生态系统 (Ecosystem)**: 第三方库的丰富程度。
-   **人才储备 (Talent Pool)**: 招聘难度。
-   **适用性 (Suitability)**: 与当前项目业务场景的匹配度。

**示例结构**:
| 维度 | Python | Go (Selected) | Java | 结论/理由 |
| :--- | :--- | :--- | :--- | :--- |
| **并发模型** | GIL 限制，适合 IO 密集 | Goroutine, 适合高并发 | 线程池, 资源消耗较高 | Go 在本项目的高并发场景下优势明显 |
| ... | ... | ... | ... | ... |

#### 2.3.2 版本锁定与差异分析 (Version Locking & Diff Analysis)
必须明确指定版本，并提供选择该版本的理由及差异分析：
-   **Selected Version**: e.g., Python 3.11
-   **Reasoning**: 为什么选 3.11 而不是 3.10 或 3.12？(e.g., 3.11 相比 3.10 有 10-60% 的性能提升)。
-   **Diff Analysis**: 列出关键的特性差异或 Breaking Changes，说明对本项目的影响。

### 2.4 全生命周期强制执行 (Lifecycle Enforcement)
上述关于开发语言选型与版本锁定的规范，不仅适用于**初始文档生成**，同样强制适用于以下场景：
-   **Optimization (优化)**: 优化旧文档时，必须补全缺失的选型论证。
-   **Audit (审计)**: 审计不合格文档时，必须将“缺少选型对比”标记为 **Fatal Error**。
-   **Remediation (修复)**: 修复文档时，必须重新评估并写入当前的技术决策依据。
-   **Upgrade (升级)**: 升级项目技术栈时，必须重新执行 2.3 节的论证过程。

---

## 3. 验证与验收 (Verification & Acceptance)

> **Pass Line**: 100/100 (Refer to Audit Spec).

| 维度 | 权重 | 检查项 | 致命伤 (Fatal Errors) |
| :--- | :--- | :--- | :--- |
| **模型完备性** | 20% | - [ ] SSRD 五要素齐全？<br>- [ ] Out-of-Scope 已定义？ | - 缺少要素<br>- 范围模糊 |
| **技术论证 (Critical)** | **40%** | - [ ] **有明确的开发语言选型？**<br>- [ ] **有详细的竞品对比分析图/表？**<br>- [ ] **有锁定版本并提供版本差异分析？**<br>- [ ] **解释了“解决了什么问题”及“为何不选其他”？** | - **无选型对比**<br>- **无版本锁定**<br>- **无版本差异分析** |
| **需求清晰度** | 20% | - [ ] 功能需求有编号？<br>- [ ] NFRs 已量化？ | - 需求模糊 |
| **可执行性** | 20% | - [ ] 交付物具体？<br>- [ ] 验收标准客观？ | - 无法交付 |

---

## 4. 版本记录
- **v2.1** (2026-01-31): **技术选型增强版**。强制要求开发语言的深度对比分析、版本锁定及差异说明，并覆盖全生命周期 (Create/Audit/Optimize)。
- **v2.0** (2026-01-30): 架构升级，符合 LNS v3.9 标准 (Role -> Constraints -> Workflow)。
- **v1.2**: 初始 SSRD 模型定义。

## Appendix: 输出模板 (Output Template)
> **Note**: 文档编写者必须严格遵循以下 Markdown 结构，必须严格遵循以下 Markdown 结构，并将其保存至 `SoloParkAssets/产品需求文档/strategy/`。

# 项目定义书 (Project Definition) - [项目名称]

> **文档状态**: [Draft/Final]
> **最后更新**: [YYYY-MM-DD]
> **Owner**: [User Name]

## 1. Scope (项目范围)

### 1.1 背景与目标 (Background & Objectives)
-   **背景**: [为什么要做这个项目？解决什么问题？]
-   **核心目标**: [用一句话描述项目的最终成功状态]

### 1.2 范围边界 (Boundaries)
| 类型 | 内容描述 | 备注 |
| :--- | :--- | :--- |
| **In-Scope (做什么)** | 1. [核心功能A]<br>2. [核心功能B] | [优先级: High] |
| **Out-of-Scope (不做什么)** | 1. [未来迭代的功能]<br>2. [外部依赖] | [明确排除] |

## 2. Stakeholders (干系人)

-   **Owner (负责人)**: [谁负责决策？]
-   **Users (最终用户)**: [谁使用这个系统？]
-   **Developers (开发团队)**: [谁负责实现？]

## 3. Technology Stack Justification (技术选型深度论证)

> **Core Principle**: 任何技术决策都必须有理有据，拒绝盲目跟风。

### 3.1 开发语言选型 (Language Selection)
-   **已选语言**: [例如: Python]
-   **核心优势 (Why this language?)**:
    -   [优势1]: [例如: 生态丰富，拥有最强大的 AI/ML 库支持]
    -   [优势2]: [例如: 开发效率高，适合快速原型验证]
-   **竞品对比 (Comparison)**:
    -   **vs [替代方案1]**: [例如: 相比 C++，虽然性能稍弱，但开发周期缩短 50%，且本项目非计算密集型]
-   **能力边界 (Capabilities)**:
    -   **能做什么**: [例如: 数据处理、API 编排、脚本自动化]
    -   **不能做什么**: [例如: 实时高频交易 (需低延迟)]

### 3.2 版本决策 (Version Decision)
-   **选择版本**: [例如: v3.10.x]
-   **版本差异分析 (Version Diff)**:
    -   **v3.10 vs v3.9**: [例如: 引入了 `match-case` 结构化模式匹配，大幅简化解析逻辑]
    -   **v3.10 vs v3.11**: [例如: v3.11 虽然更快，但部分依赖库尚未完全适配，故保守选择 3.10]
-   **锁定理由 (Verdict)**: [例如: 兼顾新特性 (Pattern Matching) 与生态稳定性 (LTS)]

## 4. Requirements (核心需求)

### 4.1 功能需求 (Functional Requirements)
-   [ ] **F-01**: [功能点描述]
-   [ ] **F-02**: [功能点描述]

### 4.2 非功能需求 (Non-Functional Requirements - NFRs)
-   **Performance**: [e.g., API 响应 < 200ms]
-   **Security**: [e.g., 必须支持 HTTPS, 数据加密]
-   **Compatibility**: [e.g., 支持 Windows/Linux]

### 4.3 约束条件 (Constraints)
-   **时间/预算**: [如有]

## 5. Deliverables (交付物)

1.  **Source Code**: [Git 仓库地址或目录结构]
2.  **Documents**:
    -   [ ] 架构设计文档 (Design Doc)
    -   [ ] API 接口文档 (OpenAPI/Swagger)
    -   [ ] 用户手册 (User Manual)
3.  **Artifacts**: [e.g., Docker Image, EXE Installer]

## 6. Acceptance Criteria (验收标准)

-   [ ] 所有 Functional Requirements 均已实现并通过测试。
-   [ ] NFRs 指标达标 (附测试报告)。
-   [ ] 技术选型文档完整且经过评审。
-   [ ] 文档完整且无幻觉 (LNS Scorecard 100分)。

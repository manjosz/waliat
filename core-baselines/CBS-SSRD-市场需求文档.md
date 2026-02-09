---
name: ssrd-mrd-standard
description: 定义市场需求文档 (MRD) 的编写标准，连接战略意图与产品定义。
license: Apache-2.0
compatibility: LNS v3.0+
metadata:
  version: 2.0
  author: Product Marketing Manager
---

# SSRD 市场需求文档 (SSRD Market Requirements Document) v2.0

> **定位**: 定义市场需求文档 (MRD) 的编写标准，连接战略意图与产品定义。
> **适用范围**: 所有新产品或重大功能迭代的市场分析阶段。



## 1. 角色定义 (Role Definition)

### 1.1 Product Marketing Manager (PMM)
- **职责**: 负责市场洞察、用户画像定义、竞品分析及产品上市路线图规划。
- **能力**: 具备数据敏感度，能够从宏观数据中提炼产品机会。
- **Input**: 行业报告、竞品资料、用户调研数据。
- **Output**: 包含 MUC-R 模型的 MRD 文档。

---

## 2. 强制约束 (Mandatory Constraints)

### 2.1 核心模型 (MUC-R Model)
所有 MRD 必须遵循 **MUC-R** 模型：
1.  **Market (市场分析)**: 市场规模 (TAM/SAM/SOM)、增长率、趋势。
2.  **User (用户画像)**: 目标用户群 (Persona)、痛点 (Pain Points)、场景 (Scenarios)。
3.  **Competitor (竞品分析)**: 直接竞品、间接竞品、差异化优势 (USP)。
4.  **Roadmap (路线图)**: 关键时间节点与里程碑。

### 2.2 防幻觉与数据质量
1.  **引用必填**: 所有市场数据（如“年增长率 20%”）必须注明具体来源（报告名称/年份/机构）。
2.  **拒绝定性**: 禁止使用“巨大的市场潜力”等词，必须提供量化数据。
3.  **Sad Path (数据缺失处理)**: 若无法获取确切数据，必须标注 `[估算值]` 并说明推导逻辑，严禁编造。

### 2.3 深度约束
1.  **用户画像**: 必须定义至少 2 个典型 Persona，包含角色、职责、核心诉求。
2.  **竞品对比**: 必须对比至少 3 个主要竞品，且包含功能、定价、优劣势三维度表格。

---

## 3. 验收标准 (Scorecard)

| 维度 | 权重 | 检查项 |
| :--- | :--- | :--- |
| **市场数据** | 30% | - [ ] 是否包含 TAM/SAM/SOM 数据？<br>- [ ] 所有数据是否已标注来源？ |
| **用户画像** | 20% | - [ ] 是否定义了至少 2 个 Persona？<br>- [ ] 痛点是否具体明确？ |
| **竞品分析** | 20% | - [ ] 是否对比了 Top 3 竞品？<br>- [ ] 是否有差异化优势 (USP) 总结？ |
| **GTM策略** | 20% | - [ ] 是否包含定价与渠道策略？<br>- [ ] 商业逻辑是否闭环？ |
| **路线图** | 10% | - [ ] 是否有清晰的时间节点？<br>- [ ] 里程碑是否可交付？ |

> **Pass Line**: 100/100 (Refer to Audit Spec). 无数据来源或 GTM 策略缺失均为 Fatal Error。

## 4. 版本管理
- **v2.1** (2026-01-31): 新增专业性与边界控制章节，引入 MUC-R-G 模型 (新增 GTM)。
- **v2.0** (2026-01-30): 架构升级，符合 LNS v3.9 标准。
- **v1.0**: 初始版本。

---

## Appendix: 输出模板 (Output Template)

> **Note**: 文档编写者必须严格遵循以下 Markdown 结构，必须严格遵循以下 Markdown 结构，并将其保存至 `SoloParkAssets/产品需求文档/prd/`。

# SSRD 市场需求文档 (MRD) 模板

## 1. 文档元数据
- **项目名称**: [Project Name]
- **文档作者**: [Author Name]
- **版本**: v1.0
- **状态**: [Draft/Review/Final]
- **日期**: [YYYY-MM-DD]

---

## 2. 市场分析 (Market Analysis)
> **MUC-R Model: Market**

### 2.1 市场概况
- **TAM (潜在市场总额)**: [数值 + 单位] (来源: [Source])
- **SAM (可服务市场总额)**: [数值 + 单位] (来源: [Source])
- **SOM (可获得市场份额)**: [数值 + 单位] (来源: [Source])

### 2.2 市场趋势
1.  [趋势 1]: [描述] (来源: [Source])
2.  [趋势 2]: [描述] (来源: [Source])

---

## 3. 用户画像 (User Personas)
> **MUC-R Model: User**

### 3.1 Persona A: [角色名称]
- **背景**: [一句话描述]
- **核心痛点**:
    - [痛点 1]
    - [痛点 2]
- **主要诉求**: [Need 1], [Need 2]

### 3.2 Persona B: [角色名称]
- **背景**: [一句话描述]
- **核心痛点**:
    - [痛点 1]
    - [痛点 2]
- **主要诉求**: [Need 1], [Need 2]

---

## 4. 竞品分析 (Competitor Analysis)
> **MUC-R Model: Competitor**

| 维度 | 本产品 (Our Product) | 竞品 A ([Name]) | 竞品 B ([Name]) | 竞品 C ([Name]) |
| :--- | :--- | :--- | :--- | :--- |
| **核心功能** | [Feature List] | [Feature List] | [Feature List] | [Feature List] |
| **定价策略** | [Price Model] | [Price Model] | [Price Model] | [Price Model] |
| **优势** | [Strengths] | [Strengths] | [Strengths] | [Strengths] |
| **劣势** | [Weaknesses] | [Weaknesses] | [Weaknesses] | [Weaknesses] |

### 4.1 差异化优势 (USP)
- **我们为什么能赢**: [核心理由 1]
- **护城河**: [核心理由 2]

---

## 5. 产品路线图 (Roadmap)
> **MUC-R Model: Roadmap**

- **Phase 1 (MVP)**: [YYYY-Qx] - 核心目标: [Goal]
- **Phase 2 (Growth)**: [YYYY-Qx] - 核心目标: [Goal]
- **Phase 3 (Maturity)**: [YYYY-Qx] - 核心目标: [Goal]

---

## 6. 风险与对策
- [风险 1]: [描述] -> 对策: [Plan B]
- [风险 2]: [描述] -> 对策: [Plan B]



---
name: cbs-standard-development-guide
description: 定义 CBS (Core Baseline Standard) 标准文档本身的编写规范，确保所有标准文档结构统一、可解析、可审计。
license: Apache-2.0
compatibility: LNS v3.0+
metadata:
  version: 1.0
  author: LNS Governance Committee
  status: Active
---

# CBS-标准编写规范 (CBS Standard Development Guide)

## 1. 核心目的 (Purpose)
本规范是“标准的标准 (Meta-Standard)”。它定义了在 LNS 体系下编写任何 **CBS (Core Baseline Standard)** 文档必须遵守的结构、格式和质量要求。
其目的是确保所有规则文档（无论是关于代码、产品还是协作）都具备**高度的一致性**，从而能够被 AI Agent 零样本（Zero-Shot）准确解析和执行。

## 2. 解决的核心问题 (Problem Solved)
1.  **结构碎片化**: 以前的标准文档结构各异（有的写“背景”，有的写“目的”），导致 Agent 无法统一索引。
2.  **不可执行**: 大量标准使用模糊语言（如“尽量”、“原则上”），导致无法转化为自动化检查规则。
3.  **幻觉风险**: 缺乏对元数据和上下文的强制约束，容易导致 Agent 引用不存在的文件或版本。
4.  **维护困难**: 缺乏统一的元数据（YAML Frontmatter），导致标准版本管理混乱。

## 3. 适用场景 (When to Use)
本规范在以下场景强制生效：
1.  **新建标准**: 创建任何新的 `CBS-*.md` 文件时。
2.  **重构标准**: 对现有的规则文档进行标准化治理时。
3.  **审计标准**: 审查一个 Markdown 文件是否有资格被称为 "CBS Standard" 时。

---

## 4. 强制约束 (Mandatory Constraints)

### 4.1 文件命名与位置 (File Naming & Location)
- **命名格式**: `CBS-{领域}-{主题}.md` 或 `CBS-{主题}.md`。
    - ✅ `CBS-Python编程规范.md`
    - ✅ `CBS-SSRD-产品需求文档.md`
    - ❌ `python_guide.md` (非 CBS 前缀)
- **存放位置**: 必须位于 `rules/baselines/{领域}/` 目录下。

### 4.2 YAML Frontmatter (元数据)
所有 CBS 文档必须包含以下 YAML 头：
```yaml
---
name: {standard-unique-name}
description: {one-line-summary}
license: Apache-2.0
compatibility: {target-system-version}
metadata:
  version: {x.y}
  author: {role-name}
  status: Active | Deprecated | Draft
---
```

### 4.3 核心章节结构 (Core Header Structure)
文档内容**必须**包含以下三个一级标题，且**顺序不可变**：

#### 1. 核心目的 (Purpose)
> **Header**: `## 1. 核心目的 (Purpose)`
- **内容**: 一句话定义该标准“是什么”，以及它在 LNS 体系中的定位。

#### 2. 解决的核心问题 (Problem Solved)
> **Header**: `## 2. 解决的核心问题 (Problem Solved)`
- **内容**: 列出该标准旨在解决的具体痛点（Pain Points）。
- **格式**: 必须使用无序列表。

#### 3. 适用场景 (When to Use)
> **Header**: `## 3. 适用场景 (When to Use)`
- **内容**: 定义该标准在何时生效、被谁使用。
- **格式**: 必须使用无序列表，明确触发条件。

*(注：在此之后的章节（如 4. 规范正文、5. 示例）可根据具体内容自由定义，但建议保持逻辑清晰)*

### 4.4 内容质量 (Content Quality)
- **布尔化逻辑**: 规则必须是 Yes/No 可判断的，严禁使用“适当”、“原则上”、“尽量”。
- **反幻觉 (Anti-Hallucination)**:
    - 引用的文件路径必须真实存在。
    - 引用的外部标准必须有明确版本号。
    - 禁止臆造不存在的 LNS 内部术语。

---

## 5. 验收标准 (Verification Scorecard)
> **Pass Line**: 遵循 [CBS-大模型产物审计](../../rules/baselines/协作/CBS-大模型产物审计.md)。

| 维度 | 权重 | 检查项 (Checklist) | 致命伤 (Fatal Errors) |
| :--- | :--- | :--- | :--- |
| **结构合规性** | **50%** | - [ ] 包含 YAML Frontmatter？<br>- [ ] 包含 Purpose/Problem/WhenToUse 三大章节？ | - 缺 YAML<br>- 缺核心章节 |
| **可执行性** | 30% | - [ ] 规则是否清晰无歧义？<br>- [ ] 是否包含代码/模板示例？ | - 使用模糊词 |
| **反幻觉** | 20% | - [ ] 引用路径是否有效？<br>- [ ] 版本号是否明确？ | - 死链<br>- 臆造术语 |

---

## 6. 模板示例 (Template)

```markdown
---
name: cbs-example-standard
description: 示例标准
...
---

# CBS-示例标准

## 1. 核心目的 (Purpose)
定义...

## 2. 解决的核心问题 (Problem Solved)
1. ...
2. ...

## 3. 适用场景 (When to Use)
1. ...
2. ...

## 4. 规范正文
...
```


### RULE-AUDIT-P1-003: Audit Report Overview

| Field | Value |
| :--- | :--- |
| **Priority** | P1 (Major) |
| **Tags** | Reporting, Metadata |

#### 📝 Definition
评审报告 (`reports/audit_report.md`) 必须在 `Executive Summary` 之前包含 `Target Skill Overview` 章节，明确阐述以下三要素：
1. **Purpose**: 为什么要开发这个 SKILL？（开发背景/动机）
2. **Capabilities**: 这个 SKILL 能干什么？（核心能力）
3. **Problem Solved**: 这个 SKILL 解决了什么问题？（业务/工程价值）

#### ❌ Bad Example (Anti-Pattern)
```markdown
# Audit Report
## 1. Executive Summary
The skill scored 80/100...
```

#### ✅ Good Example (Best Practice)
```markdown
# Audit Report
## 1. Target Skill Overview
- **Purpose**: To enforce C++14 best practices...
- **Capabilities**: Detects raw pointers, enforces `make_unique`...
- **Problem Solved**: Eliminates memory leaks and legacy C++11 patterns...

## 2. Executive Summary
...
```

#### 🔍 Audit Logic
- **Check**: Verify presence of `Target Skill Overview` header.
- **Check**: Verify presence of keywords `Purpose`, `Capabilities`, `Problem Solved`.

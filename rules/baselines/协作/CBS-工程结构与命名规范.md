---
name: cbs-project-structure-and-naming
description: 定义 LNS 工程的目录结构与文件命名规范，确保跨平台兼容性与一致性。
license: Apache-2.0
compatibility: LNS v3.0+
metadata:
  version: 1.0
  author: LNS Architect
  status: Active
---

# CBS-工程结构与命名规范 (CBS Project Structure & Naming)

## 1. 核心目的 (Purpose)
建立 LNS 工程文件与目录的命名“宪法”，消除因命名随意导致的跨平台兼容性问题（如大小写敏感、空格转义），并降低认知负荷。

## 2. 解决的核心问题 (Problem Solved)
1.  **跨平台兼容性**: 解决 Windows (大小写不敏感) 与 Linux (大小写敏感) 之间的协作冲突。
2.  **脚本友好性**: 消除文件名中的空格和特殊字符，简化自动化脚本编写。
3.  **熵增**: 统一目录结构，防止项目随着规模扩大而变得杂乱无章。

## 3. 适用场景 (When to Use)
1.  **创建新文件/目录**: 新增 Skill、Agent 或文档时。
2.  **代码审查**: Review 提交的文件名是否合规。
3.  **重构**: 对旧遗留资产进行标准化迁移时。

---

## 4. 强制约束 (Mandatory Constraints)

### 4.1 通用命名法则 (General Naming Rules)
-   **Kebab-case (短横线)**: 所有**目录名**必须使用 `kebab-case`（全小写，短横线连接）。
    -   ✅ `feature-login-module`
    -   ❌ `FeatureLoginModule` (PascalCase)
    -   ❌ `feature_login_module` (snake_case, 仅限于 Python 脚本)
-   **Snake_case (下划线)**: 仅限于 **Python 脚本** (`.py`) 和部分配置文件，以符合语言生态习惯。
    -   ✅ `maintain_lns.py`
    -   ✅ `config_loader.py`
-   **No Spaces (无空格)**: 严禁文件名或目录名中包含空格。
    -   ✅ `user-guide.md`
    -   ❌ `User Guide.md`
-   **ASCII Only (推荐)**: 尽量使用 ASCII 字符。若必须使用中文（根据 LNS 中文优先原则），必须确保无空格且使用短横线连接。
    -   ✅ `prd-template.md`
    -   ✅ `cbs-产品需求文档.md`

### 4.2 目录结构规范 (Directory Structure)
-   **一级目录**: 必须全英文小写 + Kebab-case。
    -   ✅ `agents`, `skills`, `rules`
-   **二级目录 (Skills)**: 必须 Kebab-case。
    -   ✅ `skills/git-commit-skill`
    -   ❌ `skills/GitCommitSkill`
-   **二级目录 (Knowledge)**: 建议 Kebab-case，允许中文但严禁空格。
    -   ✅ `knowledge/http-protocol-guide`
    -   ✅ `knowledge/cpp20-high-performance`
    -   ❌ `knowledge/C++20 高性能实战` (含空格)

### 4.3 文件扩展名
-   Markdown: `.md`
-   Python: `.py`
-   JSON: `.json`
-   YAML: `.yaml` (不推荐 `.yml`)

---

## 5. 验收标准 (Verification Scorecard)
> **Pass Line**: 遵循 [CBS-大模型产物审计](../../rules/baselines/协作/CBS-大模型产物审计.md)。

| 维度 | 权重 | 检查项 (Checklist) | 致命伤 (Fatal Errors) |
| :--- | :--- | :--- | :--- |
| **命名合规** | 60% | - [ ] 目录名是否为 kebab-case？<br>- [ ] 是否无空格？ | - 包含空格<br>- 使用 PascalCase |
| **结构合规** | 40% | - [ ] 是否归档在正确的一级目录下？ | - 根目录混乱 |

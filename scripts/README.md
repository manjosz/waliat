---
name: scripts
description: 自动化维护脚本
license: Apache-2.0
compatibility: LNS v3.0+
metadata:
  version: 1.0
  author: LNS Architect
---

# 维护脚本 (Scripts)

## 1. 为什么要用这个
Scripts 是 LNS 体系的“双手”。它将重复性的维护工作（如检查规范、迁移数据、生成索引）自动化，确保标准不仅仅是文档，而是强制执行的代码。

## 2. 产生这个的历史背景
依靠人工执行标准（如“记得检查文件名”）是不可靠的。Code is Law，将标准固化为脚本，是工程化的必经之路。

## 3. 解决了什么问题
-   **效率低下**: 自动化替代手工劳动。
-   **执行遗漏**: 机器不会忘记检查任何一个文件。
-   **标准落地**: `lint_lns_global.py` 等工具强制保障了 LNS 标准的实施。

## 4. 怎么使用
1.  **查看**: 运行 `python script_name.py --help` 查看用法。
2.  **执行**: 在终端运行脚本。
3.  **集成**: 可集成到 CI/CD 流水线中自动运行。

## 5. 使用相关示例
-   `python scripts/lint_lns_global.py`: 全局检查 LNS 规范合规性。
-   `python scripts/fix_front_matter.py`: 自动修复缺失的 Front Matter。
-   `python scripts/maintain_lns.py merge-lns`: 合并文档。

## 6. 标准与约束
-   **语言**: **必须** 使用 Python。
-   **版本**: **必须** 兼容 Python >= 3.14，且包含版本检查逻辑。
-   **命名**: `snake_case.py` (e.g., `lint_lns_global.py`)。
-   **自文档化**: 必须包含 `--help` 和清晰的文档字符串。
-   **定位区分**: 本目录仅包含通用工程运维脚本，特定规则的验证脚本请放置于 `rules/automation/` (参见 `rules/README.md` 中的“司法与行政分离”原则)。

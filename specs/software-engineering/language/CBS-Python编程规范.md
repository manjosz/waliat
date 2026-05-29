---
name: CBS-Python编程规范
description: 本工程体系 Python 编程风格与工程规范 (含代码注释标准)
license: Apache-2.0
compatibility: Python 3.14+
metadata:
  version: 1.2
  author: Project Architect
  status: Active
---

# CBS-Python编程规范

## 1. 核心目的 (Purpose)
Python 是 本工程体系中自动化脚本（Hands）和部分 Agent 逻辑的核心语言。统一的编程规范是保证代码可读性、可维护性和减少协作摩擦的基础。
代码是写给人看的，顺便给机器运行。随着 本工程体系的自动化程度提高，脚本和工具的维护成本主要来自认知负荷。标准化的注释能显著降低理解成本，确保“设计意图”不随人员更迭而丢失。

## 2. 解决的核心问题 (Problem Solved)
-   **风格统一**: 强制 snake_case 命名，统一缩进与换行。
-   **版本兼容**: 明确要求 Python 3.14+，避免语法版本冲突。
-   **认知一致性**: 统一所有文件的“说明书”格式。
-   **设计回溯**: 强制记录“为什么这么做”（Design Rationale），防止 Chesterton's Fence（切斯特顿栅栏）现象。
-   **工程质量**: 规范了异常处理、日志记录和文档字符串格式，使得自动化检查成为可能。

### 1.1 历史背景 (Background)
在本工程早期，脚本散落在各个目录，风格各异（有的用 snake_case，有的用 camelCase），且缺乏统一的版本约束，导致环境迁移时经常报错。
同时，部分脚本缺乏头部说明，导致维护者不知道脚本的适用范围和风险；函数 Docstring 格式不统一，导致自动化文档生成工具失效；关键算法缺乏 rationale（设计理由），导致后人不敢重构。

## 3. 适用场景 (When to Use)
1.  **新建文件**: 编写脚本时严格遵循本规范，复制标准文件头模板。
2.  **编写函数**: 使用 IDE 插件或手动填补 Docstring 模板，确保包含所有必需章节。
3.  **检查**: 提交代码前运行 `rules/automation/linters/check_comments.py` 验证合规性。
4.  **引用**: 在 Prompt 中要求 Agent "Follow CBS-Python Standard"。

## 5. 使用相关示例

### 5.1 文件头示例 (Standard File Header)
```python
#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
File Overview:
    [文件功能概述] 该脚本用于扫描全库并生成 SSOT 评分报告。
    清晰描述该脚本解决的核心问题和业务场景。

Design Rationale:
    [设计思路] 采用 AST 解析而非正则匹配，以确保对类和函数结构的准确识别。
    阐述选择当前实现方案的技术原因和业务考量。

Dependencies:
    - python >= 3.14
    - external: pyyaml
    - internal: rules/automation/linters

Version Info:
    - Created: 2026-02-10 by Project Architect
    - Updated: 2026-02-11 by Maintainer (Refactor to meet standards)
"""
```

### 5.2 函数/方法示例 (Standard Docstring)
```python
def calculate_score(metrics: dict) -> float:
    """
    Purpose:
        [函数用途] 根据输入的指标字典计算最终的归一化分数。

    Args:
        metrics (dict): 包含各项原始指标的字典。
            - key: 指标名称 (str)
            - value: 原始数值 (int/float)
            Constraint: value 必须 >= 0。

    Returns:
        float: 0-100 之间的标准分。
            - 业务含义: 80分以上为合格，100分为卓越。

    Raises:
        ValueError: 当输入指标包含负数时抛出。

    Rationale:
        [实现原理] 采用加权平均法，权重配置硬编码在 config 中以保证幂等性。
    """
    return 0.0
```

## 6. 标准与约束

### 6.1 基础规范
-   **版本**: 必须兼容 **Python 3.14+**，脚本头部必须包含版本检查 `if sys.version_info < (3, 14): ...`。
-   **命名**:
    -   文件/模块: `snake_case.py`
    -   函数/变量: `snake_case`
    -   类名: `CapWords` (PascalCase)
    -   常量: `UPPER_CASE`
-   **编码**: 必须使用 `UTF-8` 无 BOM。
-   **类型提示**: 强烈建议使用 Type Hints (`typing`)。

### 6.2 文件级注释 (File Header)
必须包含以下四个段落（Key 必须严格匹配）：
-   `File Overview`: 清晰描述核心问题和业务场景。
-   `Design Rationale`: 阐述技术选型和业务考量。
-   `Dependencies`: 列出依赖。
-   `Version Info`: 维护记录。

### 6.3 函数级注释 (Docstring)
必须包含以下五个段落：
-   `Purpose`: 用途。
-   `Args`: 参数说明（含类型和约束）。
-   `Returns`: 返回值说明（含结构和含义）。
-   `Raises`: 异常说明。
-   `Rationale`: 实现理由（为什么这么写）。

### 6.4 行内/块级注释
-   **原则**: 解释“Why”而不是“What”。
-   **强制场景**:
    -   **复杂逻辑块**: 前必须有段落注释，说明整体目标。
    -   **关键计算**: 在算法核心步骤添加详细解释。
    -   **性能优化**: 说明优化的背景和权衡。
    -   **边界条件**: 解释特殊处理的原因。
    -   **Workaround**: 临时方案必须标注 `# TODO(Workaround): ...` 并说明后续计划。
    -   **外部引用**: 引用算法或规范必须注明 Source。

### 6.5 质量控制
-   **覆盖率**: 100% Public API（模块级变量、类、公开函数）必须有文档。
-   **语言**: 必须使用详细、结构化的中文说明。
-   **一致性**: 代码修改时必须同步更新注释。

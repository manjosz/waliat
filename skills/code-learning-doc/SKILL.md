---
name: code-learning-doc
description: WHEN 需要分析源码并生成学习文档 THEN 使用本技能进行多语言代码分析并生成标准化学习文档
license: Apache-2.0
compatibility: LNS v3.0+
metadata:
  version: 1.5.0
  author: LNS Developer
  type: code-analysis
---

# 代码学习文档生成技能 / Code Learning Document Generation Skill

## Overview / 概述

为代码库提供自动化的学习文档生成服务，支持多语言代码分析，确保生成的文档100%基于源码，准确描述架构层次和模块结构。

## Capabilities / 能力

| 能力          | 描述                                                                  | 脚本                        |
| ----------- | ------------------------------------------------------------------- | ------------------------- |
| **多语言代码分析** | 支持对 C/C++、Python、Java、Go、Rust、JavaScript、TypeScript 七种编程语言的源码进行静态分析 | `code_analyzer.py`        |
| **自动文档生成**  | 基于源码分析结果，自动生成标准化、结构化的学习文档                                           | `doc_generator.py`        |
| **架构层次识别**  | 自动识别和分析项目的架构层次结构，生成准确的架构描述                                          | `doc_generator.py`        |
| **第三方库分析**  | 识别并分析项目中使用的第三方库，提供详细的使用说明和替代方案                                      | `doc_generator.py`        |
| **学习路径生成**  | 根据源码结构和依赖关系，生成合理的学习路径                                               | `doc_generator.py`        |
| **文档覆盖率检查** | 确保生成的文档对源码的100%覆盖                                                   | `doc_coverage_checker.py` |
| **模板化输出**   | 基于标准化模板生成文档，确保文档结构一致性                                               | `doc_generator.py`        |
| **批量处理**    | 支持对整个项目的批量分析和文档生成                                                   | `doc_generator.py`        |

## Workflow / 工作流程

1. **源码分析**：对指定源码目录进行静态分析，提取文件结构、依赖关系、类和函数定义等信息
2. **架构识别**：基于目录结构和文件内容，识别项目的架构层次和模块划分
3. **文档生成**：基于分析结果，按照标准模板生成学习文档
4. **第三方库分析**：识别项目中使用的第三方库，生成详细的库信息描述
5. **文档组织**：按照模块结构组织文档，确保文档结构清晰
6. **覆盖率检查**：验证生成的文档是否对源码进行了100%覆盖
7. **输出结果**：将生成的文档输出到指定目录

## Constraints / 约束条件

1. **源码依赖**：必须提供完整的源码目录，否则无法进行分析
2. **语言支持**：仅支持指定的七种编程语言，其他语言可能分析结果不准确
3. **分析深度**：分析深度默认为3级目录，超过此深度的文件可能被视为同一模块
4. **文件大小**：单个文件大小超过10MB时，可能会影响分析性能
5. **依赖分析**：仅分析源码中的直接依赖关系，不分析间接依赖
6. **文档输出**：文档输出格式为Markdown，不支持其他格式
7. **标准规范**："学习指南与项目概述.md"文档必须参考标准模板，包含项目概述、架构设计、源码结构、学习路径等内容
8. **架构层次准确性**："学习指南与项目概述.md"必须完整且100%准确描述被分析工程的架构层次，包括层级关系、模块划分和核心组件
9. **源码基础**：生成的学习文档必须100%以源码为主，不得有任何幻觉内容，不得自由发挥
10. **第三方库描述**：对于工程中引用的第三方库，必须在"学习指南与项目概述.md"中进行详细描述，包括使用原因、跨平台性、优势、现代替代方案及理由、资源访问地址
11. **文档覆盖率**：确保生成的文档对源码的100%覆盖，每个源码文件都应有对应的文档描述
12. **架构图生成**：必须基于源码分析结果生成架构层次图，准确反映项目的模块化结构
13. **源码引用位置**：学习文档中涉及到的源码必须给出完整的源码引用位置，包括文件路径和行号（如果适用）
14. **目录结构规范**：学习文档根目录名为"项目名+（概述）"，学习指南与项目概述.md必须放在根目录下，根目录下的子目录命名规范为"序号+概述"，序号从00开始递增，每个目录下的文档序号从00开始递增
15. **目录与源码对应**：生成的目录结构必须与源码的架构层次一致，确保文档结构准确反映源码组织

## Resources / 资源

- **脚本**：[scripts/README.md](scripts/README.md)
- **模板**：[templates/README.md](templates/README.md)
- **参考文档**：[references/README.md](references/README.md)
- **配置文件**：config/library\_descriptions.json、config/project\_config.json

## Verification / 验证

验证 code-learning-doc 功能：

```bash
# 测试代码分析
python scripts/code_analyzer.py --source-dir "e:\solo-park\reference\open_source\srs" --language "C++" --output "analysis_result.json"

# 测试文档生成
python scripts/doc_generator.py --analysis-file "analysis_result.json" --output-dir "e:\solo-park\reference\analysis\srs"

# 测试文档覆盖率检查
python scripts/doc_coverage_checker.py --source-dir "e:\solo-park\reference\open_source\srs" --doc-dir "e:\solo-park\reference\analysis\srs"
```

预期输出：

- 代码分析: ✅ 成功提取源码结构和依赖关系
- 文档生成: ✅ 成功生成标准化学习文档
- 覆盖率检查: ✅ 文档对源码的100%覆盖

## 输入输出示例 / Input/Output Examples

### 输入 / Input

```json
{
  "source_dir": "e:\solo-park\reference\open_source\srs",
  "language": "C++",
  "output_dir": "e:\solo-park\reference\analysis\srs",
  "config": {
    "analysis_depth": 3,
    "include_patterns": true
  }
}
```

### 输出 / Output

```json
{
  "status": "success",
  "message": "文档生成成功",
  "output_dir": "e:\solo-park\reference\analysis\srs",
  "files_generated": 42,
  "coverage": "100%"
}
```

## 详细文档

详细的技术文档、模板说明、配置文件格式和脚本说明请参考 [references/README.md](references/README.md)。


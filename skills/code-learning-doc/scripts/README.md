# Scripts 说明

本目录包含代码学习文档生成技能的核心脚本。

## 脚本列表

### 1. code_analyzer.py

代码结构分析脚本

**功能**:
- 分析源码文件结构、依赖关系、类和函数
- 支持多种编程语言

**使用方法**:
```bash
python code_analyzer.py --source-dir <源码目录> --language <语言> --output <输出文件>
```

**参数说明**:
- `--source-dir`: 源码目录路径（必需）
- `--language`: 编程语言，可选值：cpp, python, java, go, rust, javascript, typescript（默认：cpp）
- `--output`: 分析结果输出文件（默认：analysis.json）

### 2. doc_generator.py

文档生成脚本

**功能**:
- 基于代码分析结果生成标准化Markdown学习文档
- 自动生成"学习指南与项目概述.md"文档
- 支持自定义模板和配置文件

**使用方法**:
```bash
python doc_generator.py --analysis-file <分析文件> --output-dir <输出目录> [--config-dir <配置目录>] [--template <模板文件>]
```

**参数说明**:
- `--analysis-file`: 分析结果JSON文件路径（必需）
- `--output-dir`: 文档输出目录（必需）
- `--config-dir`: 配置文件目录（可选）
- `--template`: 自定义模板文件路径（可选）

### 3. doc_coverage_checker.py

覆盖率检查脚本

**功能**:
- 检查学习文档对工程代码的覆盖程度
- 验证"学习指南与项目概述.md"是否存在
- 生成覆盖率报告

**使用方法**:
```bash
python doc_coverage_checker.py --doc-dir <文档目录> --source-dir <源码目录> --language <语言> [--output <输出文件>]
```

**参数说明**:
- `--doc-dir`: 学习文档目录路径（必需）
- `--source-dir`: 源码目录路径（必需）
- `--language`: 编程语言（默认：cpp）
- `--output`: 覆盖率报告输出文件（默认：coverage_report.md）

### 4. doc_structure_optimizer.py

结构优化脚本

**功能**:
- 优化学习文档的目录结构
- 文档自动分类和编号
- 生成新的索引文件

**使用方法**:
```bash
python doc_structure_optimizer.py --doc-dir <文档目录> --output-dir <输出目录> [--structure <结构配置>]
```

**参数说明**:
- `--doc-dir`: 源文档目录路径（必需）
- `--output-dir`: 优化后文档目录（必需）
- `--structure`: 目录结构配置文件（可选）

### 5. logger.py

日志工具模块

**功能**:
- 提供统一的日志输出格式
- 支持日志级别控制
- 日志同时输出到控制台和文件

**使用方法**:
```python
from logger import get_logger, log_step, log_success, log_error

logger = get_logger()
logger.info("信息日志")
logger.debug("调试日志")
logger.warning("警告日志")
logger.error("错误日志")

# 便捷函数
log_step("STEP1", "执行步骤")
log_success("STEP1", "执行成功")
log_error("STEP1", Exception("错误对象"))
```

## 日志输出

日志文件保存在 `../logs/` 目录下，按日期命名：
```
logs/code-learning-doc_YYYYMMDD.log
```

## 依赖

所有脚本使用Python标准库，无需额外安装第三方包。

如需运行单元测试，需要pytest：
```bash
pip install pytest
```
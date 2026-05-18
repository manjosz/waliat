# Python Codex

> PANGGOU 体系的 Python 编码标准与工具集

## 概述

Python Codex 是 PANGGOU 体系中专门针对 Python 开发的 Skill，提供完整的编码规范、代码检查工具和项目模板。

## 核心特性

- **强制规范**：Python >= 3.12、类型注解、文档字符串
- **代码检查**：ruff、mypy、pytest 集成
- **自动格式化**：black、isort 自动格式化
- **项目模板**：快速创建符合规范的 Python 项目

## 目录结构

```
python-codex/
├── SKILL.md                   # Skill 定义
├── README.md                  # 本文件
├── references/
│   └── coding-standards.md     # Python 编码规范
├── scripts/
│   ├── check_python.py        # 快速检查
│   ├── full_check.py           # 完整检查
│   ├── format_code.py          # 代码格式化
│   └── type_check.py           # 类型检查
├── templates/
│   ├── module_template.py      # 模块模板
│   ├── class_template.py       # 类模板
│   └── function_template.py    # 函数模板
├── examples/
│   ├── README.md
│   └── user_manager.py         # 示例代码
├── configs/
│   ├── ruff.toml               # ruff 配置
│   └── mypy.ini                # mypy 配置
└── requirements.txt            # 开发依赖
```

## 快速开始

### 1. 安装依赖

```bash
pip install -r requirements.txt
```

### 2. 检查代码

```bash
# 快速检查单个文件
python scripts/check_python.py your_file.py

# 完整项目检查
python scripts/full_check.py /path/to/project
```

### 3. 格式化代码

```bash
python scripts/format_code.py /path/to/project
```

### 4. 类型检查

```bash
python scripts/type_check.py /path/to/project
```

## 编码规范要点

| 要求 | 标准 |
|------|------|
| Python 版本 | >= 3.12 |
| Shebang | `#!/usr/bin/env python3` |
| 文件编码 | UTF-8 without BOM |
| 类型注解 | 强制要求 |
| 文档字符串 | Google Style |
| 行长度 | 最大 120 字符 |
| 命名风格 | snake_case（函数/变量）、PascalCase（类） |

## 详细文档

- [Python 编码规范](references/coding-standards.md) - 完整的编码标准
- [SKILL.md](SKILL.md) - Skill 定义与使用说明

## 模板使用

从 `templates/` 目录复制模板到你的项目：

```bash
cp python-codex/templates/module_template.py your_module.py
```

## CI/CD 集成

在 `.github/workflows/lint.yml` 中添加：

```yaml
- name: Python 代码检查
  run: |
    pip install ruff mypy pytest
    ruff check .
    mypy .
    pytest
```

## 相关 Skill

- [panggou-compliance-checker](../panggou-compliance-checker/) - PANGGOU 合规检查
- [cpp-universal-coding-standard](../cpp-universal-coding-standard/) - C++ 编码标准

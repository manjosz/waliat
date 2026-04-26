# CHANGELOG Auditor Scripts

本目录包含 CHANGELOG.md 创建和审计的脚本工具。

## 脚本列表

| 脚本 | 功能 | 使用方法 |
|:---|:---|:---|
| `create_changelog.py` | 创建新的 CHANGELOG.md | `python create_changelog.py [--output PATH]` |
| `audit_changelog.py` | 审计现有 CHANGELOG.md | `python audit_changelog.py [--input PATH]` |
| `add_version.py` | 添加新版本条目 | `python add_version.py --version X.Y.Z --date YYYY-MM-DD` |

## 使用示例

### 创建 CHANGELOG

```bash
# 在当前目录创建
python create_changelog.py

# 指定输出路径
python create_changelog.py --output /path/to/project/CHANGELOG.md
```

### 审计 CHANGELOG

```bash
# 审计当前目录的 CHANGELOG.md
python audit_changelog.py

# 指定输入文件
python audit_changelog.py --input /path/to/CHANGELOG.md

# 输出 JSON 格式报告
python audit_changelog.py --format json
```

### 添加版本条目

```bash
# 添加新版本
python add_version.py --version 2.2.0 --date 2024-01-20

# 添加预发布版本
python add_version.py --version 2.2.0-beta.1 --date 2024-01-15
```

## 审计报告格式

审计完成后会生成报告，包含：

1. **总分**：0-100 分
2. **各项得分**：文件属性、标题声明、版本号、日期、变更类型、条目质量、违规内容
3. **问题列表**：具体问题描述和修复建议
4. **修复建议**：针对每个问题的具体修复方案

## 依赖

- Python 3.8+
- 无外部依赖（仅使用标准库）

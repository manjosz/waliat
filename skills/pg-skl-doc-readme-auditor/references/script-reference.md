# README Auditor 脚本参考

## 1. audit\_readme.py

### 1.1 功能描述

审计 README.md 文件的完整性和规范性，确保符合 README Auditor Specification v2.0.0 标准。

### 1.2 使用方法

```bash
# 基本用法
python scripts/audit_readme.py README.md

# 审计项目根目录的 README.md
python scripts/audit_readme.py /path/to/project/README.md
```

### 1.3 参数说明

| 参数   | 类型     | 必填 | 说明                  |
| ---- | ------ | -- | ------------------- |
| 文件路径 | string | 是  | 要审计的 README.md 文件路径 |

### 1.4 返回码

| 返回码 | 说明                           |
| --- | ---------------------------- |
| 0   | 审计通过（得分 >= 85，无违规，自检 >= 3/5） |
| 1   | 审计未通过或文件不存在                  |

### 1.5 覆盖标准

| 检查类别   | 检查项数   | 分值      |
| ------ | ------ | ------- |
| 基本属性   | 5      | 20      |
| 核心内容结构 | 15     | 45      |
| 严格边界   | 6      | 20      |
| 加分项    | 5      | 10      |
| 自检清单   | 5      | 5       |
| **总计** | **36** | **100** |

***

## 2. create\_readme.py

### 2.1 功能描述

基于标准模板创建符合规范的 README.md 文件，支持多语言。

### 2.2 使用方法

```bash
# 创建英文 README
python scripts/create_readme.py "My Project" "项目描述" "功能1" "功能2" "功能3"

# 创建中文 README
python scripts/create_readme.py "我的项目" "项目描述" "功能1" "功能2" -l zh-CN
```

### 2.3 参数说明

| 参数   | 类型        | 必填 | 说明                   |
| ---- | --------- | -- | -------------------- |
| 项目名称 | string    | 是  | 项目名称                 |
| 项目描述 | string    | 是  | 一句话价值主张              |
| 特性   | string\[] | 否  | 核心特性列表（最多10个）        |
| -l   | string    | 否  | 语言代码（en/zh-CN，默认 en） |

### 2.4 返回码

| 返回码 | 说明        |
| --- | --------- |
| 0   | 创建成功      |
| 1   | 参数错误或创建失败 |

### 2.5 生成模板结构

生成的 README.md 包含以下章节：

- 项目标题与徽章
- 一句话价值主张
- ✨ Features（特性列表）
- 📌 Status（项目状态）
- 📦 Install（安装命令）
- 🛠 Usage（使用示例）
- 📖 Documentation（文档链接）
- 🤝 Contributing（贡献引导）
- 📄 License（许可证）

***

## 3. 脚本规范

所有脚本必须遵守以下规范：

| 要求       | 说明                             |
| -------- | ------------------------------ |
| UTF-8 编码 | 必须使用 `# -*- coding: utf-8 -*-` |
| 平台兼容     | 支持 Windows、Linux、macOS         |
| 路径处理     | 使用 `pathlib` 处理文件路径            |
| 异常处理     | 包含完整的 try-except 块             |
| 编码声明     | 输出必须为 UTF-8                    |
| 错误处理     | 提供明确的错误信息和返回码                  |

***


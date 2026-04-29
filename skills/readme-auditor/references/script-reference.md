# README Auditor 脚本参考

## 1. audit_readme.py

### 功能描述
审计 README.md 文件的完整性和规范性

### 使用方法

```bash
python scripts/audit_readme.py --file README.md
```

### 参数说明

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| --file | string | 是 | 要审计的 README.md 文件路径 |

### 返回码

| 返回码 | 说明 |
|--------|------|
| 0 | 审计完成 |
| 1 | 文件不存在或审计失败 |

## 2. create_readme.py

### 功能描述
创建符合标准格式的 README.md 文件

### 使用方法

```bash
python scripts/create_readme.py --name "My Project" --description "项目描述"
```

### 参数说明

| 参数 | 类型 | 必填 | 说明 |
|------|------|------|------|
| --name | string | 是 | 项目名称 |
| --description | string | 是 | 项目描述 |
| --output | string | 否 | 输出文件路径（默认 README.md） |

### 返回码

| 返回码 | 说明 |
|--------|------|
| 0 | 创建成功 |
| 1 | 参数错误或创建失败 |

## 3. 脚本规范

所有脚本必须遵守：

- 使用 UTF-8 编码
- 支持跨平台运行（Windows、Linux、macOS）
- 使用 pathlib 处理路径
- 包含异常处理

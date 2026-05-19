# CMake Codex 脚本参考

## 脚本列表

### main.py

**功能**: CMake Codex 主入口脚本

**命令格式**:
```bash
python scripts/main.py [options]
```

**参数说明**:

| 参数 | 缩写 | 类型 | 说明 |
|------|------|------|------|
| `--help` | `-h` | - | 显示帮助信息 |
| `--version` | `-v` | - | 显示版本信息 |

**返回值**:
- 0: 执行成功
- 非零: 执行失败

**示例**:
```bash
# 显示帮助
python scripts/main.py --help

# 执行功能
python scripts/main.py --option value
```

## 脚本开发规范

### 文件命名
- 使用 snake_case 命名
- 测试脚本以 `test_` 开头，放在 tests/ 目录

### 代码风格
- 遵循 PEP 8 规范
- 使用 type hints
- 添加 docstring

### 错误处理
- 使用 try-except 捕获异常
- 记录错误日志
- 返回明确的错误码

### 跨平台要求
- 使用 `platform.system()` 检测平台
- 使用 `pathlib` 处理路径
- 设置 UTF-8 编码输出
- 指定 `encoding='utf-8'` 参数执行外部命令

## 依赖管理

### Python 依赖
- 在根目录的 `requirements.txt` 中声明依赖
- 使用 `pip install -r requirements.txt` 安装

### 第三方工具依赖
- 在 SKILL.md 的 `metadata.requires_toolsets` 中声明
- 确保工具集已正确配置

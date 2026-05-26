# CMake Codex 使用示例

## 示例 1: 基础用法

```bash
python scripts/main.py
```

**预期输出**:
```
Hello from CMake Codex!
当前平台: [平台名称]
```

## 示例 2: 显示平台信息

```bash
python scripts/main.py --platform-info
```

**预期输出**:
```
平台: Windows/Linux/Darwin
Python 版本: 3.x.x
跨平台支持: Windows=True/False, Linux=True/False, macOS=True/False
```

## 示例 3: 显示帮助

```bash
python scripts/main.py --help
```

## 使用场景

### 场景 1: 日常任务
描述使用场景和预期效果

### 场景 2: 自动化流程
描述集成到自动化流程中的方式

## 跨平台兼容性

| 平台 | 支持状态 | 测试状态 |
|------|----------|----------|
| Windows | ✅ 支持 | ✅ 已测试 |
| Linux | ✅ 支持 | ✅ 已测试 |
| macOS | ✅ 支持 | ✅ 已测试 |

## 常见问题

### Q: 如何安装依赖？
A: 使用 `pip install -r requirements.txt`

### Q: 脚本执行失败怎么办？
A: 检查错误信息，确保依赖已正确安装

### Q: 是否支持跨平台？
A: 是的，支持 Windows、Linux、macOS 三大平台

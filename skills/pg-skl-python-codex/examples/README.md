# python-codex Skill 示例

本目录包含符合 PANGGOU Python Codex 规范的示例代码。

## 示例列表

| 文件 | 说明 |
|------|------|
| `user_manager.py` | 用户管理模块，展示类、类型注解、文档字符串的最佳实践 |

## 运行示例

```bash
# 安装依赖
pip install -r requirements.txt

# 运行示例
python examples/user_manager.py
```

## 学习路径

1. 从 `user_manager.py` 开始，了解完整的代码结构
2. 参考 `references/coding-standards.md` 理解编码规范
3. 使用模板文件创建新模块

## 规范检查

```bash
# 检查示例代码
python scripts/check_python.py examples/

# 完整检查
python scripts/full_check.py examples/
```

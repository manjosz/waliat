# Scripts

## 脚本列表

| 脚本 | 功能 | 用法 |
| :--- | :--- | :--- |
| `create_agent.py` | 创建新 Agent | `python create_agent.py <agent-name>` |
| `audit_agent.py` | 审计 Agent 合规性 | `python audit_agent.py <agent-path>` |
| `fix_agent.py` | 修复缺失的目录和文件 | `python fix_agent.py <agent-path>` |
| `ci_check.py` | CI/CD 质量门禁 | `python ci_check.py <agents-dir>` |

## 工作流

```
创建: create_agent.py → 生成完整目录结构
审计: audit_agent.py → 输出合规性报告
修复: fix_agent.py → 补充缺失内容
集成: ci_check.py → 批量质量检查
```

## 依赖

- Python 3.8+
- 标准库: `os`, `json`, `pathlib`

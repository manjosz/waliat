# Assets

## 文件列表

| 文件 | 说明 |
| :--- | :--- |
| `agent-template.md` | Agent README.md 模板 |
| `memory-templates/` | 记忆体 JSON 模板 |

## 模板使用

### Agent 模板

复制模板创建新 Agent：

```bash
cp assets/agent-template.md agents/NewAgent/README.md
```

### 记忆体模板

创建记忆体时引用：

```bash
cp assets/memory-templates/short-term.json agents/NewAgent/memory/short-term/session.json
```

## 变量说明

- `{AgentName}` - Agent 名称
- `{version}` - 版本号
- `{timestamp}` - 时间戳

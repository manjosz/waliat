# References

## 核心标准

| 文档 | 说明 |
| :--- | :--- |
| [CBS-Agent.md](../../rules/baselines/大模型规范/CBS-Agent.md) | **SSOT** - Agent 构建唯一标准 |
| [CBS-Agent-Skill.md](../../rules/baselines/大模型规范/CBS-Agent-Skill.md) | Skill 构建元协议 |

## Agent 结构速查

### 强制目录结构

```
agents/
└── AgentName/
    ├── README.md          # Agent 说明文档
    ├── assets/            # 资产目录
    │   ├── data/          # 数据存储
    │   └── examples/      # 示例文件
    ├── prompts/           # 提示词目录
    ├── tests/             # 测试目录
    ├── references/        # 参考资料
    ├── scripts/           # 脚本文件
    └── memory/            # 记忆体目录
        ├── short-term/    # 短期记忆
        ├── long-term/     # 长期记忆
        └── context/       # 上下文记忆
```

### 核心约束

1. **Thin Agent**: Agent 目录严禁包含代码
2. **Sibling Memory**: 记忆托管在 `../skills/` 下
3. **Mandatory Structure**: 无论是否使用，必须创建所有目录

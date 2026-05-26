# wl-skl-agent-creator

Agent 生成与审计器，管理 Agent 全生命周期，确保符合 Agent 规范。

## 功能特点

- **创建 Agent**: 初始化符合规范的 Agent 目录结构
- **审计 Agent**: 扫描 Agent 目录，输出结构化数据供 LLM 审计判断
- **修复 Agent**: 修复 Agent 结构问题（缺失文件、代码块移除、文件归并）
- **CI/CD 检查**: 批量质量门禁

## 目录结构

```text
wl-skl-agent-creator/
├── SKILL.md
├── README.md
├── CHANGELOG.md
├── scripts/
│   ├── create_agent.py
│   ├── audit_agent.py
│   ├── fix_agent.py
│   └── ci_check.py
├── tests/
│   └── test_agent_creator.py
├── assets/
│   ├── data/audit_reports/
│   └── examples/
└── references/
    ├── specs.md
    └── specs-audit.md
```

## 使用场景

- 创建新 Agent 角色时
- 检查 Agent 是否符合规范时
- 审计发现 Agent 存在问题需要修复时
- Git 提交前或发布前进行质量门禁时

## 许可证

MIT License

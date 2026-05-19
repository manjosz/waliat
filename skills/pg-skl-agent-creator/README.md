# pg-skl-agent-creator

## 介绍

Agent 生成与审计器，用于管理 Agent 全生命周期，确保符合 CBS-Agent 规范。**强制**使用 `.walilns/skills/pg-skl-memory-management` SKILL 管理记忆体。

## 功能特点

- **创建 Agent**: 快速初始化符合 CBS-Agent 规范的 Agent 目录结构
- **审计 Agent**: 自动检查 Agent 是否符合规范要求
- **修复 Agent**: 自动修复 Agent 结构问题
- **CI/CD 检查**: 批量质量门禁，确保代码提交前的质量
- **质量审计**: 所有操作必须调用 `skl-大模型输出质量审计器`，评分 ≥ 85 才算完成

## 目录结构说明

```
pg-skl-agent-creator/
├── SKILL.md          # 技能定义文件
├── README.md          # 项目说明文档
├── CHANGELOG.md       # 版本变更记录
├── requirements.txt   # 依赖声明
├── scripts/           # 执行脚本目录
│   ├── create_agent.py
│   ├── audit_agent.py
│   ├── fix_agent.py
│   └── ci_check.py
├── tests/             # 测试脚本目录
├── assets/            # 资源文件目录
│   ├── data/
│   │   └── audit_reports/
│   └── examples/
└── references/        # 参考文档目录
    ├── specs.md
    ├── specs-audit.md
    ├── specs-closure-checklist.md
    └── script-reference.md
```

## 使用场景

- 创建新 Agent 角色时
- 检查 Agent 是否符合 CBS-Agent 规范时
- 审计发现 Agent 存在问题需要修复时
- Git 提交前或发布前进行质量门禁时

## 跨平台支持

- ✅ Windows
- ✅ Linux
- ✅ macOS

## 许可证

MIT License

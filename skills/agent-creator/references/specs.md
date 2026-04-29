# Agent Specification

**唯一真理源（SSOT）**：本文件是 agent-creator 技能的唯一规范来源，定义 Agent 创建与审计的核心规则。

**跨平台支持**: Windows、Linux、macOS

## 1. 目的与原则

### 1.1 核心目标
- 创建符合 CBS-Agent 规范的 Agent 目录结构
- 审计 Agent 是否符合规范要求
- 修复 Agent 结构问题
- 提供 CI/CD 质量门禁能力

### 1.2 核心原则
- **强制记忆管理**: 必须使用 `.walilns/skills/memory-management` SKILL
- **Thin Agent**: Agent 目录严禁包含代码和数据文件
- **质量审计**: 所有操作必须调用质量审计器，评分 ≥ 85 才算完成

## 2. Agent 目录结构

```
agent-name/
├── agent-name.md       # 主定义文件
├── prompts/           # 提示词目录
├── tests/             # 测试目录
├── assets/            # 资源目录
├── references/        # 参考文档
├── .meta/             # 元数据
└── memory/            # 记忆目录（由 memory-management SKILL 管理）
```

## 3. 边界约束

### 3.1 必须遵守
- 必须支持 Windows、Linux、macOS 三大平台
- 必须使用 UTF-8 编码
- 必须使用 pathlib 处理路径
- 必须引用 `skl-agents-memory` Skill

### 3.2 禁止行为
- 禁止硬编码路径分隔符
- 禁止包含 `scripts/`、`data/` 目录（memory/ 除外）

## 4. 验证标准

| 验证项 | 通过标准 |
|--------|----------|
| 跨平台测试 | 在 Windows、Linux、macOS 上均能正常运行 |
| 目录结构 | 符合标准 Agent 目录结构 |
| 记忆管理 | 引用 memory-management SKILL |
| 质量评分 | 审计评分 ≥ 85 |

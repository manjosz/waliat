# Agent Creator Scripts

本目录包含用于创建、审计和修复 LNS Agent 的脚本工具。

## 脚本列表

### 1. create_agent.py - Agent 创建器
**用途**: 创建新的 Agent，强制创建所有规定的文件夹和记忆体

**用法**:
```bash
python scripts/create_agent.py <agent-name> --title <title> --desc <description>
```

**示例**:
```bash
python scripts/create_agent.py my-agent --title "我的Agent" --desc "这是一个测试Agent"
```

**功能**:
- 创建强制文件夹结构（assets/data, assets/examples, prompts, tests, references, scripts, memory/*）
- 初始化记忆体文件（short-term/session.json, long-term/persistent.json, context/current.json）
- 生成 Agent 主文档模板
- 为每个文件夹创建 README.md

### 2. audit_agent.py - Agent 审计器
**用途**: 检查 Agent 是否符合 CBS-Agent 规范

**用法**:
```bash
python scripts/audit_agent.py --target <agent-path> [--strict]
```

**示例**:
```bash
python scripts/audit_agent.py --target ../agents/my-agent
python scripts/audit_agent.py --target ../agents/my-agent --strict
```

**功能**:
- 检查强制文件夹是否存在
- 验证记忆体文件完整性
- 检查 README.md 结构
- 生成审计报告

### 3. fix_agent.py - Agent 修复器
**用途**: 自动修复缺失的强制文件夹和记忆体

**用法**:
```bash
# 单个 Agent 修复
python scripts/fix_agent.py --target <agent-path>

# 批量修复
python scripts/fix_agent.py --target <agents-dir> --batch

# 干运行（仅检查，不修复）
python scripts/fix_agent.py --target <agent-path> --dry-run
```

**示例**:
```bash
python scripts/fix_agent.py --target ../agents/my-agent
python scripts/fix_agent.py --target ../agents --batch
python scripts/fix_agent.py --target ../agents/my-agent --dry-run
```

**功能**:
- 自动创建缺失的强制文件夹
- 自动创建缺失的记忆体文件
- 修复损坏的 JSON 文件
- 批量修复多个 Agent

### 4. ci_check.py - CI/CD 检查
**用途**: 在持续集成中进行质量门禁

**用法**:
```bash
python scripts/ci_check.py
```

**功能**:
- 批量检查所有 Agent
- 验证规范合规性
- 生成 CI 报告
- 设置退出码用于流水线控制

## 强制规范

### 必须创建的文件夹
无论 Agent 是否使用，以下文件夹**必须**创建：

```
AgentName/
├── assets/
│   ├── data/           # 数据存储
│   └── examples/       # 示例文件
├── prompts/            # 提示词
├── tests/              # 测试
├── references/         # 参考资料
├── scripts/            # 脚本
└── memory/             # 记忆体
    ├── short-term/     # 短期记忆
    ├── long-term/      # 长期记忆
    └── context/        # 上下文记忆
```

### 必须创建的记忆体
每个 Agent **必须**拥有以下记忆体文件：

1. **memory/short-term/session.json** - 短期记忆
2. **memory/long-term/persistent.json** - 长期记忆
3. **memory/context/current.json** - 上下文记忆

## 工作流程

### 创建新 Agent
```bash
# 1. 创建 Agent
python scripts/create_agent.py new-agent --title "新Agent" --desc "描述"

# 2. 审计检查
python scripts/audit_agent.py --target ../agents/new-agent

# 3. 如有问题，自动修复
python scripts/fix_agent.py --target ../agents/new-agent
```

### 审计现有 Agent
```bash
# 审计并修复
python scripts/audit_agent.py --target ../agents/existing-agent
python scripts/fix_agent.py --target ../agents/existing-agent
```

### 批量维护
```bash
# 批量检查
python scripts/fix_agent.py --target ../agents --batch --dry-run

# 批量修复
python scripts/fix_agent.py --target ../agents --batch
```

## 注意事项

1. **强制创建**: 所有规定的文件夹和记忆体必须创建，即使不使用
2. **不可删除**: 不允许以"不使用"为由删除任何强制文件夹或记忆体
3. **版本要求**: 使用 v2.0.0+ 版本的规范
4. **SSOT**: 以 CBS-Agent.md 为唯一权威标准

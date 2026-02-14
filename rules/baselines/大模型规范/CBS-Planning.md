# CBS-Planning: 规划系统规范

**版本**: v1.0  
**状态**: [Active]  
**适用范围**: 所有需要任务分解和决策规划的 Agent、系统模块  
**规范类型**: 子系统规范  
**上级规范**: [CBS-Agent.md](./CBS-Agent.md)  
**相关规范**: [CBS-Glossary.md](./CBS-Glossary.md)

---

## 1. 概述

### 1.1 定位声明

**Planner（规划器）是 CBS 中的独立决策子系统**，负责任务分解、决策流程和多步骤推理。

Planner 是**逻辑上独立、物理上可嵌入**的核心能力模块：
- **逻辑层面**: Planner 是 CBS 的核心子系统，与 Agent、Skill、Memory 同级
- **实现层面**: Agent 可以选择将 Planner 嵌入内部，或调用外部 Planner 服务

Planner 决定：
- **要做什么** (What to do)
- **按什么顺序做** (In what order)
- **如何调用 Skill/Tool** (How to orchestrate)
- **错误时如何恢复** (How to recover)

### 1.2 与 Agent 的关系

#### 模式 A: Planner 作为独立子系统（推荐用于多 Agent 协作）

```
┌─────────────────────────────────────────────────────────┐
│                    CBS System                           │
│  ┌─────────────┐  ┌─────────────┐  ┌─────────────┐     │
│  │   Agent A   │  │   Agent B   │  │   Agent C   │     │
│  │             │  │             │  │             │     │
│  │  ┌───────┐  │  │  ┌───────┐  │  │  ┌───────┐  │     │
│  │  │Planner│  │  │  │Planner│  │  │  │Planner│  │     │
│  │  │Service│  │  │  │Service│  │  │  │Service│  │     │
│  │  └───┬───┘  │  │  └───┬───┘  │  │  └───┬───┘  │     │
│  │      │      │  │      │      │  │      │      │     │
│  └──────┼──────┘  └──────┼──────┘  └──────┼──────┘     │
│         │                │                │            │
│         └────────────────┼────────────────┘            │
│                          ▼                             │
│         ┌─────────────────────────────────┐            │
│         │      Planner Subsystem          │            │
│         │  ┌─────────┐  ┌─────────┐       │            │
│         │  │Decision │  │  Task   │       │            │
│         │  │ Engine  │  │Decomposer│      │            │
│         │  └─────────┘  └─────────┘       │            │
│         └─────────────────────────────────┘            │
│                          │                             │
└──────────────────────────┼─────────────────────────────┘
                           ▼
              ┌─────────────────────┐
              │   Skill/Tool Layer  │
              └─────────────────────┘
```

**特点**:
- Planner 作为独立服务，多 Agent 共享
- 可复用、可替换、可独立升级
- 适合复杂的多 Agent 协作场景

#### 模式 B: Planner 嵌入 Agent 内部（适合轻量级 Agent）

```
┌─────────────────────────────────────────┐
│              Agent Layer                │
│  ┌─────────────────────────────────┐    │
│  │         Agent                   │    │
│  │  ┌─────────────────────────┐    │    │
│  │  │      Planner            │    │    │
│  │  │  ┌─────────┐ ┌────────┐ │    │    │
│  │  │  │Decision │ │  Task  │ │    │    │
│  │  │  │ Engine  │ │Decomposer│   │    │    │
│  │  │  └─────────┘ └────────┘ │    │    │
│  │  └─────────────────────────┘    │    │
│  │              │                  │    │
│  │              ▼                  │    │
│  │  ┌─────────────────────────┐    │    │
│  │  │   Execution Engine      │    │    │
│  │  └─────────────────────────┘    │    │
│  └─────────────────────────────────┘    │
│                   │                     │
│                   ▼                     │
│  ┌─────────────────────────────────┐    │
│  │   Skill/Tool Invocation Layer   │    │
│  └─────────────────────────────────┘    │
└─────────────────────────────────────────┘
```

**特点**:
- Planner 作为 Agent 内部组件
- 简单、自包含、低延迟
- 适合单 Agent 或轻量级任务

### 1.3 架构原则

**Planner 是 CBS 的一级子系统**:

```
CBS 规范体系
├── Agent Subsystem      (决策主体)
├── Skill Subsystem      (执行机制)
├── Memory Subsystem     (状态持久化)
├── Planner Subsystem    (任务规划)  ← 本规范
└── Glossary             (术语定义)
```

**关键理解**:
- Planner 与 Agent、Skill、Memory **同级**，不是从属关系
- Agent **使用** Planner 服务，而非**拥有** Planner
- 一个 Planner 实例可被多个 Agent 共享
- Agent 也可以内置 Planner 实现（嵌入式）

---

## 2. 核心职责

### 2.1 任务分解 (Task Decomposition)

将复杂任务拆解为可执行的子任务：

```
复杂任务: "重构整个项目的代码"
    ├── 子任务1: "分析项目结构"
    ├── 子任务2: "识别代码异味"
    ├── 子任务3: "制定重构计划"
    ├── 子任务4: "执行重构（按模块）"
    │       ├── 子任务4.1: "重构模块A"
    │       ├── 子任务4.2: "重构模块B"
    │       └── ...
    └── 子任务5: "验证重构结果"
```

**分解原则**:
- **MECE**: 子任务之间互斥且完全穷尽
- **原子性**: 最底层子任务不可再分
- **可验证**: 每个子任务有明确的完成标准

### 2.2 决策流程 (Decision Flow)

在关键点做出选择：

| 决策类型 | 描述 | 示例 |
|----------|------|------|
| **分支决策** | 根据条件选择路径 | "如果是Bug修复 → 走分支A；如果是新功能 → 走分支B" |
| **优先级决策** | 确定执行顺序 | "先修复P0 Bug，再处理P1需求" |
| **资源决策** | 选择使用什么工具 | "用 ESLint 检查代码，用 Jest 运行测试" |
| **终止决策** | 判断是否结束 | "所有测试通过 → 结束；有失败 → 继续修复" |

### 2.3 执行编排 (Execution Orchestration)

规划 Skill/Tool 的调用顺序和依赖关系：

```yaml
execution_plan:
  steps:
    - id: 1
      action: "read_file"
      input: "src/main.js"
      output: file_content
      
    - id: 2
      action: "analyze_code"
      input: "{{steps.1.output}}"
      depends_on: [1]
      
    - id: 3
      action: "generate_report"
      input: "{{steps.2.output}}"
      depends_on: [2]
      
    - id: 4
      action: "parallel_lint"
      parallel:
        - "eslint {{files}}"
        - "prettier --check {{files}}"
      depends_on: [1]
```

### 2.4 错误恢复 (Error Recovery)

定义失败时的处理策略：

| 策略 | 描述 | 适用场景 |
|------|------|----------|
| **Retry** | 重试 | 临时性错误（网络超时） |
| **Fallback** | 降级 | 主路径失败时使用备选方案 |
| **Compensate** | 补偿 | 已执行的操作需要回滚 |
| **Abort** | 终止 | 无法恢复的严重错误 |
| **Escalate** | 升级 | 转交人工处理 |

---

## 3. 规划模式 (Planning Patterns)

### 3.1 单步规划 (Single-step)

最简单的规划模式，适用于明确、线性的任务：

```
输入 → [Planner] → 执行计划 → 执行 → 输出
```

**适用场景**:
- 任务明确，无需分解
- 执行路径单一
- 无复杂依赖

### 3.2 多步规划 (Multi-step)

将任务分解为多个顺序步骤：

```
输入 → [Planner] → 步骤1 → 步骤2 → 步骤3 → 输出
              ↓
         每步后重新评估
```

**适用场景**:
- 任务可分解为子任务
- 步骤之间有依赖关系
- 需要逐步验证

### 3.3 分层规划 (Hierarchical)

多层规划器，高层制定策略，低层处理细节：

```
┌─────────────────┐
│  Strategic      │  ← "重构项目"
│  Planner        │
└────────┬────────┘
         │ 分解为模块级任务
         ▼
┌─────────────────┐
│  Tactical       │  ← "重构模块A"
│  Planner        │
└────────┬────────┘
         │ 分解为文件级任务
         ▼
┌─────────────────┐
│  Operational    │  ← "重构文件X"
│  Planner        │
└─────────────────┘
```

**适用场景**:
- 极其复杂的任务
- 需要多层级抽象
- 不同层级由不同 Agent 处理

### 3.4 反应式规划 (Reactive)

根据执行反馈动态调整计划：

```
输入 → [Planner] → 执行 → 观察 → [重新规划] → 执行 → ...
```

**适用场景**:
- 环境动态变化
- 执行结果不确定
- 需要自适应调整

### 3.5 混合规划 (Hybrid)

结合多种规划模式：

```
初始规划（多步）
    ├── 步骤1-3: 顺序执行
    ├── 步骤4: 反应式（根据结果调整）
    └── 步骤5-6: 并行执行
```

---

## 4. 规划算法 (Planning Algorithms)

### 4.1 Chain-of-Thought (CoT)

逐步推理，显式展示思考过程：

```markdown
## Planning: 代码审查任务

**目标**: 审查 PR #123

**思考过程**:
1. 首先，我需要获取 PR 的变更文件列表
2. 然后，对每个文件进行代码质量检查
3. 如果发现严重问题，立即标记
4. 最后，生成审查报告

**执行计划**:
- [ ] 调用 git-diff 获取变更
- [ ] 调用 code-analyzer 分析代码
- [ ] 调用 report-generator 生成报告
```

### 4.2 Tree-of-Thought (ToT)

探索多种可能路径，选择最优解：

```markdown
## Planning: 选择重构策略

**当前问题**: 代码耦合严重

**可选路径**:

路径A: 提取接口
- 优点: 风险低，渐进式
- 缺点: 改动量大
- 评分: 8/10

路径B: 直接拆分服务
- 优点: 彻底解耦
- 缺点: 风险高，可能引入Bug
- 评分: 6/10

路径C: 先添加测试再重构
- 优点: 有测试保护
- 缺点: 耗时较长
- 评分: 9/10

**决策**: 选择路径C（评分最高）
```

### 4.3 ReAct (Reasoning + Acting)

交替进行推理和行动：

```
Thought: 我需要先了解项目结构
Action: 调用 file-tree-skill
Observation: 项目有 src/, tests/, docs/ 三个目录

Thought: 我应该先检查 src/ 目录的代码
Action: 调用 code-analyzer --path src/
Observation: 发现3个潜在问题

Thought: 让我详细查看第一个问题
Action: 调用 read-file --path src/main.js --line 45
...
```

### 4.4 规划算法选择指南

| 算法 | 适用场景 | 复杂度 | 可解释性 |
|------|----------|--------|----------|
| **CoT** | 线性任务，需要解释 | 低 | 高 |
| **ToT** | 需要探索多种方案 | 中 | 高 |
| **ReAct** | 动态环境，需要交互 | 中 | 高 |
| **Reflexion** | 需要从错误中学习 | 高 | 中 |

---

## 5. 规划输出格式 (Planning Output Format)

Planner 的输出必须是结构化的执行计划：

### 5.1 标准格式

```yaml
plan:
  version: "1.0"
  planner_id: "code-reviewer-planner"
  created_at: "2024-01-20T10:30:00Z"
  
  goal: "审查 PR #123 的代码质量"
  
  context:
    pr_id: "123"
    repository: "my-project"
    changed_files: ["src/main.js", "src/utils.js"]
  
  strategy: "multi-step"  # single-step | multi-step | hierarchical | reactive
  
  steps:
    - id: "step-1"
      name: "获取变更"
      description: "获取 PR 的变更文件列表"
      skill: "git-diff"
      input:
        pr_id: "{{context.pr_id}}"
      output_var: "changed_files"
      timeout: 30
      
    - id: "step-2"
      name: "分析代码"
      description: "对变更文件进行代码分析"
      skill: "code-analyzer"
      input:
        files: "{{steps.step-1.output_var}}"
      output_var: "analysis_result"
      depends_on: ["step-1"]
      timeout: 60
      
    - id: "step-3"
      name: "生成报告"
      description: "生成代码审查报告"
      skill: "report-generator"
      input:
        analysis: "{{steps.step-2.output_var}}"
      output_var: "report"
      depends_on: ["step-2"]
      
  error_handling:
    default_strategy: "abort"
    specific:
      - step_id: "step-1"
        on_failure: "retry"
        max_retries: 3
      - step_id: "step-2"
        on_failure: "fallback"
        fallback_skill: "simple-linter"
        
  termination:
    conditions:
      - "所有步骤成功完成"
      - "遇到不可恢复错误"
    output: "{{steps.step-3.output_var}}"
```

### 5.2 字段说明

| 字段 | 类型 | 必填 | 说明 |
|------|------|------|------|
| `plan.version` | string | ✅ | 计划格式版本 |
| `plan.planner_id` | string | ✅ | 规划器标识 |
| `plan.goal` | string | ✅ | 规划目标 |
| `plan.strategy` | enum | ✅ | 规划策略类型 |
| `plan.steps` | array | ✅ | 执行步骤列表 |
| `steps[].id` | string | ✅ | 步骤唯一ID |
| `steps[].skill` | string | ✅ | 要调用的 Skill |
| `steps[].input` | object | ✅ | Skill 输入参数 |
| `steps[].depends_on` | string[] | ❌ | 依赖的步骤ID |
| `steps[].timeout` | number | ❌ | 超时时间(秒) |
| `error_handling` | object | ❌ | 错误处理策略 |
| `termination` | object | ❌ | 终止条件 |

---

## 6. 规划质量评估 (Planning Quality)

### 6.1 评估维度

| 维度 | 描述 | 评估标准 |
|------|------|----------|
| **完整性** | 是否覆盖所有需求 | 需求覆盖率 ≥ 95% |
| **可行性** | 步骤是否可执行 | 所有 Skill 存在且可用 |
| **效率** | 执行路径是否最优 | 无冗余步骤，并行度合理 |
| **鲁棒性** | 错误处理是否完善 | 关键步骤都有错误处理 |
| **可解释性** | 规划逻辑是否清晰 | 有明确的推理过程 |

### 6.2 评估检查清单

- [ ] 所有需求都有对应的步骤
- [ ] 步骤之间的依赖关系正确
- [ ] 无循环依赖
- [ ] 关键步骤有错误处理
- [ ] 超时设置合理
- [ ] 输入输出变量引用正确
- [ ] 终止条件明确

---

## 7. 与 Skill 的协作 (Integration with Skills)

### 7.1 调用约定

Planner 通过标准接口调用 Skill：

```python
# 伪代码
class Planner:
    def execute_step(self, step):
        skill = self.skill_registry.get(step.skill)
        
        # 解析输入（处理变量引用）
        resolved_input = self.resolve_variables(step.input)
        
        # 调用 Skill
        result = skill.execute(
            input=resolved_input,
            timeout=step.timeout
        )
        
        # 存储输出
        self.context[step.output_var] = result
        
        return result
```

### 7.2 变量引用

使用 `{{}}` 语法引用上下文变量：

```yaml
input:
  # 引用 context 中的变量
  pr_id: "{{context.pr_id}}"
  
  # 引用前面步骤的输出
  files: "{{steps.step-1.output_var}}"
  
  # 引用系统变量
  timestamp: "{{system.now}}"
  
  # 复杂表达式
  config: "{{context.config | default({})}}"
```

---

## 8. 最佳实践 (Best Practices)

### 8.1 规划粒度

- **不要太细**: 步骤过多会增加规划开销
- **不要太粗**: 步骤过少失去可观测性
- **推荐**: 每个步骤执行时间 5-30 秒

### 8.2 错误处理

- 网络相关操作：使用 Retry
- 外部依赖：使用 Fallback
- 数据修改：使用 Compensate
- 未知错误：使用 Abort + 日志

### 8.3 可观测性

每个规划都应记录：
- 规划输入（目标、上下文）
- 生成的计划
- 执行轨迹（每步的输入输出）
- 决策理由（为什么选这条路径）
- 执行时间

### 8.4 规划复用

对于常见任务，可以预定义规划模板：

```yaml
# 代码审查模板
templates:
  code_review:
    description: "标准代码审查流程"
    steps:
      - get_diff
      - analyze_code
      - check_tests
      - generate_report
      
  bug_fix:
    description: "Bug 修复流程"
    steps:
      - reproduce_bug
      - root_cause_analysis
      - implement_fix
      - verify_fix
      - update_tests
```

---

## 9. 相关规范 (Related Specifications)

| 规范 | 关系 | 说明 |
|------|------|------|
| [CBS-Glossary.md](./CBS-Glossary.md) | 基础参考 | 统一术语定义 |
| [CBS-Agent.md](./CBS-Agent.md) | 使用者 | Agent 调用 Planner 服务或嵌入 Planner |
| [CBS-Agent-Skill.md](./CBS-Agent-Skill.md) | 编排对象 | Planner 生成调用 Skill 的执行计划 |
| [CBS-Agent-Memory.md](./CBS-Agent-Memory.md) | 依赖 | Planner 可存储规划历史和模板 |

---

## 10. 版本历史 (Changelog)

| 版本 | 日期 | 变更内容 |
|------|------|----------|
| v1.0 | 2024-01-20 | 初始版本，定义规划系统规范 |

---

**注意**: 本规范定义了 Planner 的设计原则、模式和接口。Agent 开发者应根据任务复杂度选择合适的规划模式。

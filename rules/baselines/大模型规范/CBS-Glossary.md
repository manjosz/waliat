# CBS-Glossary: 术语表

**版本**: v1.0  
**状态**: [Active]  
**适用范围**: 所有 CBS 系列规范文档  
**规范类型**: 基础参考文档

---

## 1. 概述

本文档定义了 CBS（Cognitive Behavior System）系列规范中使用的所有关键术语。它是跨所有规范的基础参考，确保：

- **一致性**: 所有文档使用统一的术语定义
- **可理解性**: 降低阅读和实现的认知成本
- **可维护性**: 术语变更时只需更新一处

**使用规则**:
- 所有 CBS 规范文档应引用本文档中的术语定义
- 新增术语时必须先在此文档中定义
- 术语定义变更需要版本升级并通知所有相关方

---

## 2. 核心概念 (Core Concepts)

### 2.1 系统级术语

| 术语 | 英文 | 定义 | 相关规范 |
|------|------|------|----------|
| **CBS** | Core Baseline Standard | 核心基线标准，系统的基础规范集合 | 全部 |
| **SoloPark** | SoloPark | 本项目的代号/品牌名 | 全部 |
| **机制** | Mechanism | "如何做"，具体的执行实现 | CBS-Agent.md |
| **策略** | Policy | "要做什么"，决策和规划逻辑 | CBS-Agent.md |

### 2.2 实体术语

| 术语 | 英文 | 定义 | 相关规范 |
|------|------|------|----------|
| **Agent** | Agent | 具备自主决策和执行能力的智能体，负责"想"（策略） | CBS-Agent.md |
| **Skill** | Skill | 可复用的能力模块，负责"做"（机制），包含代码和数据 | CBS-Agent-Skill.md |
| **Tool** | Tool | 外部工具接口，如 API、数据库、文件系统等 | CBS-Agent-Skill.md |
| **Memory** | Memory | 记忆体，为 Agent 提供持久化存储的基础设施子系统 | CBS-Agent-Memory.md |
| **Planner** | Planner | 规划器，负责任务分解、决策流程和调用策略 | - |
| **Context** | Context | 上下文，当前会话的状态和环境信息 | CBS-Agent.md |

---

## 3. Agent 相关术语

### 3.1 Agent 属性

| 术语 | 定义 | 示例 |
|------|------|------|
| **Agent ID** | Agent 的唯一标识符，使用 kebab-case | `code-reviewer`, `doc-writer-v2` |
| **Profile** | Agent 的基本信息（名称、角色、版本） | - |
| **Trigger** | 激活 Agent 的条件 | 文件变更、定时任务、用户指令 |
| **Goal** | Agent 的目标声明 | "提高代码质量" |
| **Constraint** | Agent 的行为约束 | "不修改业务逻辑" |

### 3.2 Agent 生命周期

| 术语 | 定义 |
|------|------|
| **on_init** | 初始化钩子，Agent 启动时执行 |
| **on_destroy** | 销毁钩子，Agent 结束时执行 |
| **Active** | Agent 处于活跃状态，正在处理任务 |
| **Inactive** | Agent 处于非活跃状态，等待触发 |
| **Session** | 单次会话周期，从激活到结束 |

### 3.3 Agent 行为

| 术语 | 定义 |
|------|------|
| **Workflow** | Agent 的工作流程，定义处理步骤 |
| **Decision** | 决策点，Agent 需要做出选择的位置 |
| **Action** | 具体执行的动作 |
| **Observation** | 观察结果，执行后的反馈 |

---

## 4. Skill 相关术语

### 4.1 Skill 属性

| 术语 | 定义 | 示例 |
|------|------|------|
| **Skill ID** | Skill 的唯一标识符 | `file-reader`, `git-commit` |
| **Capability** | Skill 提供的能力描述 | "读取文件内容" |
| **Input Schema** | 输入参数的数据结构 | JSON Schema |
| **Output Schema** | 输出结果的数据结构 | JSON Schema |

### 4.2 Skill 组件

| 术语 | 定义 |
|------|------|
| **Script** | Skill 的代码实现，位于 `scripts/` 目录 |
| **Data** | Skill 的数据文件，位于 `data/` 目录 |
| **Manifest** | Skill 的元数据描述文件 |
| **Dependency** | Skill 依赖的其他 Skill 或库 |

### 4.3 Skill 类型

| 术语 | 定义 | 示例 |
|------|------|------|
| **Core Skill** | 核心能力 Skill，提供基础功能 | `file-reader`, `shell-executor` |
| **Domain Skill** | 领域特定 Skill，解决特定问题 | `python-linter`, `doc-generator` |
| **Memory Skill** | 记忆体 Skill，提供存储能力 | `SoloPark-AgentMemory` |
| **Integration Skill** | 集成 Skill，连接外部系统 | `slack-notifier`, `jira-client` |

---

## 5. Memory 相关术语

### 5.1 记忆类型

| 术语 | 英文 | 定义 | 生命周期 |
|------|------|------|----------|
| **工作记忆** | Working Memory | 单次会话期间的临时存储 | 会话级 |
| **短期记忆** | Short-term Memory | 数小时到数天的存储 | 临时级 |
| **长期记忆** | Long-term Memory | 永久存储的知识和模式 | 永久级 |
| **情节记忆** | Episodic Memory | 历史事件和执行记录 | 永久级 |
| **事实记忆** | Fact Memory | 客观事实信息 | 永久级 |
| **程序记忆** | Procedural Memory | "如何做"的知识 | 永久级 |
| **语义记忆** | Semantic Memory | 概念和定义 | 永久级 |
| **上下文记忆** | Context Memory | 当前会话状态 | 会话级 |

### 5.2 记忆属性

| 术语 | 定义 |
|------|------|
| **Key** | 记忆的唯一标识键 |
| **Value** | 记忆存储的值 |
| **TTL** | Time To Live，生存时间 |
| **Priority** | 记忆优先级（0-1） |
| **Tag** | 记忆标签，用于分类 |
| **Scope** | 访问范围：private/shared/global |

### 5.3 记忆操作

| 术语 | 定义 |
|------|------|
| **Remember** | 写入记忆 |
| **Recall** | 读取记忆 |
| **Forget** | 删除记忆 |
| **Evict** | 淘汰记忆（LRU 策略） |
| **Compress** | 压缩记忆 |
| **Archive** | 归档记忆到冷存储 |

---

## 6. 存储与数据术语

### 6.1 存储相关

| 术语 | 定义 |
|------|------|
| **Schema** | 数据结构规范 |
| **Metadata** | 元数据，描述数据的数据 |
| **Index** | 索引，加速查询的数据结构 |
| **Persistence** | 持久化，将数据保存到存储介质 |
| **Serialization** | 序列化，将对象转换为可存储格式 |
| **Deserialization** | 反序列化，将存储格式恢复为对象 |

### 6.2 数据质量

| 术语 | 定义 |
|------|------|
| **Noise** | 噪声，无关或冗余信息 |
| **Drift** | 漂移，数据与事实的偏离 |
| **Conflict** | 冲突，自相矛盾的数据 |
| **Decay** | 衰减，长期未访问的数据 |
| **Pollution** | 污染，被错误或不相关信息影响 |

---

## 7. 架构与设计术语

### 7.1 设计原则

| 术语 | 定义 |
|------|------|
| **SoC** | Separation of Concerns，关注点分离 |
| **SRP** | Single Responsibility Principle，单一职责原则 |
| **DRY** | Don't Repeat Yourself，不重复自己 |
| **KISS** | Keep It Simple, Stupid，保持简单 |
| **Loose Coupling** | 松耦合，模块间依赖最小化 |
| **High Cohesion** | 高内聚，模块内部功能相关性强 |

### 7.2 架构模式

| 术语 | 定义 |
|------|------|
| **Plugin Architecture** | 插件架构，通过插件扩展功能 |
| **Event-Driven** | 事件驱动，通过事件触发行为 |
| **Pipeline** | 管道模式，数据流经多个处理阶段 |
| **Microkernel** | 微内核架构，核心最小化，功能外置 |

---

## 8. 安全与权限术语

### 8.1 安全相关

| 术语 | 定义 |
|------|------|
| **PII** | Personally Identifiable Information，个人身份信息 |
| **Encryption** | 加密，将数据转换为不可读形式 |
| **Decryption** | 解密，将加密数据恢复为可读形式 |
| **Hash** | 哈希，单向数据转换 |
| **Token** | 令牌，用于身份验证的凭证 |
| **Secret** | 密钥，需要保密的信息 |

### 8.2 权限相关

| 术语 | 定义 |
|------|------|
| **ACL** | Access Control List，访问控制列表 |
| **RBAC** | Role-Based Access Control，基于角色的访问控制 |
| **Permission** | 权限，允许执行的操作 |
| **Authorization** | 授权，授予权限的过程 |
| **Authentication** | 认证，验证身份的过程 |

---

## 9. 开发与部署术语

### 9.1 开发相关

| 术语 | 定义 |
|------|------|
| **Lint** | 代码静态检查 |
| **Format** | 代码格式化 |
| **Type Check** | 类型检查 |
| **Unit Test** | 单元测试 |
| **Integration Test** | 集成测试 |
| **Mock** | 模拟对象，用于测试 |

### 9.2 部署相关

| 术语 | 定义 |
|------|------|
| **CI/CD** | Continuous Integration/Deployment，持续集成/部署 |
| **Container** | 容器，如 Docker |
| **Orchestration** | 编排，管理多个容器 |
| **Rollback** | 回滚，恢复到之前版本 |
| **Blue-Green** | 蓝绿部署，零停机部署策略 |

---

## 10. 缩写与简写

| 缩写 | 全称 | 中文 |
|------|------|------|
| **CBS** | Core Baseline Standard | 核心基线标准 |
| **API** | Application Programming Interface | 应用程序接口 |
| **CLI** | Command Line Interface | 命令行接口 |
| **SDK** | Software Development Kit | 软件开发工具包 |
| **JSON** | JavaScript Object Notation | - |
| **YAML** | YAML Ain't Markup Language | - |
| **TTL** | Time To Live | 生存时间 |
| **LRU** | Least Recently Used | 最近最少使用 |
| **PII** | Personally Identifiable Information | 个人身份信息 |
| **SoC** | Separation of Concerns | 关注点分离 |
| **SRP** | Single Responsibility Principle | 单一职责原则 |
| **ACL** | Access Control List | 访问控制列表 |
| **RBAC** | Role-Based Access Control | 基于角色的访问控制 |
| **CI/CD** | Continuous Integration/Deployment | 持续集成/部署 |
| **SSOT** | Single Source of Truth | 唯一真理来源 |

---

## 11. 命名规范

### 11.1 文件命名

| 类型 | 规范 | 示例 |
|------|------|------|
| Agent ID | kebab-case | `code-reviewer`, `doc-writer-v2` |
| Skill ID | kebab-case | `file-reader`, `git-commit` |
| 记忆文件 | `{scope}-{id}.json` | `private-code-reviewer.json` |
| 规范文件 | `CBS-{Name}.md` | `CBS-Agent.md`, `CBS-Glossary.md` |

### 11.2 代码命名

| 类型 | 规范 | 示例 |
|------|------|------|
| 变量 | snake_case | `user_name`, `memory_store` |
| 常量 | UPPER_SNAKE_CASE | `MAX_SIZE`, `DEFAULT_TTL` |
| 类名 | PascalCase | `MemoryStore`, `AgentConfig` |
| 函数 | snake_case | `remember()`, `recall()` |

---

## 12. 相关规范

| 规范 | 说明 |
|------|------|
| [CBS-Agent.md](./CBS-Agent.md) | Agent 定义规范 |
| [CBS-Agent-Skill.md](./CBS-Agent-Skill.md) | Skill 开发规范 |
| [CBS-Agent-Memory.md](./CBS-Agent-Memory.md) | 记忆体子系统规范 |
| [CBS-大模型产物审计.md](./CBS-大模型产物审计.md) | 合规审计规范 |

---

## 13. 版本历史

| 版本 | 日期 | 变更内容 |
|------|------|----------|
| v1.0 | 2024-01-20 | 初始版本，统一术语定义 |

---

**注意**: 本文档是所有 CBS 规范的基础参考。在阅读和编写规范时，应先熟悉本文档中的术语定义。

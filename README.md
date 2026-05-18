# PANGGOU 体系总纲

> PANGGOU (LLM-Native Agent System) 是一套专为 LLM 与人类工程师高效协作而设计的工程化标准协议栈。

***

## 1. 项目定位

PANGGOU 通过结构化上下文与声明式约束，消除意图与执行的鸿沟。

***

## 2. 产生背景

人机协作成为新常态，但面临三大挑战：

- **意图失真**：模糊指令难以被准确理解，执行偏差频发
- **标准缺失**：缺乏统一规范，输出质量参差，知识难以沉淀
- **协作低效**：人机、多 Agent 间缺乏有效协议，机制与策略耦合

传统软件工程规范面向人类设计，Prompt 工程过于碎片化，Agent 框架关注实现细节而缺乏顶层设计。基于以上痛点，PANGGOU 应运而生。

***

## 3. 解决的核心问题

| 问题 | 解决方式 |
| --- | --- |
| **Ambiguity** | 声明式约束，结构化上下文 |
| **Inconsistency** | 标准化目录、命名、流程 |
| **Hallucination** | 单一真理源，断言必有出处 |
| **Inefficiency** | Agent 与 Skill 分离 |

***

## 4. 核心概念

### 4.1 Agent vs Skill

| 维度 | Agent | Skill |
| --- | --- | --- |
| **角色** | 大脑 / 决策 | 手脚 / 执行 |
| **关注点** | 做什么 | 怎么做 |
| **状态** | 有状态 | 无状态 |
| **复用性** | 低 | 高 |

需要"人"来思考规划 → 定义 **Agent**；需要可复用的专业能力 → 定义 **Skill**。

***

## 5. 标准目录结构

```
{project}/
├── README.md              # 体系总纲
├── PANGGOU.md             # 项目标准
├── agents/                # Agent 定义
├── specs/                 # 技术规范（如何写/如何实现）
├── standards/             # 行业标准（必须一致的要求）
├── rules/                 # 验证规则（是否符合要求）
├── workflows/             # 标准工作流
├── swarms/                # 智能体蜂群
├── knowledge/             # 领域知识
├── records/               # 运行记录
├── skills/                # 技能库
├── scripts/               # 自动化脚本
├── templates/             # 输出模板
└── tools/                 # 工具安装
```

### 5.1 命名规则

| 类型 | 命名风格 | 示例 |
| --- | --- | --- |
| 目录/文件 | Kebab-case | `workflows/`, `文档名称.md` |
| Python 脚本 | snake_case | `memory_create.py` |

### 5.2 目录边界

| 目录 | 功能说明 | 允许内容 | 禁止内容 | 使用场景 |
| --- | --- | --- | --- | --- |
| **agents/** | Agent 角色定义与行为约束 | Markdown 定义、`.meta/` 配置 | 可执行代码、数据文件 | 定义 Agent 角色、行为约束、触发条件 |
| **specs/** | 定义结构与格式的技术规范 | CBS-\*.md 规范文档、结构模板 | 可执行代码、业务数据 | 定义如何写/如何实现的技术规范、文档结构、代码组织 |
| **standards/** | 由权威机构制定的行业统一准则 | 协议标准、数据格式标准、接口规范 | 项目特定规范、可执行代码 | 定义行业必须一致的要求、协议标准、数据格式 |
| **rules/** | 可执行的具体判断逻辑 | 验证脚本、自动检查工具、automation/ | 纯规范文档（移至 specs/） | 定义是否符合要求、验证逻辑、自动检查 |
| **skills/** | Skill 技能定义与脚本 | SKILL.md、scripts/、references/、assets/ | 非 Python 脚本、敏感数据 | 定义 Skill 能力、工作流、脚本工具 |
| **scripts/** | 项目级自动化脚本 | Python 脚本 (.py)、requirements.txt | Shell/Batch/PowerShell | 项目级维护脚本、CI/CD 脚本 |
| **knowledge/** | 领域知识与参考资料 | Markdown 文档、示例代码片段 | 可执行脚本、生产数据 | 领域知识、技术文档、参考资料 |
| **records/** | 运行记录与审计报告 | 审计报告、会话日志、运行数据 | 可执行代码、敏感配置 | 审计报告、会话日志、运行记录 |
| **workflows/** | 标准工作流定义 | 工作流 Markdown 文档 | 可执行代码 | 定义跨 Agent/Skill 协作流程 |
| **swarms/** | 智能体蜂群配置 | 蜂群定义、协作规则 | 可执行代码 | 多 Agent 协作配置、蜂群行为定义 |
| **templates/** | 输出模板文件 | 模板 Markdown、配置模板 | 可执行代码、业务数据 | 文档模板、代码模板、配置模板 |
| **tools/** | 工具安装与配置 | 安装脚本、工具配置 | 业务数据、敏感信息 | 第三方工具安装、环境配置 |

### 5.3 Specs vs Standards vs Rules 定位

| 目录 | 定义 | 描述内容 |
| --- | --- | --- |
| **specs/** | 定义结构与格式的技术规范 | 描述如何写/如何实现 |
| **standards/** | 由权威机构制定的行业统一准则 | 描述行业必须一致的要求 |
| **rules/** | 可执行的具体判断逻辑 | 描述是否符合要求 |

### 5.4 归档规则

| 文件类型 | 归档位置 | 命名规则 |
| --- | --- | --- |
| Agent 定义 | agents/ | `pg-{name}/AGENTS.md` |
| 技术规范 | specs/{领域}/ | `{描述}.md` |
| 行业标准 | standards/{领域}/ | `{标准名称}.md` |
| Skill 定义 | skills/{skill-name}/ | `SKILL.md` |
| Skill 脚本 | skills/{skill-name}/scripts/ | `snake_case.py` |
| 验证脚本 | rules/automation/linters/ | `snake_case.py` |
| 项目脚本 | scripts/ | `snake_case.py` |
| 领域知识 | knowledge/{领域}/ | `{主题}.md` |
| 审计报告 | records/audit_reports/ | `审计报告_{对象}_{日期}.md` |
| 会话日志 | records/chat/{年-月}/ | `{日期}-{序号}-{主题}/` |
| 工作流定义 | workflows/ | `{工作流名称}.md` |
| 蜂群配置 | swarms/{swarm-name}/ | `SWARM.md` |
| 输出模板 | templates/ | `{中文描述}模板.md` |
| 工具配置 | tools/{tool-name}/ | `README.md`、安装脚本 |

***

## 6. 作用范围

**适用**：新项目立项、开发、审计、人机/多 Agent 协作

**范围**：PANGGOU 项目、基于 PANGGOU 的新项目、人机协作软件项目

***

## 7. 如何参与

1. 理解本文档理念
2. 阅读 [PANGGOU.md](./PANGGOU.md) 标准规范（必读）
3. 实践应用 PANGGOU 体系
4. 通过 Issue/PR 反馈改进

***

## 8. License

Apache-2.0 License

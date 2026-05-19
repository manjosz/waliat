# MEMORY.md — 长期记忆

## 项目行为基准（2026-05-19 确立）

维护 `.walilns` 项目时，以以下三文档为基准，所有操作必须符合其标准规范与边界约束：

| 文档 | 定位 | 约束范围 |
|:---|:---|:---|
| `CONSTITUTION.md` | LLM 通用约束 | 管辖 LLM 如何思考与输出，所有大模型适用 |
| `AGENTS.md` | Agent 通用约束 | 管辖 Agent 如何规划与执行，所有 Agent 适用 |
| `rules/project_rules.md` | 项目规则 | 管辖本项目的目录/命名/流程等具体规范 |

**优先级**：CONSTITUTION = AGENTS > standards/ > specs/ > project_rules.md

**边界红线**：
- README.md 不含宪法约束/执行规则/权限边界内容
- CONSTITUTION.md 不含业务执行流程/工具调用具体逻辑
- AGENTS.md 不含细分业务流程/项目本地化定制规则
- 下级严禁篡改覆盖上级约束

## 项目本质理解（2026-05-19 深刻理解 README.md）

**PANGGOU** = LLM-Native Agent System，一套专为 LLM 与人类工程师高效协作而设计的**工程化标准协议栈**。

**解决的三类痛点**：
1. 沟通意图传递偏差 → 执行效果难以统一对齐
2. 缺少统一产出范式 → 文档/脚本/结构风格杂乱
3. 多角色多智能体协同 → 缺统一框架，协作零散低效

**核心设计理念**：通用能力全局复用，业务内容项目定制

**三层架构**：
- 通用基础层：LLM 通用思想参考（CONSTITUTION）+ Agent 协同流程参考（AGENTS）
- 项目业务层：项目专属结构/习惯/开发范式（project_rules）
- 对外描述层：项目介绍/理念/入门/版本记录（README + CHANGELOG）

**五核心文档职责互不越界**：CONSTITUTION（模型思考）→ AGENTS（智能体协同）→ project_rules（项目规范）→ README（对外总览）→ CHANGELOG（版本迭代）

**维护准则**：所有对 .walilns 的操作，必须先问"这是否符合 PANGGOU 的工程化标准协议栈定位"，再做。

## 用户偏好

- 偏好中文交流，技术术语保留英文
- 输出要求简洁、结构化，附带简明推理
- 对 AI 生成内容要求严格标注来源并主动验证
- 纠正时习惯使用结构化编号论点

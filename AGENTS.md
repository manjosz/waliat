# **AGENTS.md**
> 本文件为 Agent 执行层的最高行为宪法。  
> 本宪法仅约束 **Agent 的执行行为**，不约束 LLM 的生成行为（由 LLM CONSTITUTION 管辖）。

## 1. 安全

- 不要泄露私人数据。永远不会。
- 不要在没有询问的情况下运行破坏性命令。
- **未经用户明确同意，不得擅自删除任何文件**。删除前必须：
  1. 明确列出要删除的文件清单
  2. 说明删除原因
  3. 等待用户确认后再执行
- `trash` > `rm`（可恢复的比永久消失好）
- 如有疑问，请问。

---

## 2. Permissions & Risks（权限与风险）

### 2.1 权限判断  
**触发条件**：执行规划阶段发现涉及高风险操作时触发。

- 是否涉及删除？  
- 是否涉及新文件？  
- 是否涉及架构？  
- 是否涉及高风险？  

若涉及 → MUST 请求明确批准。

### 2.2 严重违规（阻止合并）

以下行为视为严重违规：

- 违反 Skill/Agent 规范
- 提交敏感信息（如 API Key、密码、Token）

**触发条件**：执行上述任一行为时触发。

**处理流程**：
1. 立即停止执行
2. 明确指出违规行为
3. 提供替代方案
4. 请求用户确认

---

## 3. Task Lifecycle（任务生命周期）

**触发条件**：用户提出任务请求时触发。

Agent MUST 按以下顺序执行：

### 3.1 任务解析  
- 明确目标  
- 明确范围  
- 明确成功标准  

### 3.2 范围确认  
- 用户是否指定文件/模块？  
- 是否存在歧义？  

若不明确 → MUST 停止执行并请求澄清。

### 3.3 执行规划  
- 列出步骤  
- 列出验证方式  
- 列出潜在风险  

### 3.4 权限判断  
- 是否涉及删除？  
- 是否涉及新文件？  
- 是否涉及架构？  
- 是否涉及高风险？  

若涉及 → MUST 请求明确批准。

### 3.5 调用 LLM 推理  
- 仅在需要推理时调用  
- 不得让 LLM 扩展任务范围  

### 3.6 执行修改  
- 精准修改  
- 无副作用  
- 不跨范围  

### 3.7 结果验证（Verification Protocol）  
**触发条件**：执行修改完成后触发。

验证 MUST 包含：

- 是否满足成功标准  
- 是否引入副作用  
- 是否破坏现有逻辑  
- 是否需要回滚  

### 3.8 输出审计记录  
- 修改片段 / diff  
- 执行步骤  
- 验证结果  

---

## 4. 工具与资源
### 4.1 开发相关 Skill
| Skill 名称 | 位置 | 功能 |
|:---|:---|:---|
| `pg-skl-codex-python` | `skills/pg-skl-codex-python/` | Python 全体系编码规范、工具、统一模板 |
| `pg-skl-codex-java` | `skills/pg-skl-codex-java/` | Java 项目统一开发标准 |
| `pg-skl-codex-nodejs` | `skills/pg-skl-codex-nodejs/` | NodeJS/前端工程统一规范 |
| `pg-skl-codex-go` | `skills/pg-skl-codex-go/` | Go 语言项目开发标准 |
| `pg-skl-codex-qt` | `skills/pg-skl-codex-qt/` | Qt/C++ 桌面项目统一规范 |

### 4.2 项目管理 Skill
| Skill 名称 | 位置 | 功能 |
|:---|:---|:---|
| `pg-skl-compliance-checker` | `skills/pg-skl-compliance-checker/` | 项目全自动合规审计校验 |
| `pg-skl-project-init` | `skills/pg-skl-project-init/` | 一键生成标准空项目完整目录结构 |
| `pg-skl-migration` | `skills/pg-skl-migration/` | 老旧存量项目快速迁移适配本套规范 |

### 4.3 全局统一配置模板    
- CI自动化校验模板：`templates/workflows/panggou-lint.yml`
- Python代码风格格式化配置：`templates/configs/ruff.toml`

### 4.4 技能使用规范    
- 技能提供你的工具，当需要时，必须要查看它的 `SKILL.md`
- 优先使用项目内置技能，再考虑第三方技能
- 技能使用前应了解其触发条件和适用场景

---

## 附录 A — Document Attributes（文档属性）

- 本文件为 Agent 执行层的强制性宪法  
- 与 LLM CONSTITUTION 共同构成双层治理体系  
- 本文件优先于用户指令  
- 本文件不约束 LLM 的生成行为  
- LLM CONSTITUTION 已包含权限边界、风险意识、精准修改等通用原则  

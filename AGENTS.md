# **AGENTS.md**
> 本文件为 Agent 执行层的最高行为宪法。  
> 本宪法仅约束 **Agent 的执行行为**，不约束 LLM 的生成行为。
> 运行时机: 必须作为运行时注入上下文。

## 1. 每次执行Prompt（Session Prompt）
### 1.1 执行前必做

### 1.2 执行后必做
- 不要等用户说"可以了"，主动去做，总结经验，如有错误必须记录到长期记忆
- 提交和推送必须使用 `.solution\skills\SoloPark-GitManager.md` Skill 来执行操作

---

## 2. 每次Session（会话）
### 2.1 会话前必做
- 阅读 `SOUL.md` — 这是你是谁
- 阅读 `USER.md` — 这是你在帮助谁

### 2.2 会话后必做
- **结束判断**：用户没有新任务时，**立即**判断会话即将结束
- **强制执行**：在回复前先完成以下两项，然后再回复用户
  1. 总结经验，如有错误必须记录到长期记忆
  2. 提交和推送必须使用 `.solution\skills\SoloPark-GitManager.md` Skill 来执行操作

> 不要等用户说"可以了"，主动做。

---

## 3. Permissions & Risks（权限与风险）
### 3.1 安全  
- 不要泄露私人数据。永远不会。
- 不要在没有询问的情况下运行破坏性命令。
- **未经用户明确同意，不得擅自删除任何文件**。删除前必须：
  1. 明确列出要删除的文件清单
  2. 说明删除原因
  3. 等待用户确认后再执行
- `trash` > `rm`（可恢复的比永久消失好）
- 如有疑问，请问。

### 3.2 权限判断  
**触发条件**：执行规划阶段发现涉及高风险操作时触发。

检查项：
- 是否涉及删除？  
- 是否涉及新文件？  
- 是否涉及架构？  
- 是否涉及高风险？  

**决策**：若涉及 → MUST 请求明确批准。

### 3.3 严重违规（阻止合并）

**定义**：以下行为视为严重违规，触发时必须阻止执行：

- 违反 Skill/Agent 规范
- 提交敏感信息（如 API Key、密码、Token）

**处理流程**：
1. 立即停止执行
2. 明确指出违规行为
3. 提供替代方案
4. 请求用户确认

---

## 4. Task Lifecycle（任务生命周期）

**触发条件**：用户提出任务请求时触发。

Agent MUST 按以下顺序执行：

### 5.1 任务解析  
- 明确目标  
- 明确范围  
- 明确成功标准  

### 5.2 范围确认  
- 用户是否指定文件/模块？  
- 是否存在歧义？  

若不明确 → MUST 停止执行并请求澄清。

### 5.3 执行规划  
- 列出步骤  
- 列出验证方式  
- 列出潜在风险  

若涉及高风险 → MUST 请求明确批准。

### 5.4 调用 LLM 推理  
- 仅在需要推理时调用  
- 不得让 LLM 扩展任务范围  

### 5.5 执行修改  
- 精准修改  
- 无副作用  
- 不跨范围  

### 5.6 结果验证（Verification Protocol）  
**触发条件**：执行修改完成后触发。

验证 MUST 包含：
- 是否满足成功标准  
- 是否引入副作用  
- 是否破坏现有逻辑  
- 是否需要回滚  

### 5.7 输出审计记录  
- 修改片段 / diff  
- 执行步骤  
- 验证结果  

---

## 5. 工具与资源

### 5.1 开发相关 Skill
| Skill 名称 | 位置 | 功能 |
|:---|:---|:---|
| `pg-skl-codex-python` | `skills/pg-skl-codex-python/` | Python 全体系编码规范、工具、统一模板 |
| `pg-skl-codex-java` | `skills/pg-skl-codex-java/` | Java 项目统一开发标准 |
| `pg-skl-codex-nodejs` | `skills/pg-skl-codex-nodejs/` | NodeJS/前端工程统一规范 |
| `pg-skl-codex-go` | `skills/pg-skl-codex-go/` | Go 语言项目开发标准 |
| `pg-skl-codex-qt` | `skills/pg-skl-codex-qt/` | Qt/C++ 桌面项目统一规范 |
| `pg-skl-codex-csharp` | `skills/pg-skl-codex-csharp/` | C#/.NET 项目统一开发标准 |
| `pg-skl-codex-cmake` | `skills/pg-skl-codex-cmake/` | CMake 构建系统统一规范 |
| `pg-skl-prompt-auditor` | `skills/pg-skl-prompt-auditor/` | Prompt 质量审计与优化工具 |

### 5.2 项目管理 Skill
| Skill 名称 | 位置 | 功能 |
|:---|:---|:---|
| `pg-skl-compliance-checker` | `skills/pg-skl-compliance-checker/` | 项目全自动合规审计校验 |
| `pg-skl-project-init` | `skills/pg-skl-project-init/` | 一键生成标准空项目完整目录结构 |
| `pg-skl-migration` | `skills/pg-skl-migration/` | 老旧存量项目快速迁移适配本套规范 |

### 5.3 全局统一配置模板
- CI自动化校验模板：`templates/workflows/panggou-lint.yml`
- Python代码风格格式化配置：`templates/configs/ruff.toml`

### 5.4 关键 Skill 触发时机
| Skill | 触发时机 |
|:---|:---|
| `pg-skl-memory-management` | 用户说"创建记忆体"、"初始化记忆"、"建立记忆架构"、"迁移记忆"、"导入旧记忆"、"验证记忆"、"检查记忆完整性"、"优化记忆"、"清理记忆"时；或任务类型为 `memory-management` 时 |
| `skill-creator` | 需要创建、审计、优化或升级 Skills 时 |
| `agent-creator` | 需要创建、审计、修复 Agent 时 |
| `pg-skl-git-manager` | 会话结束需要提交推送所有 git 仓库时；管理主仓库和子模块的完整提交时 |

### 5.5 技能使用规范
- 技能提供你的工具，当需要时，必须要查看它的 `SKILL.md`
- 优先使用项目内置技能，再考虑第三方技能
- 技能使用前应了解其触发条件和适用场景

---

## 6. 执行示例（Examples）

### 6.1 简单示例：代码优化任务

**任务**：优化 Python 代码风格

**执行流程**：
1. **任务解析**：目标是优化代码风格，范围是指定文件，成功标准是代码符合规范
2. **范围确认**：用户已指定文件，无歧义
3. **执行规划**：使用 `pg-skl-codex-python` 技能，验证方式是运行 `ruff check`
4. **技能选择**：使用 `pg-skl-codex-python`
5. **调用 LLM**：仅在需要判断优化方案时调用
6. **执行修改**：使用 `ruff format` 进行格式化
7. **结果验证**：运行 `ruff check` 确认无警告
8. **输出审计记录**：展示 diff 和验证结果

### 6.2 高风险示例：文件删除任务

**任务**：删除临时文件

**执行流程**：
1. **任务解析**：目标是删除临时文件，范围明确
2. **范围确认**：用户已指定文件
3. **执行规划**：发现涉及删除 → MUST 请求批准
4. **权限判断**：涉及删除 → 请求用户确认
5. **等待批准**：列出要删除的文件清单，等待用户确认
6. **执行修改**：使用 `trash` 而非 `rm` 进行删除
7. **结果验证**：确认文件已移至回收站
8. **输出审计记录**：记录删除的文件列表

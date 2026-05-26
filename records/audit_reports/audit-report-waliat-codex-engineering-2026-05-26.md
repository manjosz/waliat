# 审计报告：waliat-codex 工程一致性、引用正确性及冗余审计

**审计范围**：全工程（11 个一级目录 + 5 个根目录文件，~880 个文件）
**审计日期**：2026-05-26
**审计维度**：引用正确性 / 结构一致性 / 内容冗余 / 命名规范 / 占位与死角

---

## 一、损坏引用（.walilns/ 路径前缀 — 最高优先级）

> **根因**：工程历史中曾使用 `.walilns/` 作为根级命名空间，后目录扁平化到项目根，但 12 处引用未同步更新。

| # | 文件 | 行号 | 当前引用（损坏） | 应修正为 |
|---|------|------|-----------------|---------|
| 1 | `AGENTS.md` | 262 | `.walilns/records/audit_reports/` | `records/audit_reports/` |
| 2 | `README.md` | 138 | `.walilns\skills\pg-skl-git` | `skills/pg-skl-git` |
| 3 | `README.md` | 139 | `.walilns\agents\pg-agt-gaga` | `agents/pg-agt-gaga` |
| 4 | `agents/task-manager/SOUL.md` | 40-41 | `.walilns/skills/pg-skl-memory-management` | `skills/pg-skl-memory-management` |
| 5 | `skills/pg-skl-agent-creator/SKILL.md` | 30 | `.walilns/skills/pg-skl-memory-management` | `skills/pg-skl-memory-management` |
| 6 | `skills/pg-skl-agent-creator/README.md` | 5 | `.walilns/skills/pg-skl-memory-management` | `skills/pg-skl-memory-management` |
| 7 | `skills/pg-skl-agent-creator/references/specs.md` | 13 | `.walilns/skills/pg-skl-memory-management` | `skills/pg-skl-memory-management` |
| 8 | `skills/pg-skl-doc-agents-auditor/SKILL.md` | 24 | `.walilns/` 目录下 | `项目根目录`下（或删除此引用） |
| 9 | `skills/pg-skl-memory-management/assets/examples/examples.md` | 8 | `.walilns/skills/pg-skl-memory-management/...` | `skills/pg-skl-memory-management/...` |
| 10 | `records/audit_reports/audit-report-pg-skl-skill-creator-specs-2026-05-22.md` | 4 | `.walilns/skills/pg-skl-skill-creator/...` | `skills/pg-skl-skill-creator/...` |
| 11 | `knowledge/architecture-beyond-hermes.md` | 9 | `.walilns` 目录分析引用 | 保留作为历史描述（说明性使用，非路径引用） |

**影响评估**：
- 对 LLM Agent 来说，`.walilns/` 路径不可解析，会导致 Agent 找不到目标文件
- `AGENTS.md` 中的损坏引用影响最大（宪法级文件）
- `README.md` 中的损坏路径影响用户安装体验

---

## 二、内容冗余

### 2.1 AGENTS.md ↔ CONSTITUTION.md：~70% 重叠

| 维度 | AGENTS.md | CONSTITUTION.md | 重叠度 |
|------|-----------|----------------|--------|
| 核心身份与价值（§1） | §1 (277行) | §1 (含扩展叙述) | **高** — 内容接近但表达不同 |
| 任务模式（§2） | §2 | §2 | **完全一致** |
| 输出格式（§3） | §3 | §3 | **完全一致** |
| 行为准则/SSOT（§4） | §4 | §4 | **完全一致** |
| 工程执行规范（§6→§5） | §6 | §5 | **完全一致**（章节编号偏移） |
| 权限边界（§7→§6） | §7 | §6 | **高重叠** |
| 异常冲突处理（§8→§7） | §8 | §7 | **完全一致** |
| 自检清单（§13→§8） | §13 | §8 | **完全一致** |

**CONSTITUTION.md 缺失的 AGENTS.md 专有章节**：
- §5 任务生命周期（Agent 执行流程）
- §9 Skill 使用规范
- §10-12 README/CHANGELOG/审计规范

**判定**：
- CONSTITUTION.md 声明为"通用 LLM 思想参考"，AGENTS.md 声明为"Agent 协同参考"
- 但两者的 §2、§3、§4、核心工程规范 完全重复
- 如果两者定位不同（LLM vs Agent），则重叠部分应合一、差异部分保留在两个文件中
- **建议**：将两者合并为单一源文件，或明确分工（CONSTITUTION 仅保留 LLM 产出规范，AGENTS 仅保留 Agent 执行流程规范）

### 2.2 specs/CBS-Memory.md：迁移占位符未清理

- `specs/大模型规范/CBS-Memory.md` 内容仅为"已迁移至 skills/..."占位
- 实际内容位于 `skills/pg-skl-agents-memory/references/CBS-Memory.md`
- **风险**：Agent 可能读到空规范文件；占位文件违反 SSOT 原则

### 2.3 knowledge 内重复文件名

| 文件名 | 位置1 | 位置2 | 语义差异 |
|--------|-------|-------|---------|
| `00_学习指南与项目概述.md` | abl/、srs/、zlm/ | — | 各自独立（不同项目），非冗余 |
| `33_进程管理.md` | srs/00_concepts/ | srs/04_app/ | 概念 vs 实现，编号冲突 |

**判定**：`00_学习指南` 是三份独立内容，不算冗余。`33_进程管理.md` 同名编号相同但分属不同目录，容易在搜索/引用时混淆。

---

## 三、命名与结构一致性

### 3.1 knowledge/ 目录：三种分隔符风格混用

| 风格 | 示例 | 适用范围 |
|------|------|---------|
| `NN_中文.md`（下划线） | `00_学习指南与项目概述.md` | abl/、srs/、zlm/ |
| `NN.中文.md`（句号） | `01.流媒体世界观与核心架构.md` | cpp20-high-performance-streaming-architecture/ |
| `kebab-case.md`（短横线英文） | `architecture-beyond-hermes.md` | knowledge/ 根目录独立文档 |
| `RTMP-中文.md`（无编号前缀） | `RTMP-交互原理详解.md` | cpp20/.../01.RTMP/ |

**影响**：混用不影响功能性，但增加了认知负担。建议统一为 `NN_中文.md`（abl/srs/zlm 已使用的主流风格）。

### 3.2 specs/ 目录：命名规范执行不严格

| 文件/目录 | 问题 |
|----------|------|
| `specs/大模型规范/CHANGELOG.md` | 无 `CBS-` 前缀，根据 CBS 标准不是规范文件，但放在规范目录下 |
| `specs/软件工程/安全/README.md` | 应命名为 `CBS-安全规范.md`（或原样保持为占位说明） |
| `specs/软件工程/架构/README.md` | 同上 |
| `specs/软件工程/语言/CBS-TypeScript前端规范.md` | 命名格式不一致：其他是 `CBS-{语言}编程规范.md`，此文件是 `CBS-TypeScript前端规范.md`（缺少"编程"二字且加了"前端"） |

### 3.3 zlm/ knowledge 编号体系：全局流水 vs 每层独立

- **abl/**：每层独立编号（00_~13_）
- **srs/**：每层独立编号（00_~37_）
- **zlm/**：全局流水编号（01~24），分散到不同层级子目录中

**影响**：zlm/ 的编号跳跃（如 `01_基础设施层` 包含 01, 02, 24）对初次阅读者不直观，不如 abl/srs 的按层 reset 编号方式。

### 3.4 README.md 错别字

- 第 48 行 `### 3. 组件职责于边界`：应为"职责**与**边界"
- 第 54 行 `### 3.1 LLM 职责于边界`：同上
- 第 138-139 行编号：两条"安装"步骤均标注为 `1.`，应为 `1.` 和 `2.`

---

## 四、占位与死角

### 4.1 knowledge/cpp20-advanced-programming-concepts/：空白目录

- 目录仅含一个 0 字节文件 `常用概念`（非目录）
- 该目录在 237 个 knowledge 文件中贡献为零
- **建议**：如计划开发则创建 README 说明规划；如已废弃则删除

### 4.2 agents/task-manager/SOUL.md：未完成模板

- 无 YAML frontmatter
- 多处 `TBD` 占位（Context、Goals、Constraints、Workflow、Skills）
- 引用路径使用旧的 `.walilns/` 前缀

### 4.3 三个 TODO 状态的 Skill

| Skill | 路径 | 状态 |
|-------|------|------|
| `architecture-design` | skills/architecture-design/ | SKILL.md 为 TODO 模板 |
| `cpp-development` | skills/cpp-development/ | SKILL.md 为 TODO 模板 |
| `pg-skl-product-management` | skills/pg-skl-product-management/ | SKILL.md 为 TODO 模板 |

这些 Skill 在其他 Skill 的 `related_skills` 元数据中可能被引用，但实际不可用。

### 4.4 specs/ 下的空壳目录

- `软件工程/安全/`：仅 README.md（目标声明，无实际规范）
- `软件工程/架构/`：仅 README.md（同上）

---

## 五、交叉引用验证汇总

### 5.1 引用正确（已验证有效）

| 引用源 | 引用目标 | 状态 |
|--------|---------|------|
| AGENTS.md §10 | `pg-skl-doc-readme-auditor` | ✅ 存在 |
| AGENTS.md §11 | `pg-skl-doc-changelog-auditor` | ✅ 存在 |
| README.md 附录 | `templates/workflows/panggou-lint.yml` | ✅ 存在 |
| README.md 附录 | `templates/configs/ruff.toml` | ✅ 存在 |
| README.md §4.3 | `rules/project_rules.md` | ✅ 存在 |
| pg-agt-gaga/SOUL.md | `../../skills/pg-skl-memory-management/SKILL.md` | ✅ 存在 |
| task-manager/SOUL.md | `../../skills/pg-skl-memory-management/SKILL.md` | ✅ 存在（但 SOUL.md 本身未完成） |
| specs/CBS-Memory.md 迁移链接 | `../../../skills/pg-skl-agents-memory/references/CBS-Memory.md` | ✅ 存在 |
| agents/ 引用 | `../../skills/pg-skl-memory-management/...` | ✅ 存在 |

### 5.2 skills/ 共计 57 个 Skill

- 55 个根级目录，其中 `pg-skl-ima` 含 3 个子 SKILL.md
- 各skill内部 SKILL.md ↔ scripts/ ↔ references/ 引用链经过抽样验证，基本正确
- 无发现 skills/ 内部断裂引用

---

## 六、问题分级与修复建议

### P0 — 立即修复（影响 Agent 运行时正确性）

| ID | 问题 | 影响文件数 | 修复方式 |
|----|------|-----------|---------|
| P0-1 | `.walilns/` 路径前缀 | 11 处 | 全局替换 `.walilns/` → 空字符串（改为项目根相对路径） |
| P0-2 | AGENTS.md 审计报告路径 | 1 处 | `.walilns/records/audit_reports/` → `records/audit_reports/` |

### P1 — 近期修复（降低认知负担、消除混淆）

| ID | 问题 | 修复方式 |
|----|------|---------|
| P1-1 | AGENTS.md / CONSTITUTION.md 高重叠 | 明确分工或合并：CONSTITUTION → LLM产出规范，AGENTS → Agent执行规范；或合并为单一 CONSTITUTION.md |
| P1-2 | CBS-Memory.md 占位文件 | 删除或替换为重定向（保留重定向但标注废弃日期） |
| P1-3 | README.md 错别字和编号错误 | 修复 3 处（"于"→"与"，安装步骤编号） |
| P1-4 | knowledge/cpp20-advanced-programming-concepts/ 空目录 | 删除或添加规划 README |

### P2 — 渐进优化（一致性提升）

| ID | 问题 | 修复方式 |
|----|------|---------|
| P2-1 | knowledge/ 三种命名分隔符 | 统一为 `NN_中文.md`（下划线风格） |
| P2-2 | zlm/ 全局流水编号 | 可选迁移为按层独立编号（与 abl/srs 一致） |
| P2-3 | specs/ 命名规范执行 | `安全/`、`架构/` 的 README → CBS-xxx.md；CHANGELOG 移至专用位置 |
| P2-4 | TypeScript 前端规范命名 | `CBS-TypeScript前端规范.md` → `CBS-TypeScript编程规范.md` |
| P2-5 | task-manager/SOUL.md 完成 | 填充 TBD 占位，使用正确的相对路径 |
| P2-6 | 三个 TODO Skill 状态标注 | 在 SKILL.md frontmatter 中添加 `status: draft` 或 `disabled: true` |

---

## 七、统计摘要

| 指标 | 数值 |
|------|------|
| 扫描文件总数 | ~880 个 |
| 发现损坏引用 | 12 处（11 处 `.walilns/` 前缀 + 1 处描述性引用） |
| 发现冗余 | 2 处实质性冗余（AGENTS↔CONSTITUTION、CBS-Memory 占位） |
| 发现命名不一致 | 5 处 |
| 发现占位/死角 | 6 处 |
| P0 问题 | 2 项（12 处引用） |
| P1 问题 | 4 项 |
| P2 问题 | 6 项 |

---

## 附录：完整 .walilns/ 引用修复对照表

```
AGENTS.md:262   → .walilns/records/audit_reports/       → records/audit_reports/
README.md:138   → .walilns\skills\pg-skl-git             → skills/pg-skl-git
README.md:139   → .walilns\agents\pg-agt-gaga            → agents/pg-agt-gaga
task-manager/SOUL.md:40 → .walilns/skills/pg-skl-memory-management → skills/pg-skl-memory-management
task-manager/SOUL.md:41 → .walilns/skills/pg-skl-memory-management → skills/pg-skl-memory-management
pg-skl-agent-creator/SKILL.md:30 → .walilns/skills/pg-skl-memory-management → skills/pg-skl-memory-management
pg-skl-agent-creator/README.md:5 → .walilns/skills/pg-skl-memory-management → skills/pg-skl-memory-management
pg-skl-agent-creator/references/specs.md:13 → .walilns/skills/pg-skl-memory-management → skills/pg-skl-memory-management
pg-skl-doc-agents-auditor/SKILL.md:24 → .walilns/ → (移除或改为"项目根目录")
pg-skl-memory-management/assets/examples/examples.md:8 → .walilns/skills/... → skills/...
records/audit_reports/audit-report-...:4 → .walilns/skills/pg-skl-skill-creator/... → skills/pg-skl-skill-creator/...
knowledge/architecture-beyond-hermes.md:9 → .walilns (描述性，可保留或注记历史)
```

---

*本报告由 WorkBuddy 全工程自动审计生成。审计工具：目录遍历 + grep 全文搜索 + 交叉引用验证。*

# Skill Creator 对比审计报告

**审计时间**: 2026-05-26
**审计对象**: `anthropics-skill-creator`（官方）vs `wl-skl-skill-creator`（自研）
**审计方式**: 100% 全量文件逐行审读

---

## 一、总览对比

| 维度 | 官方 (Anthropic) | 自研 (wl-skl) |
|------|------------------|---------------|
| **设计哲学** | Eval-driven, iterative, human-in-the-loop | Spec-driven, audit-first, compliance-oriented |
| **核心目标** | 创建出**好用**的 Skill | 创建出**合规**的 Skill |
| **文件数量** | 16 文件 | 13 文件 |
| **代码行数** | ~4,300 行（含 HTML） | ~900 行 |
| **脚本数** | 8 个 Python 脚本 | 1 个 Python 脚本 |
| **Agent 子角色** | 3 个 (grader/comparator/analyzer) | 0 个 |
| **评估方式** | 运行 claude -p 实测 + 人工评审 + A/B 盲比 | LLM 按评分表逐项审计 |
| **闭环标准** | 用户满意 / 反馈为空 / 无法改进 | 100/100 分 |
| **SKILL.md 行数** | 486 行 | 88 行 |
| **description 格式** | 自然语言，偏"推销式" | WHEN...THEN 模式 |

---

## 二、架构层对比

### 2.1 工作流核心差异

**官方**：`Capture Intent → Interview → Write Draft → Run Tests → Grade → Human Review → Improve → Description Optimize → Package`

这是一个**实验科学**的流程：写假设→做实验→看结果→调整假设→再实验。核心是"跑起来看效果"。

**自研**：`Parse Intent → Identify Domain → LLM Audit → Create/Fix → Re-audit (闭环) → Report`

这是一个**审计合规**的流程：对规范→查偏离→修合规→再核对。核心是"对规范检查合规性"。

**关键洞察**：两者解决的是**不同问题**。官方回答"这个 Skill 好不好用"，自研回答"这个 Skill 规不合规"。这两个问题有交集但不等价。

### 2.2 评估机制对比

| 机制 | 官方 | 自研 |
|------|------|------|
| **实测运行** | claude -p 执行测试 prompt，检测 Skill 是否触发 | 无 |
| **基线对比** | with_skill vs without_skill 对照 | 无 |
| **量化评分** | pass_rate、time、tokens 的 mean/stddev | 100 分制评分表 |
| **人工评审** | HTML eval viewer + feedback.json | 审计报告（LLM 生成） |
| **A/B 盲比** | comparator.md 做 blind A/B | 无 |
| **触发优化** | run_loop.py 优化 description 触发率 | 无 |
| **统计基准** | benchmark.json 含 delta 计算 | 无 |

**官方独有的关键能力**：
1. **实际触发验证**：通过 `run_eval.py` 真实调用 `claude -p` 来检测 Skill 是否被正确触发，这是检验 description 有效的唯一真实手段
2. **基线对比思维**：任何评估都有 with_skill vs without_skill（或 old_skill vs new_skill），让数据说话而非凭感觉
3. **触发率统计**：每个 query 跑 3 次取均值，计算 trigger_rate，有统计显著性
4. **描述优化闭环**：`improve_description.py` 基于失败案例自动改进 description，train/test split 防过拟合
5. **人工反馈机制**：eval viewer 让用户逐条审查输出并给反馈，反馈作为改进输入

### 2.3 脚本功能对比

| 官方脚本 | 行数 | 功能 | 自研对应 |
|----------|------|------|----------|
| `run_eval.py` | 310 | 运行 claude -p 测试触发 | 无 |
| `run_loop.py` | 328 | eval + improve 循环 | 无 |
| `improve_description.py` | 248 | LLM 改进 description | 无 |
| `aggregate_benchmark.py` | 402 | 聚合统计 benchmark | 无 |
| `generate_report.py` | 327 | 生成 HTML 报告 | 无 |
| `package_skill.py` | 137 | 打包 .skill 文件 | 无 |
| `quick_validate.py` | 103 | 验证 frontmatter 合规 | specs-audit.md 中 LLM 审计 |
| `utils.py` | 47 | 解析 SKILL.md | 无（LLM 直接读） |
| **合计** | **1,902** | | |
| `batch_auditor.py` | | | 58 行，仅扫描目录 |

**核心差异**：官方脚本实现**可运行的评估基础设施**，自研脚本仅做**目录扫描调度**。官方脚本功能密度远高于自研。

---

## 三、SKILL.md 指令对比

### 3.1 写作风格

| 维度 | 官方 | 自研 |
|------|------|------|
| **语气** | 休闲、口语化、对话式（"Cool? Cool."） | 正式、结构化、指令式 |
| **说理方式** | 解释 why（"explain the why"）| 规定 what（"必须"、"禁止"） |
| **MUST/NEVER** | 刻意避免，用解释替代（"if you find yourself writing ALWAYS...that's a yellow flag"） | 大量使用（Constraints 8 条必须 + 10 条禁止） |
| **灵活性** | 高度灵活（"you should always be flexible"） | 严格规定（"闭环强制"、"禁止绕过"） |
| **篇幅** | 486 行，叙事为主 | 88 行，结构为主 |

**官方的独特理念**：
- "Try to explain the why behind everything" — 认为 LLM 足够聪明，理解原因比死守规则更有效
- "If you find yourself writing ALWAYS or NEVER in all caps, or using super rigid structures, that's a yellow flag" — 反对僵化指令
- "Generalize from the feedback" — 强调泛化而非过拟合
- "Keep the prompt lean" — 精简而非堆砌

**自研的独特理念**：
- "脚本纯调度" — 所有判断由 LLM 完成
- "SSOT 原则" — 单一真理源避免不一致
- "内容归属规则" — SKILL.md vs specs.md 的职责划分矩阵
- "闭环强制" — 必须审计-修复-再审计直到满分

### 3.2 SKILL.md 章节结构

| 官方章节 | 自研对应 |
|----------|----------|
| (无正式 When to Use) | When to Use（必须） |
| (无 Overview) | Overview（按需） |
| Creating a skill (Capture Intent → Write SKILL.md) | Step-by-Step Instructions（必须） |
| Running and evaluating test cases | (无对应) |
| Improving the skill | (隐含在闭环流程中) |
| Blind comparison | (无对应) |
| Description Optimization | (无对应) |
| Claude.ai / Cowork 平台适配 | (无对应) |
| (无 Constraints) | Constraints & Boundaries（必须） |
| (无 Verification) | Verification（必须） |
| (无 Script Reference) | Script Reference（有脚本时必须） |
| (无 Resources) | Resources（必须） |
| (无 Follow-Up) | Follow-Up（按需） |

**分析**：官方 SKILL.md 没有采用固定章节模板，而是按工作流自然组织。自研采用严格的 7 段式章节模板。官方更"叙事"，自研更"表格化"。

### 3.3 Frontmatter 规范

| 字段 | 官方 | 自研 |
|------|------|------|
| `name` | kebab-case, ≤64 字符 | kebab-case, ≤64 字符, **必须与目录名匹配** |
| `description` | 自然语言，偏长，含触发场景，推荐"pushy" | WHEN...THEN 格式，1-1024 字符 |
| `license` | 无 | Apache-2.0 |
| `compatibility` | 无 | 自由文本描述 |
| `allowed-tools` | 无 | 空格分隔 |
| `metadata` | 无 | 含 version/tags/category 等 |

**差异**：自研的 frontmatter 更完整（有 license/compatibility/allowed-tools/metadata），官方只有 name + description。

**官方关于 description 的关键洞察**：
- "Claude has a tendency to undertrigger skills" — 所以 description 要"a little bit pushy"
- description 是**唯一的触发机制**，所有"when to use"信息都应该在 description 中
- 有完整的 description 优化闭环来自动调优触发率

---

## 四、评估体系对比

### 4.1 官方评估体系

```
evals.json (测试用例)
    → run_eval.py (运行 claude -p 实测)
    → grading.json (评分结果)
    → aggregate_benchmark.py (聚合统计)
    → benchmark.json (含 mean/stddev/delta)
    → eval-viewer (可视化 + 人工反馈)
    → improve_description.py (自动优化)
    → 循环迭代
```

**关键特性**：
1. **客观性**：通过实际运行 claude -p 来验证触发，而非主观判断
2. **统计性**：每个 query 跑 3 次，计算 trigger_rate，有 mean/stddev
3. **对照性**：always with_skill vs without_skill 基线对比
4. **防过拟合**：60% train / 40% test split，按 test score 选最优
5. **迭代性**：自动改进 description 最多 5 轮，每轮有 HTML 报告
6. **人机协作**：eval viewer 让人类审查输出质量，反馈驱动改进

### 4.2 自研评估体系

```
specs-audit.md (100 分评分表)
    → LLM 逐项评分
    → 审计报告
    → 修复不合规项
    → 重新审计
    → 循环至 100 分
```

**关键特性**：
1. **全面性**：6 大类 100 分 + 2 附加项，覆盖目录/文档/Frontmatter/章节/质量/分类
2. **专业性**：8 领域专家体系，根据 Skill 领域切换审计视角
3. **确定性**：100 分是硬标准，不达 100 不算完成
4. **SSOT**：specs.md 是唯一规范来源，审计对照此规范

### 4.3 评估维度互补性

| 维度 | 官方覆盖 | 自研覆盖 |
|------|----------|----------|
| Skill 是否被正确触发 | ✅ (run_eval.py) | ❌ |
| Skill 输出质量 | ✅ (grading + human review) | ❌ |
| Skill 结构合规 | ✅ (quick_validate.py，仅 frontmatter) | ✅ (全面审计) |
| Skill 内容质量 | ❌ (依赖 human review) | ✅ (冗余/混乱/幻觉检测) |
| 基线对比 | ✅ (with/without skill) | ❌ |
| 跨迭代对比 | ✅ (iteration N vs N-1) | ❌ |
| 触发率优化 | ✅ (run_loop.py) | ❌ |
| 专业领域适配 | ❌ | ✅ (8 领域专家体系) |
| 内容归属规则 | ❌ | ✅ (§3.4 判定矩阵) |
| 脚本质量规范 | ❌ | ✅ (§4 脚本规范) |

---

## 五、官方值得借鉴的能力

### 5.1 🔴 P0 — 必须借鉴

#### 1. 实测触发验证机制

**问题**：自研 Skill 的 description 写了 WHEN...THEN，但**从未验证它是否真的能被正确触发**。这是一个根本性缺陷——合规不等于好用。

**建议**：引入触发验证能力：
- 创建 `scripts/trigger_eval.py`，给定一组 (query, should_trigger) 对，调用 claude -p 验证触发率
- 或至少在审计时增加一项："description 的触发关键词是否覆盖 When to Use 中的场景词"，并给出覆盖度评分

#### 2. description 优化闭环

**问题**：官方发现 Claude 天然有"欠触发"倾向（undertrigger），所以 description 要"a little bit pushy"。自研的 WHEN...THEN 格式是结构化的，但从未实测验证其触发效果。

**建议**：
- 在 specs-audit.md 中增加"触发关键词覆盖度"评分项
- 或引入 `improve_description.py` 的简化版：LLM 分析 description 中的触发词覆盖情况，建议补充

#### 3. 基线对比思维

**问题**：自研只做"合规审计"，不做"效果对比"。一个 100 分合规的 Skill 可能实际效果不如一个 80 分但更实用的 Skill。

**建议**：在审计报告中增加"实用性评估"维度（可以是附加分），关注：
- description 是否容易被正确触发
- 核心步骤是否可执行（而非只看格式）
- 产出是否可量化验证

### 5.2 🟡 P1 — 建议借鉴

#### 4. "Explain the why" 的写作指导

**问题**：自研大量使用"必须"/"禁止"的指令式风格，但官方认为"如果 LLM 理解了 why，效果比死守规则更好"。

**建议**：在 specs.md §5.5 高质量产物引导中，增加：
- "解释原因优先于强制规则"的指导
- "避免全大写 ALWAYS/NEVER，改用自然语言解释为什么重要"

#### 5. Eval Viewer（可视化评审界面）

**问题**：自研的审计报告是纯 Markdown，没有可视化界面。官方有完整的 eval-viewer，支持：
- 逐条查看 prompt + output
- 在线写 feedback
- 跨迭代对比

**建议**：这个工程量较大，但可以考虑为审计报告增加 HTML 格式输出选项，使审计结果更直观。

#### 6. 人工反馈机制

**问题**：自研完全依赖 LLM 审计，没有人类审查环节。官方强调 human review 是核心。

**建议**：在闭环验证流程中增加可选的"人工审查"步骤：
- 审计报告生成后，提示用户审查关键项
- 将用户反馈纳入下一轮修复的输入

#### 7. package_skill.py（打包分发）

**问题**：自研没有打包/分发机制。官方有 `package_skill.py` 生成 .skill 安装包。

**建议**：增加打包脚本，支持将 Skill 打包为可安装格式。

### 5.3 🟢 P2 — 可选借鉴

#### 8. Blind A/B Comparison

**问题**：官方有 comparator.md + analyzer.md 做盲比分析。自研没有对比机制。

**建议**：在优化已有 Skill 时，可引入"修改前 vs 修改后"的盲比机制，验证修改是否真的改进。

#### 9. 平台适配（Claude.ai / Cowork）

**问题**：官方有不同平台的适配指南。自研没有。

**建议**：当 Skill 需要跨平台使用时，增加平台差异说明。

#### 10. 8 领域专家体系的深化

**问题**：自研有 8 领域专家体系，但实际只是关键词匹配 + 检查项列表。官方没有显式专家体系，但 grader.md 中的"Critique the Evals"机制实现了隐式的专业判断。

**建议**：专家体系可以更深入——不只是检查项列表，而是为每个领域提供典型的失败模式和修复模式。

---

## 六、自研优于官方的方面

### 6.1 规范化程度

自研有完整的 `specs.md`（449 行）+ `specs-audit.md`（190 行），定义了：
- 目录结构规范
- SKILL.md 7 段式章节模板
- Frontmatter 字段规范（对齐 agentskills.io）
- 脚本规范（纯调度、跨平台、UTF-8、pathlib）
- 内容归属判定矩阵（§3.4）
- LLM 质量引导（冗余/混乱/幻觉检测）

官方没有正式的规范文档，所有"规范"都是嵌入在 SKILL.md 的叙事中的隐性知识。

### 6.2 质量引导体系

自研的 §5 LLM 质量引导规范是独创的：
- 内容冗余检测（4 种类型 + 判定规则）
- 章节混乱检测（6 种类型 + 修复方式）
- 幻觉风险防控（6 种风险模式 + 4 条强制规则）
- 文档/章节归并指引
- 高质量产物引导（结构/内容/上下文三维度）

官方完全没有这些——它依赖人工评审来发现质量问题。

### 6.3 内容归属规则（§3.4 判定矩阵）

自研独创的"执行时挡路→SKILL.md，审计时对照→specs.md"判定矩阵解决了"规范该写在哪里"的根本问题，这是官方没有触及的。

### 6.4 批量审计能力

自研有 `batch_auditor.py` 支持扫描目录下所有 Skill 并逐项审计。官方没有批量处理能力。

### 6.5 闭环验证的确定性

自研的"100/100 硬标准"虽然严格，但提供了**明确的完成条件**。官方的"用户满意"是主观标准，可能导致过早结束或无限迭代。

---

## 七、综合评估与建议

### 7.1 核心结论

| | 官方 | 自研 |
|---|------|------|
| **回答的问题** | Skill 好不好用？ | Skill 规不合规？ |
| **验证方式** | 运行实测 | 规范对照 |
| **可靠性** | 高（实测数据说话） | 中（合规≠好用） |
| **覆盖面** | 窄（只看效果） | 广（全面审计） |
| **自动化程度** | 高（脚本驱动） | 中（LLM 主导） |
| **可操作性** | 高（看数据改 Skill） | 中（看分数改格式） |

**一句话总结**：官方是"实验科学家"，自研是"审计师"。两种角色都需要，但目前自研缺少了"实验"这个关键环节。

### 7.2 行动建议（按优先级）

| 优先级 | 建议 | 工作量 | 预期收益 |
|--------|------|--------|----------|
| P0-1 | 在 specs-audit.md 增加"触发关键词覆盖度"评分项 | 小 | 验证 description 有效性 |
| P0-2 | 在审计流程中增加"核心步骤可执行性"检查 | 中 | 确保合规≠空洞 |
| P0-3 | 引入 `trigger_eval.py` 实测触发验证 | 大 | 根本解决"合规但不好用"问题 |
| P1-1 | specs.md §5.5 增加"解释 why"写作指导 | 小 | 提升 Skill 内容质量 |
| P1-2 | 审计报告增加 HTML 格式输出 | 中 | 提升审计结果可读性 |
| P1-3 | 闭环流程增加可选人工审查步骤 | 小 | 人机协作提升质量 |
| P1-4 | 增加 `package_skill.py` | 中 | 支持 Skill 分发安装 |
| P2-1 | 引入修改前后盲比机制 | 大 | 验证修改效果 |
| P2-2 | 深化专家体系（典型失败/修复模式） | 中 | 提升专业领域审计质量 |
| P2-3 | 增加平台适配说明 | 小 | 跨平台支持 |

### 7.3 最小可行改进方案

如果只做 3 件事，做这 3 件：

1. **specs-audit.md 增加触发覆盖度评分**（+5 分附加项）：检查 description 中的触发关键词是否覆盖 When to Use 的所有场景，检查是否有 should-not-trigger 的近似词排斥
2. **specs-audit.md 增加可执行性评分**（+5 分附加项）：检查 Step-by-Step 中的步骤是否可直接执行（而非只检查格式合规），检查 Verification 标准是否可客观验证
3. **SKILL.md 增加"解释 why"指导**：在 Constraints 中不只写"禁止"，而是附带原因说明

---

## 八、文件清单

### 官方文件（16 个）

| 文件 | 行数 | 功能 |
|------|------|------|
| SKILL.md | 486 | 核心指令 |
| agents/grader.md | 224 | 评分 Agent |
| agents/comparator.md | 203 | A/B 盲比 Agent |
| agents/analyzer.md | 275 | 分析 Agent |
| references/schemas.md | 431 | JSON Schema |
| scripts/run_eval.py | 310 | 触发验证 |
| scripts/run_loop.py | 328 | 优化循环 |
| scripts/improve_description.py | 248 | Description 优化 |
| scripts/aggregate_benchmark.py | 402 | 基准聚合 |
| scripts/generate_report.py | 327 | HTML 报告 |
| scripts/package_skill.py | 137 | 打包 |
| scripts/quick_validate.py | 103 | Frontmatter 验证 |
| scripts/utils.py | 47 | 工具函数 |
| eval-viewer/generate_review.py | 471 | 评审服务器 |
| eval-viewer/viewer.html | 1326 | 评审前端 |
| assets/eval_review.html | 147 | 触发评估前端 |

### 自研文件（13 个）

| 文件 | 行数 | 功能 |
|------|------|------|
| SKILL.md | 88 | 核心指令 |
| README.md | 58 | 项目说明 |
| CHANGELOG.md | 192 | 变更记录 |
| requirements.txt | 11 | 依赖声明 |
| references/specs.md | 449 | 技能规范 |
| references/specs-audit.md | 190 | 审计评分 |
| scripts/batch_auditor.py | 58 | 批量扫描 |
| tests/test_skill_creator.py | 167 | 测试脚本 |
| assets/examples/EXAMPLES.md | 25 | 使用示例 |
| assets/examples/skl-example.md | 148 | SKILL.md 示例 |
| assets/data/audit_reports/ | - | 审计报告目录 |
| assets/data/audit_reports/audit_report_20260526_140700.md | - | 审计报告 1 |
| assets/data/audit_reports/audit_report_20260526_144300.md | - | 审计报告 2 |

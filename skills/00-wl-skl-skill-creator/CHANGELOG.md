# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [7.2.0] - 2026-05-26

### Fixed
- specs.md：脚本职责定义 4 处矛盾（§4.3/§6.1#9/§7.1 措辞统一指向 §4.4，删除所有"调度和机械操作"旧措辞）
- specs.md §9.1：术语表"纯调度"→"确定性操作"，与 §4.4 核心原则对齐
- specs.md §4.4：新增"灰区判定原则"（4 种边界场景 + 判定方式 + 优先选脚本原则）
- specs.md §5.1：脚本冗余行检测方法简化为纯链接引用 §4.4，消除语义重叠
- specs.md §4.3：确定性职责行精简为一行 + 链接，避免与 §4.4 重复
- specs-audit.md：专业领域专家体系完整定义移至 specs.md §7.5，audit 仅保留引用链接（消除跨文件重复 + 完善归属）
- specs-audit.md §6：内容精炼检查项量化（连续叙述 >30 行无标题分割视为过长，同一语义 >3 行无结构化标记视为冗余）

### Changed
- specs.md §1.2：核心原则"脚本纯调度"→"脚本确定性"
- specs.md §5.5：高质量产物引导从"创建和修复"扩展为"创建、修复或审计"，新增审计阶段引导
- specs.md §9.2：常用动词标注"示例不限于此"，消除穷举误解
- specs-audit.md §5：每条 LLM 质量检查项内联核心判定标准（1-2 行），支持执行自包含
- specs-audit.md §1-§7：所有评分项新增 ✅ 通过示例 / ❌ 失败示例列，消除宽松评分倾向
- specs-audit.md 概述：新增"审计执行准备"阅读顺序指引；审计执行者和职责描述改为引用 specs.md §4.4
- specs-audit.md §11：专业领域加分新增触发条件说明（匹配 §7.5 关键词时触发，匹配失败不扣分）
- specs-audit.md：新增 §12 评分一致性规则（强制）：扣分须引用条款、得分须附依据、同类问题统一标准、边界场景按就低原则
- SKILL.md version：7.1.0 → 7.2.0

## [7.1.0] - 2026-05-26

### Changed
- specs.md §4.3："纯调度"→"确定性职责"，脚本职责从"仅调度和机械操作"升级为"所有确定性操作（机械、固定、可穷举）"
- specs.md §4.4：整节重写为"脚本与 LLM 分工规范"——核心原则升级为"确定性操作→脚本，语义理解→LLM"；新增分工定义表（5 维对比）；判定矩阵从 9 条扩充至 20 条（✅13 条 + ❌7 条），覆盖格式校验/模板生成/文件重组/数据转换/版本操作/diff/链接检测/配置解析等确定性场景；判定流程从"批量操作"改为"确定性+复杂度"双条件；冗余脚本检测新增"语义越界脚本"类型；边界判定从"灰度 3 级"改为明确二分法（✅确定性 13 条 vs ❌语义理解 5 条）+ 关键判断口诀
- specs-audit.md 概述："脚本仅负责调度"→"脚本负责确定性操作"
- specs-audit.md §5 脚本必要性检测：检查内容从"机械批量操作"更新为"确定性操作（相同输入→相同输出）"
- SKILL.md Constraints："脚本纯调度"→"脚本确定性"，约束内容同步更新
- SKILL.md Script Reference：batch_auditor.py 描述"纯调度脚本"→"确定性操作脚本"

## [7.0.0] - 2026-05-26

### Added
- specs.md §4.4：新增"脚本必要性判定"完整规范——判定矩阵（9 种条件）、判定流程图、冗余脚本检测（5 种类型）、"纯调度"边界判定（灰度区域 3 级分类）
- specs.md §5.1：内容冗余检测新增"脚本冗余"类型，引用 §4.4
- specs-audit.md §5：新增"脚本必要性检测"评分项（4 分），检查冗余/可替代/僵尸脚本
- SKILL.md Constraints：新增"脚本必要性"约束条目，引用 specs.md §4.4

### Changed
- specs-audit.md §5 评分调整：18→22 分（+4 脚本必要性检测）
- specs-audit.md §7 评分调整：8→4 分（-4 文档职责分离/冗余文档各减半，与 §5 冗余检测重叠）
- 总分保持 100 不变：15+12+15+20+22+12+4=100
- SKILL.md version：6.2.0 → 7.0.0

## [6.2.0] - 2026-05-26

### Added
- specs-audit.md §9：新增"触发覆盖度"附加评分项（+5 分），检查 description 触发关键词是否覆盖 When to Use 所有场景词，以及近似词排斥说明。借鉴自官方 Anthropic skill-creator 的实测触发验证机制
- specs-audit.md §10：新增"核心步骤可执行性"附加评分项（+5 分），检查 Step-by-Step 步骤是否可直接执行（而非模糊指令），Verification 标准是否可客观判定。借鉴自官方 skill-creator 的 test cases 思路
- specs-audit.md：附加分上限从 10 分提升至 20 分
- specs.md §5.5 内容引导：新增"解释 why 优先于强制规则"指导原则，附带僵化写法 vs 解释写法的对比示例
- SKILL.md Constraints：新增"解释 why"约束条目，引用 specs.md §5.5

### Changed
- SKILL.md Constraints：所有约束条目改为附带原因说明的写法（"——"后附解释），替代原有的纯指令式风格
- SKILL.md version：6.1.0 → 6.2.0

## [6.1.0] - 2026-05-26

### Added
- specs.md §3.4：新增"SKILL.md 与 specs.md 内容归属规则"——明确判定矩阵（执行时挡路→SKILL.md，审计时对照→specs.md）、判定流程图、冲突解决机制、示例表
- SKILL.md Constraints：新增"内容归属"约束条目，引用 specs.md §3.4
- specs-audit.md 评分项：新增"内容归属合规"（3 分），检查 SKILL.md Constraints 中的约束是否符合归属规则

### Changed
- specs.md §5.5："自包含"定义修正为"执行自包含"，明确区分执行必要信息（必须内联）与审计/扩展参考（放 references/），消除与"渐进式披露"的矛盾
- specs-audit.md 评分调整：内容冗余检测 5→4、归并需求检测 4→2，为内容归属合规腾出 3 分

## [6.0.0] - 2026-05-26

### Changed
- 审计执行者从脚本切换为 LLM：所有审计判断（结构检查、内容检查、质量检查、评分）全部由 LLM 完成
- SKILL.md Step-by-Step：移除 audit_engine.py 引用，改为 LLM 直接审计流程；新增批量审计模式
- SKILL.md Script Reference：删除 audit_engine.py 子节，精简 batch_auditor.py 为纯调度说明
- SKILL.md Verification：改为 LLM 审计验证（得分 100/100），移除脚本退出码要求
- SKILL.md Constraints：新增"脚本纯调度"约束，移除"全量测试强制"
- specs.md §1.2：核心原则"全量测试强制"改为"脚本纯调度"
- specs.md §4：脚本规范精简——删除 §4.3 脚本触发精准性和 §4.4，新增"纯调度"必须要求
- specs.md §7：审计引擎规范改为 LLM 审计规范，新增审计流程和执行者定义
- specs.md §8.1：闭环验证流程改为 LLM 审计驱动
- specs.md §6.1：新增第 9 条"脚本不得包含任何审计逻辑"
- specs.md §9.1：术语表新增"纯调度"，移除"全量测试"
- specs-audit.md：统一为 LLM 审计评分体系，移除脚本评分/LLM 评分区分
- specs-audit.md：评分重组——目录结构 12→15、LLM 质量检查 13→18、脚本规范 8 分删除
- specs-audit.md：报告格式新增"审计方式: LLM 审计"，移除测试结果章节
- batch_auditor.py：精简为纯调度脚本（仅扫描目录输出列表），移除 audit_engine.py 调用
- test_skill_creator.py：移除 test_audit_engine() 测试，test_batch_auditor() 改为扫描功能测试，新增 forbidden_files 检查

### Removed
- scripts/audit_engine.py：所有审计逻辑不再由脚本承担，全部由 LLM 完成

## [5.0.0] - 2026-05-26

### Added
- specs.md §4 脚本规范：Script Reference 章节格式模板、Step-by-Step 与脚本对应关系、脚本触发精准性规则、脚本质量要求
- specs.md §5 LLM 质量引导规范：内容冗余检测、章节混乱检测、LLM 幻觉防控、文档/章节归并指引、高质量产物引导
- specs-audit.md §5 脚本规范评分（8 分）、§6 LLM 质量检查评分（13 分）
- specs-audit.md 专业领域专家体系（从 specs.md 移入，归属审计引擎）

### Changed
- specs.md 章节重组：删除 §2 专家体系（移至 specs-audit.md）、删除 §8 自我进化（非 Skill 规范）、删除 §1.3 约束概述（与 §6 重复）、原 §3→§2、原 §4→§3、原 §5→§6、原 §6→§7、原 §7→§8、原 §9→§9
- specs.md §6 约束边界精简去重（12 条→8 条必须，10 条→10 条禁止，6 条→6 条按需）
- specs-audit.md 评分细则重组：8 个主评分项（目录结构 12 + 文档完整性 12 + Frontmatter 15 + 章节完整性 20 + 脚本规范 8 + LLM 质量 13 + 内容质量 12 + 文档分类 8 = 100）+ 2 个附加项（10 分）
- specs-audit.md 通用检查项删除（与评分细则重复）

### Removed
- specs.md §2 专业领域专家体系（移至 specs-audit.md）
- specs.md §8 自我进化机制（非 Skill 规范，属于运维流程）
- specs.md §1.3 约束边界概述（与 §6 约束边界重复）

## [4.5.0] - 2026-05-26

### Changed
- 全局用词统一：消除"组织推荐/可选/推荐/必填"混用，统一为"必须"和"按需"两级
- specs.md §1.1/§1.2/§1.3/§3.1/§3.2/§4.2/§4.3/§5.1/§5.3/§6.1/§9.1 用词统一
- specs-audit.md §1/§2/§9 用词统一
- audit_engine.py 输出文本和注释用词统一

## [4.4.0] - 2026-05-26

### Changed
- 移除 `references/script-reference.md`，脚本参考信息直接写入 SKILL.md Script Reference 章节
- SKILL.md Script Reference 从表格+外链改为包含参数、示例、工作流程的完整内联说明
- specs.md §3.1 目录结构去掉 script-reference.md
- specs.md §4.1 新增"脚本参考信息直接写在 SKILL.md"的说明
- specs.md §4.2 Script Reference 章节说明更新
- specs-audit.md §2 检查项从 script-reference.md 文件存在改为 SKILL.md Script Reference 章节内容检查
- specs-audit.md §6 文档职责分离去掉 script-reference.md
- audit_engine.py: 移除 script-reference.md 所有引用和检查逻辑
- audit_engine.py: 新增 Script Reference 章节内容检查（参数+示例）
- audit_engine.py: 修复所有章节提取正则，排除 `###` 子标题误匹配
- test_skill_creator.py: 必需文件列表去掉 script-reference.md
- README.md: 目录结构去掉 script-reference.md

## [4.3.0] - 2026-05-26

### Changed
- SKILL.md: `metadata.version` 从 "4.1.0" 更新为 "4.2.0"（与 CHANGELOG 同步）
- audit_engine.py: EXPERT_ROLES 从 12 角色体系对齐为 specs.md §2 的 8 领域体系
- audit_engine.py: `_expert_analysis()` 基于 specs.md §2 领域进行专项检查
- audit_engine.py: version 检查从顶层 `version` 改为 `metadata.version`（agentskills.io 规范）
- audit_engine.py: 顶层 `version` 字段检测为不合规（扣分项）
- audit_engine.py: `_check_cross_platform()` 从检查 `platforms` 改为检查 `compatibility`
- audit_engine.py: 修复安全风险检查自引用误报（排除注释和字符串字面量）
- audit_engine.py: 修复硬编码路径检测误报（排除正则表达式和检查逻辑自身代码）
- batch_auditor.py: 内联 `__import__('re')` 改为顶层 `import re`
- specs.md §1.2: 专家身份从"强制"降级为"推荐"
- specs.md §3.1: 目录结构区分"最低合规"（agentskills.io）与"组织推荐完整"
- specs.md §3.2: README.md/CHANGELOG.md 标注为"组织推荐"
- specs-audit.md §1: 目录结构检查项标注合规级别
- specs-audit.md §2: 文档检查项标注合规级别
- specs-audit.md §9: 新增专业领域加分（5 分，推荐非强制）

## [4.2.0] - 2026-05-26

### Changed
- SKILL.md: `compatibility` 从 YAML 数组改为自由文本（符合 agentskills.io 规范）
- SKILL.md: `allowed-tools` 从 YAML 数组改为空格分隔字符串（符合 agentskills.io 实验性字段格式）
- SKILL.md: `metadata.version` 值改为字符串类型（`"4.1.0"`）
- specs.md §4.2: frontmatter 示例全面对齐 agentskills.io 规范（version 移至 metadata、新增 compatibility/allowed-tools 示例）
- specs.md §4.3: 元数据字段规范表重写（新增 allowed-tools/name-目录匹配/description 长度限制，删除顶层 version）
- specs-audit.md §3: Frontmatter 评分项新增 name-目录匹配检查、allowed-tools 格式检查、顶层 version 禁止检查
- assets/examples/skl-example.md: 示例 frontmatter 对齐标准（version 移至 metadata、platforms → compatibility）

## [4.1.0] - 2026-05-26

### Changed
- SKILL.md frontmatter 对齐 agentskills.io 规范：version 移至 metadata，新增 compatibility/allowed-tools
- 精简 SKILL.md：移除冗余的专家身份描述和工作流引用

### Removed
- 删除 `scripts/create_skill.py`：LLM 可直接创建目录和文件，无需脚本
- 删除 `scripts/optimize_skill.py`：LLM 修复比脚本更灵活精准
- 删除 `scripts/domain_expert_analyzer.py`：关键词匹配的形式主义，LLM 原生胜任
- 删除 `scripts/index.json`：僵尸文件，引用 5 个不存在的脚本
- 删除 `references/workflow.md`：与 SKILL.md Step-by-Step 90% 重复
- 删除 `references/specs-closure-checklist.md`：与 specs.md / specs-audit.md 大量重叠
- 移动 `scripts/fix_本工程_encoding.py` → `tools/fix_本工程_encoding.py`（通用工具，非 skill-creator 专属）

### Fixed
- specs-audit.md 精简为仅评分细则 + 报告格式（移除领域识别机制/文档分类标准重复内容）
- script-reference.md 移除已删除脚本的描述
- specs.md 移除对 specs-closure-checklist.md 的引用

## [Unreleased]

### Added
- 添加强制目录结构规范（scripts/、references/、tests/、assets/）
- 添加必需文件规范（scripts/script-reference.md、references/specs.md、tests/test_*.py）
- 添加 assets/data/audit_reports/ 目录存放审计报告
- 添加 assets/examples/ 目录存放示例文档
- 添加 assets/templates/、assets/media/、assets/libs/、assets/bin/ 按需目录
- 添加 requirements.txt 依赖声明文件
- 创建 scripts/script-reference.md 脚本参考文档
- 创建 tests/test_skill_creator.py 测试脚本
- 添加示例文件位置检查（references/ 不应包含示例文件）
- 添加 BOM 字符检测（U+FEFF）

### Changed
- 更新 specs.md 完善目录结构规范和约束边界
- 更新 specs.md 添加文档分离原则和内容边界约束
- 更新 specs.md 添加文件类型与目录映射表
- 更新 audit_engine.py 支持新的强制目录检查
- 更新 audit_engine.py 修复 docstring 检测逻辑（支持 shebang 和编码声明）
- 更新 audit_engine.py 修复 open() 编码检测逻辑（只检测未指定编码的情况）
- 更新 audit_engine.py 添加示例文件位置检查
- 更新 audit_engine.py 添加 BOM 字符检测
- 更新 audit_engine.py 添加测试脚本位置检查（不应放在 scripts/）
- 更新 create_skill.py 创建符合新规范的目录结构
- 更新 fix_skill.py 修复缺失的必需目录和文件
- 更新 README.md 反映新的目录结构
- 修复脚本的控制台编码问题
- 移动 skl-example.md 从 references/ 到 assets/examples/
- 成功审计并修复 memory-management 技能（从 45/100 提升到 100/100）

### Renamed
- `skill-creator/` → `wl-skl-skill-creator/`（符合 wl-skl- 前缀命名规范）
- `test_skill-creator.py` 删除（与 test_skill_creator.py 重复且命名不规范）
- skill-protocol.md → specs.md（核心协议规范）
- audit-specs.md → specs-audit.md（审计报告规范）
- closure-checklist.md → specs-closure-checklist.md（闭环验证清单）

### Removed
- `scripts/__pycache__/` 及 `.pyc` 文件（project_rules 禁止提交）

## [3.7.0] - 2026-04-26

### Added
- 支持 Skill Protocol v3.7.0（组织增强版）
- 添加强制闭环验证
- 添加全量测试强制要求

## [3.50] - 2026-04-25

### Added
- 支持 Skill Protocol v3.50

## [1.0.0] - 2026-04-01

### Added
- 初始版本创建
- 基础功能实现
# Changelog

## [3.39] - 2026-04-18

### Added

- 增强 5.7 内容组织规范，明确 references 目录处理标准：
  - 详细标准分离：必须将详细的审计标准、报告模板、复杂逻辑说明、过长步骤详解移至 `references/` 目录
  - 目录要求：对于包含详细内容的技能，`references/` 目录为必需
  - 文件命名：references 中的文件应使用 kebab-case 命名
  - 引用规范：明确相对路径引用格式

## [3.38] - 2026-04-19

### Added

- 新增 5.7 内容组织最佳实践：
  - 核心流程优先：SKILL.md 应保持简洁，只包含核心流程和关键信息
  - 详细标准分离：将详细的审计标准、评估标准、报告模板等移至 `references/` 目录
  - 分层加载：利用 Progressive Disclosure 机制，让 Agent 按需加载详细内容
  - 引用规范：在 SKILL.md 中使用相对路径引用 references 中的详细内容

## [3.37] - 2026-04-18

### Changed

- CHANGELOG.md 表述统一：目录结构、3.1、5.6 均使用 "[Recommended] 复杂或长期维护的 Skill 必须包含" 表述
- Frontmatter 示例中 version 注释改为 "# 必需（语义化版本）"
- Background 章节精炼为一句话，避免与 Overview 重复
- SKILL.md 示例 description 简化为 "当需要审计文档质量时，执行系统性内容审计并生成改进建议"
- SKILL.md 示例补充 `platforms: [linux, macos, windows]` 字段
- CHANGELOG.md 示例日期调整为 2026-04-15（更合理）

## [3.36] - 2026-04-18

### Changed

- 目录结构 CHANGELOG.md 标注统一为 `[Recommended] 复杂或长期维护的 Skill 必须包含`
- Frontmatter 示例中 version 注释简化为"必需：语义化版本"
- 完整 Skill 示例 SKILL.md 增加 Best Practices、Examples 章节

### Added

- 新增 Background 章节，说明本协议解决的问题（零幻觉、不可执行、版本混乱、自改进闭环缺失）
- Overview 新增"协议版本说明"，明确本协议 version 与 Skill version 的区别
- metadata.hermes 示例补充 `difficulty: medium` 字段及说明
- SKILL.md 示例 description 完全遵循"当 [场景] 时，执行 [动作]"格式
- CHANGELOG.md 示例增加 Fixed 条目

## [3.35] - 2026-04-18

### Changed

- 目录边界表 SKILL.md 禁止列：补充"版本号"（原来只有"变更记录、详细历史"）
- 章节结构调整：version 字段意义从原第 6 章移至 2.4 节
- Overview 适用范围补充："适用于 Hermes 自改进生成的 Skill 的规范化治理"

### Added

- 新增 2.5 节"与 Hermes 自学习集成"，说明 Hermes 自改进生成的 Skill 验证流程
- 完整 Skill 示例增强：
  - SKILL.md 示例包含完整章节（When to Use、Overview、Verification）
  - description 采用"当 [场景] 时，执行 [动作]"格式
  - CHANGELOG.md 示例增加 Changed 条目
- CHANGELOG.md 示例增加 v1.1.0 版本记录

### Removed

- 移除原第 6 章（version 字段意义），已整合至 2.4 节

## [3.34] - 2026-04-18

### Changed

- `version` 字段从"强烈推荐"改为"**必需**"，与规则描述一致
- Frontmatter 示例移除 `difficulty: medium`（保持简洁）
- 目录边界表表述优化："其他非版本内容" → "非版本相关内容"
- Progressive Disclosure 表格使用 "Level 0/1/2" 格式
- Context Hygiene 检查项更新为"正文无版本号和变更记录"
- 新增第 7 章"完整 Skill 示例"（目录结构 + SKILL.md 示例 + CHANGELOG.md 示例）

### Removed

- 移除 `difficulty: medium` 字段

## [3.33] - 2026-04-18

### Changed

- Frontmatter 恢复完整的 `metadata.hermes` 子块（tags、category、requires_toolsets、fallback_for_toolsets、related_skills、difficulty），便于 Hermes 条件激活
- Frontmatter 恢复 `platforms` 字段（可选）
- `CHANGELOG.md` 从 **Required** 改为 **Recommended**（复杂或长期维护的 Skill 必须包含）
- `Context Hygiene` 检查项明确：**SKILL.md 正文禁止版本号和变更历史**
- 协议 Overview 添加**适用范围**说明
- 章节结构调整：version 字段意义移至第 6 章，移除第 7 章相关规范链接（保持通用性）

### Removed

- 移除"完整 Skill 示例"章节（保持规范简洁）

## [3.32] - 2026-04-18

### Changed

- SKILL.md Frontmatter **必须包含** `version` 字段
- SKILL.md 正文**禁止**包含变更记录
- 所有版本变更必须记录在 Skill 根目录的 `CHANGELOG.md` 中
- `CHANGELOG.md` 是每个 Skill 的**必需**文件
- 新增第 3 章 `CHANGELOG.md 格式`，定义标准结构
- 更新目录结构，将 `CHANGELOG.md` 添加为必需文件
- 更新目录边界表格，明确 `SKILL.md` 禁止内容
- 更新 `Context Hygiene` 检查项
- 新增 `5.6 版本管理` 最佳实践
- 移除 Hermes 特有的 `metadata.hermes` 结构，增强通用性
- 移除 `platforms` 等非通用字段
- 将示例中的 `Hermes Agent` 改为通用 `作者名称`
- 移除 "LNS" 特定引用，改为通用原则描述

### Added

- 新增第 2.4 章节 `version 字段意义`，详细说明五大作用：
  1. 版本标识与显示
  2. 自改进（Self-Improvement）闭环中的版本控制
  3. 兼容性与条件加载支持
  4. Progressive Disclosure（渐进式披露）中的辅助作用
  5. 与其他系统/社区的互操作性

## [3.31] - 2026-04-18

### Changed

- 优化 `metadata.hermes` 兼容性，添加 `fallback_for_toolsets`
- 增强 `description` 格式说明，采用"当 [场景] 时，执行 [动作]"格式
- 澄清 `Context Hygiene` 原则为"最小化叙述性内容"

## [3.30] - 2026-04-18

### Added

- 对齐 Hermes 2026 规范
- 添加 Progressive Disclosure（渐进式披露）机制
- 添加 `metadata` 扩展字段
- 重构正文结构，采用 When to Use / Overview / Step-by-Step / Best Practices / Examples / Verification

### Removed

- 删除冗余的 `metadata` 块（version、author 重复）
- 删除"适用场景"等叙述性内容
- 删除原"第 5 章数据存储规范"（过于严格）

## [3.24] - 2026-02-15

### Changed

- 轻量化重构，删除冗余叙述
- 保留 skill-creator 必需规范

## [3.23] - 2026-02-12

### Added

- 引入 CBS-大模型输出质量审计标准

## [3.22] - 2026-02-11

### Added

- Context Hygiene 原则
- 4 种 Skill Patterns（Workflow / Task-Based / Reference）

# Changelog

All notable changes to this project are documented in this file.
The format is based on [Keep a Changelog](https://keepachangelog.com/).

## 目录

- [3.0.1](#301---2026-05-29)
- [3.0.0](#300---2026-05-28)
- [2.2.0](#220---2026-05-26)
- [2.1.0](#210---2026-02-12)
- [2.0.0](#200---2026-02-12)

---

## [3.0.1] - 2026-05-29

### Fixed
- 统一 Python 版本要求为 >= 3.14，覆盖 CI 模板、Python Skill、脚本说明与相关规范。
- 清理已作废的旧协作体系概念说明、目录假设与旧入口引用，改为当前项目标准目录与 AGENTS.md 约束。
- 修复全局链接检查与全局审计脚本中的旧目录强依赖，保留标准空目录结构。
- 修复合规检查器对标准文件名的误报，并扩展标准目录检查范围。
- 清除 UTF-8 BOM 编码问题，确保文本文件保持 UTF-8 without BOM。

### Changed
- 知识注入与合规检查说明对齐当前 `knowledge/` 检索机制。
- CI 编码检查修正为检测 BOM 文件，而非反向误判。

---

## [3.0.0] - 2026-05-28

### Changed
- **AGENTS.md 升级为唯一宪法**：CONSTITUTION.md 内容合并入 AGENTS.md，删除原文件，全工程引用清理
- **wl-skl-git 持续进化至 v1.4.0**：全流程脚本化、硬编码清除、自我合规约束
- **gaga SOUL.md 全面修复**：Profile+Context合并、Verification新增、Skills表格化
- **C++ 编码标准体系重构**：4 个 audit 删除、4 个重命名、2 个新增
- **doc-ssrd-* → wl-doc-***：14 个 SSRD 文档技能重命名，补齐核心章节
- **全量废弃清理**：删除 9 个废弃或空壳 Skill，绑定僵尸脚本，修复断裂引用
- **全工程 SKILL 规范性审计**：闭环迭代至 100 分

### Fixed
- 15 个 SKILL.md/SOUL.md 顶层 version 移至 metadata.version
- 7 处 project-compliance-checker 断裂引用修复
- 6 处 CRITICAL 大写标题改为 Constraints（解释 why）
- 5 个 SKILL 错误 When to Use 内容修复（批量替换残留）
- 全工程空目录清理、规范命名对齐

### Removed
- CONSTITUTION.md：内容合并入 AGENTS.md
- 9 个废弃 SKILL：code-learning-doc、cpp-development、cpp-universal-coding-standard 等
- 9 个二级目录 README.md：职责归并至 project_rules.md §2.6

---

## [2.2.0] - 2026-05-26

### Changed

- **Skill 命名统一**：28 个 `pg-skl-*` 目录全部重命名为 `wl-skl-*`，89 个引用文件同步更新
- **全工程绝对路径清理**：36 处绝对路径引用改为相对路径或占位符（旧命名空间前缀、solo-park 路径、Kararo-2025 外部路径、用户桌面路径）
- **Agent 命名统一**：pg-agt-gaga → wl-agt-gaga, prompt-manager-agent → wl-agt-prompt-manager, task-manager → wl-agt-task-manager, 通信协议标准与流媒体标准规范专家 → wl-agt-communication-protocol-expert
- **中文目录 kebab-case 化**：13 个 doc-ssrd-* 中文目录 + 1 个 Agent 中文目录全部重命名为英语 kebab-case
- **全工程断裂引用修复**：30+ 处断裂引用修复（CBS-Agent.md/CBS-Agent-Skill.md 不存在、旧规则目录不存在、旧标准目录缺位、.qoder 旧平台路径等）
- **AGENTS.md/CONSTITUTION.md 分工明确**：增加交叉引用和角色定位声明，消除 LLM 对"两宪并立"的困惑
- **冗余与不一致修复**：project_rules.md 优先级编号修正、重复词修复、附录去重、AGENTS.md 节号引用修正、tools/README.md 旧项目名清理
- **LLM 友好性优化**：knowledge/README.md/templates/README.md 示例引用更新为实际文件、空目录补充 README、全局审计脚本补充 specs 目录检查
- **全工程名称统一**：旧命名空间与 PANGGOU 残留全部替换为 本工程；panggou-lint.yml → project-lint.yml

---

## [2.1.0] - 2026-02-12

### Added

- **2.5 版本号规范**：定义文档版本和包版本格式
- **2.6 依赖管理**：requirements.txt 标准格式
- **2.7 敏感信息处理**：API Key、密码、Token 环境变量规范

### Changed

- 统一 Python 版本号格式：`>= 3.14` → `>= 3.14.0`
- pgvector 版本标注 `(SQL-only)`
- 禁止项格式统一为斜杠分隔
- 4.2 自描述原则章节表格化

### Fixed

- STANDARDS.md 版本号修正

---

## [2.0.0] - 2026-02-12

### Added

- **1.5 脚本与文档分离**：定义脚本与文档关系标准
- **2.4 代码质量**：推荐工具和代码风格规范
- **3.3 目录边界**：明确各目录允许和禁止内容
- **5.3 Skill/Agent 检查**：合规检查清单

### Changed

- 整合 STANDARDS.md：删除不通用内容、精简冗余
- 重构章节结构：7个核心章节便于大模型理解
- 统一命名规范和文件格式标准

### Removed

- Git 详细规范（分支、提交信息格式）
- Docker 容器化详细配置
- PostgreSQL 详细安装配置
- 开发环境详细配置（OS、Shell、IDE）

# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [2.0.0] - 2026-05-26

### Changed

- **SKILL.md 全面重写**：Frontmatter 对齐 agentskills.io 规范（version 移入 metadata.version，移除 platforms，新增 license/compatibility/allowed-tools/metadata.tags）
- **Step-by-Step 重写**：按 create/audit/fix/CI 四场景分别编写具体步骤，动词开头
- **Script Reference 充实**：补充参数表、调用示例、输出格式描述
- **Verification 量化**：替换笼统描述为具体可量化的验收标准
- **Constraints 补全**：新增闭环强制、SSOT、脚本纯调度、内容归属约束
- **specs.md 重构**：修复编号重复（两个§4.2/§4.3）、解决 scripts/ 目录矛盾、统一旧名引用
- **specs-audit.md 升级**：从 25 行脚本审计思路升级为 LLM 审计评分体系（6 大类 100 分）
- **脚本重构**：audit_agent.py 从 417 行审计判断脚本精简为纯调度扫描脚本；fix_agent.py 精简为文件操作脚本
- **删除冗余文件**：config_loader.py（硬编码虚假承诺）、expert_analyzer.py（审计逻辑移至 LLM）、requirements.txt（全部标准库）、script-reference.md（空内容）、specs-closure-checklist.md（归入 specs-audit.md）、test_agent-creator.py（连字符文件名）
- **测试重写**：test_agent_creator.py 改为 assertion 风格，新增 specs.md 编号重复检测

### Removed

- scripts/config_loader.py
- scripts/expert_analyzer.py
- requirements.txt
- references/script-reference.md
- references/specs-closure-checklist.md
- tests/test_agent-creator.py

## [1.0.0] - 2026-04-29

### Added

- 初始版本发布
- 支持 Agent 全生命周期管理
- 强制记忆管理集成

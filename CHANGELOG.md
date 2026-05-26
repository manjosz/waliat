# CHANGELOG

**本项目变更日志**

## 目录

- [v2.2.0](#v220---2026-05-26)
- [v2.1.0](#v210---2026-02-12)
- [v2.0.0](#v200---2026-02-12)

---

## v2.2.0 - 2026-05-26

### 优化

- **Skill 命名统一**：28 个 `pg-skl-*` 目录全部重命名为 `wl-skl-*`，89 个引用文件同步更新
- **全工程绝对路径清理**：36 处绝对路径引用改为相对路径或占位符（旧命名空间前缀、solo-park 路径、Kararo-2025 外部路径、用户桌面路径）
- **Agent 命名统一**：pg-agt-gaga → wl-agt-gaga, prompt-manager-agent → wl-agt-prompt-manager, task-manager → wl-agt-task-manager, 通信协议标准与流媒体标准规范专家 → wl-agt-communication-protocol-expert
- **中文目录 kebab-case 化**：13 个 doc-ssrd-* 中文目录 + 1 个 Agent 中文目录全部重命名为英语 kebab-case
- **全工程断裂引用修复**：30+ 处断裂引用修复（CBS-Agent.md/CBS-Agent-Skill.md 不存在、rules/baselines/ 不存在、standards/ 文件缺位、.qoder 旧平台路径等）
- **AGENTS.md/CONSTITUTION.md 分工明确**：增加交叉引用和角色定位声明，消除 LLM 对"两宪并立"的困惑
- **冗余与不一致修复**：project_rules.md 优先级编号修正、重复词修复、附录去重、AGENTS.md 节号引用修正、tools/README.md 旧项目名清理
- **LLM 友好性优化**：knowledge/README.md/templates/README.md 示例引用更新为实际文件、空目录补充 README、scripts/lint_lns_global.py 补充 specs/standards 目录检查
- **全工程名称统一**：.walilns（2文件）、wali-lns（24文件/71处）、PANGGOU（99文件/253处）全部替换为 本工程；panggou-lint.yml → project-lint.yml

---

## v2.1.0 - 2026-02-12

### 新增

- **2.5 版本号规范**：定义文档版本和包版本格式
- **2.6 依赖管理**：requirements.txt 标准格式
- **2.7 敏感信息处理**：API Key、密码、Token 环境变量规范

### 优化

- 统一 Python 版本号格式：`>= 3.14` → `>= 3.14.0`
- pgvector 版本标注 `(SQL-only)`
- 禁止项格式统一为斜杠分隔
- 4.2 自描述原则章节表格化

### 修复

- STANDARDS.md 版本号修正

---

## v2.0.0 - 2026-02-12

### 新增

- **1.5 脚本与文档分离**：定义脚本与文档关系标准
- **2.4 代码质量**：推荐工具和代码风格规范
- **3.3 目录边界**：明确各目录允许和禁止内容
- **5.3 Skill/Agent 检查**：合规检查清单

### 优化

- 整合 STANDARDS.md：删除不通用内容、精简冗余
- 重构章节结构：7个核心章节便于大模型理解
- 统一命名规范和文件格式标准

### 删除

- Git 详细规范（分支、提交信息格式）
- Docker 容器化详细配置
- PostgreSQL 详细安装配置
- 开发环境详细配置（OS、Shell、IDE）

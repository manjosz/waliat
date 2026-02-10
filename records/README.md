# 运行记录 (Records)

## 1. 为什么要用这个
Records 是 LNS 体系的“黑匣子”。它记录了所有的对话、决策过程和审计结果，是追溯问题、优化系统和合规审计的依据。

## 2. 产生这个的历史背景
AI 系统具有不可解释性和随机性。为了让 AI 的行为可追溯、可负责，必须建立完整的日志记录机制。

## 3. 解决了什么问题
-   **可追溯性**: 发生事故时，可以回放 Chat Session 定位原因。
-   **持续改进**: 分析历史记录，发现 Prompt 的缺陷并优化。
-   **合规审计**: 留存证据，满足企业或法规的合规要求。

## 4. 怎么使用
1.  **自动记录**: 系统自动将 Chat Session 归档到 `chat/` 目录。
2.  **审计**: 定期运行审计脚本，生成报告存入 `audit/` 目录。
3.  **分析**: 使用分析工具挖掘日志中的价值。

## 5. 使用相关示例
-   `records/chat/2026-02/20260210-01-python-migration/`: 某次 Python 迁移任务的完整对话记录。
-   `records/audit/2026-Q1-compliance-report.md`: 2026年第一季度合规审计报告。

## 6. 标准与约束 (Standards & Constraints)

### 6.1 核心原则
1.  **不可篡改 (Immutability)**: 历史记录原则上是 **只读 (Read-Only)** 的。一旦生成，禁止人为修改内容（WORM - Write Once Read Many）。
2.  **自动化 (Automation)**: 日志必须由系统自动生成或追加，严禁依赖人工手动记录。
3.  **完整性 (Integrity)**: 必须记录完整的上下文，而不仅仅是结果。

### 6.2 目录结构规范
-   `chat/`: 存放所有 Chat Session 的原始记录、索引文件。
-   `audit/`: 存放生成的合规性审查报告、统计报表。

### 6.3 存储格式
-   **Chat Logs**: 推荐使用 JSONL (Line-delimited JSON) 或 Markdown。
-   **Audit Reports**: 使用 Markdown。

### 6.4 隐私与安全
-   严禁明文记录敏感信息（如密码、API Key）。必须在写入前进行脱敏处理。

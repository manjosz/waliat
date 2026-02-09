# Chat Records 规范与使用说明

## 范围与目标
- 记录与大模型的全部聊天内容（人读视图 + 机器可读日志）
- 保证证据链清晰（原始记录只读，修订增量）
- 便于检索、统计与治理（索引、脱敏、保留周期）

## 目录结构
- YYYY-MM（在 chat 根下按月份分桶）
  - <YYYYMMDD>-<id>-<topic>/
    - index.md
    - index.jsonl
    - manifest.json
    - m<message-id>_*
  - 可选：daily_YYYY-MM-DD.jsonl（仅机读；需要按日统计时创建）
- index
  - sessions.index.json         会话级元数据快照与定位（必选）
  - 可选：days.index.json       每日统计（启用 daily.jsonl 时）
  - 可选：tags.index.json / participants.index.json / references.index.json / attachments.index.json（按需生成）
- policies
  - retention.md                保留与脱敏策略
- templates
  - session.md                  Markdown 日文件模板
  - message.jsonl               JSONL 消息字段示例
- revisions/<session-id>/
  - v001.diff.md                会话修订与补充说明（不改原始记录）

## 命名规范
- 日文件（可选，仅机读）：
  - daily_YYYY-MM-DD.jsonl
- 会话锚点（Markdown 二级标题）：
  - ## session-<id> <topic>
  - id 使用递增或 UUID；topic 为短横线短语（如 output-dirs）
- 会话目录（<YYYYMMDD>-<id>-<topic>）：
  - 目录名示例：20260209-0001-chat-standards（日期前缀+短横线主题）
  - 保证 id 唯一；topic 简短（不含空格，使用短横线）
- 会话附件（与 index.* 同级存放）：
  - 命名：m<message-id>_<type>_<slug>.<ext>
  - 示例：m12_image_pipeline-diagram.png
  - 说明：会话隔离目录内，无需日期或会话前缀；保留 message-id 便于反向映射
  - slug ≤ 40 字符；总文件名 ≤ 255 字符

## Markdown（日文件）规范
- 前置块（YAML，最少字段）：
  - date, timezone, count, tags, summary, confidentiality, retention
- 正文结构：
  - TOC（目录）：列出当天各会话锚点
  - 每会话分节：时间戳 + 角色 + 内容；可含代码块与代码引用链接（file:///绝对路径#Lx-Ly）
- 示例：
  ```
  ---
  date: 2026-02-09
  timezone: UTC+8
  count: 7
  tags: ["cmake","output-dirs"]
  summary: 输出目录规范与工程隔离
  confidentiality: internal
  retention: standard-2y
  ---
  # 目录
  - [session-0007 output-dirs](#session-0007-output-dirs)

  ## session-0007 output-dirs
  2026-02-09 09:35:04+08 [user]
  …内容…
  ```

## JSONL（会话/日文件）规范
- 一行一条消息（UTF-8 文本行）
- 必填：message_id, session_id, timestamp, role, content
- 可选：tags[], references[]（type, uri, line_range）, tools_used[], model, latency_ms
- 示例：
  ```
  {"message_id":"m1","session_id":"session-0007","timestamp":"2026-02-09T09:35:04+08:00","role":"user","content":"把输出目录改为…","tags":["cmake","output-dirs"],"references":[],"tools_used":[]}
  {"message_id":"m2","session_id":"session-0007","timestamp":"2026-02-09T09:36:40+08:00","role":"assistant","content":"建议 out/<arch>-<compiler>/<config>/{bin,lib}…","tags":["cmake","msvc"],"references":[{"type":"file","uri":"file:///e:/solo-park/CMakeLists.txt","line_range":"L18-L31"}],"tools_used":["cmake"],"model":"gpt-5-medium"}
  ```

## 受控词汇与标签
- 主题：architecture、build、deployment、feature、bugfix、infra、ops、security、docs
- 模块：cmake、out-structure、libwaliomf、waliomg …
- 决策状态：exploration、proposal、decision、postmortem
- 行动性：info、todo、blocker、risk
- 保密级别：public、internal、confidential
- 说明：受控词表维护于 policies；允许自由标签，但索引层会做同义词合并。

## 索引文件说明
- sessions.index.json（会话级）
  - id、topic、participants、tags、confidentiality、retention、day_file、anchor 或 line_range、attachments_path[]
- days.index.json（每日）
  - date、count、tags_summary[]、files{md,jsonl}、size_bytes、parts[]
- tags.index.json / participants.index.json
  - tag/participant → session_id 列表
- references.index.json
  - uri（file:///… 或 https://…）→ session_id 列表
- attachments.index.json
  - attachment_path → {session_id, message_id, date}

## 附件与复合文件
- 会话内聚：所有与某次会话相关的附件与复合文件均与 index.* 同级存放，形成可移植“会话网页包”
- 复合文件：可生成 bundle（如 zip/pdf），命名示例：bundle_output-dirs.zip
- 大文件策略：> 50MB 建议 Git LFS 或外部对象存储；manifest.json 与索引中保留外部 URI
- 目录规模：单会话文件数量通常有限；无需全局滚动。若单会话附件异常多，可按 message-id 建子目录（如 m12/）
- 路径约束：所有资产路径必须为相对路径（相对于会话目录）；仅允许 http/https 等外部资源使用完整 URL；禁止使用 file:/// 绝对本地路径登记资产

## 路径与脚本约束（标准）
- 资产路径：manifest.assets、index.md 引用、JSONL 内部引用均必须为相对路径（相对于会话目录）
- 外部资源：仅允许 http/https 完整 URL
- 禁止：file:// URI、本地绝对盘符路径（C:\…）、UNC 路径（\\server\…）、根路径（/…）
- 脚本路径：所有工具以脚本所在目录为根（$PSScriptRoot 的上一级），不得硬编码绝对路径
- 索引与清单：构建的索引与 manifest 内的路径字段只写相对路径；保留外部 URL 原样
- 引用字段：JSONL 的 references[].uri 对于本地文件必须使用相对路径；外部链接使用 http/https

## 会话包规范（标准）
- 目录结构：
  - session-<id>-<topic>/
    - index.md：人读视图（含 YAML 前置块与 TOC）
    - index.jsonl：机器读日志（逐条消息）
    - manifest.json：元数据清单（id、时间范围、参与人、tags、confidentiality、retention、assets 列表、外部 URI）
-    - m<message-id>_*：本会话的全部附件与复合文件（同级存放）
- 引用方式：
  - index.md 内引用使用相对路径（./m12_image_pipeline-diagram.png 等）
  - 可选：在 daily_YYYY-MM-DD.jsonl 中保留同条消息（便于按日统计）
- 索引与反向映射：
  - sessions.index.json 记录会话目录路径与 manifest.json 位置，并可记录日文件锚点/行号
  - attachments.index.json 可由各会话 manifest 聚合生成，支持附件 → 会话/消息反向索引

## 保密与保留
- confidentiality：public / internal / confidential
- retention 建议：
  - confidential ≤ 1 年（到期归档或删除）
  - internal 2 年（到期冷归档）
  - public 长期（可定期压缩）
- 脱敏：自动替换密钥/账号/个人信息为占位符 [REDACTED:*]；二进制附件记录脱敏说明

## 原始记录与修订
- 原始记录（Markdown/JSONL）只读，任何更正或总结写入 revisions/<session-id>/v001.diff.md
- 知识沉淀建议写入 wali-lns/knowledge，并在“参考资料”中链接到 chat_records 的会话锚点

## 工作流（脚本/手动）
- New-Session：创建 <YYYYMMDD>-<id>-<topic>/，生成 index.md、index.jsonl、manifest.json，并将附件与复合文件与 index.* 同级存放
- Append-Message：在 index.jsonl 追加消息，同时在 index.md 同步追加；可选写入 daily_YYYY-MM-DD.jsonl
- Refresh-Index：刷新 sessions.index.json；其他索引按需生成
- 可选：月度概览 monthly_YYYY-MM.md（仅目录与链接）

## 代码引用规范
- 使用标准 Markdown 链接，文本用文件或函数名，目标为 file:///绝对路径（可带 #Lx-Ly）
- 示例： [CMakeLists.txt:L18-L31](file:///e:/solo-park/CMakeLists.txt#L18-L31)

## 初始化（PowerShell 示例）
```
$root = "E:\solo-park\third-party-lns\wali-lns\records\chat"
New-Item -ItemType Directory -Force "$root\index"
New-Item -ItemType Directory -Force "$root\policies"
New-Item -ItemType Directory -Force "$root\templates"
New-Item -ItemType Directory -Force "$root\tools"
# 创建当月目录
$ym = (Get-Date).ToString("yyyy-MM")
New-Item -ItemType Directory -Force "$root\$ym" | Out-Null
# 可选：创建当日机读文件
#$day = (Get-Date).ToString("yyyy-MM-dd")
#New-Item -ItemType File -Force "$root\$ym\daily_$day.jsonl" | Out-Null
# 创建示例会话包（无前缀）
$sdir = (Get-Date).ToString("yyyyMMdd") + "-0001-chat-standards"
New-Item -ItemType Directory -Force "$root\$ym\$sdir" | Out-Null
New-Item -ItemType File -Force "$root\$ym\$sdir\index.md" | Out-Null
New-Item -ItemType File -Force "$root\$ym\$sdir\index.jsonl" | Out-Null
New-Item -ItemType File -Force "$root\$ym\$sdir\manifest.json" | Out-Null
New-Item -ItemType File -Force "$root\$ym\$sdir\m12_image_pipeline-diagram.png" | Out-Null
```

## 工具
- tools/chat-logger.ps1：创建会话并追加消息，支持锁与脱敏
- tools/build-sessions-index.ps1：聚合生成 index/sessions.index.json
- tools/lint-chat.ps1：校验目录命名、manifest 与 JSONL 行
- tools/search-chat.ps1：检索工具，支持按 Query 或 Tag 搜索并打开会话
- tools/audit-retention.ps1：生命周期审查工具，检查并清理过期会话
- 资产登记辅助：使用 Add-SessionAsset 将本地绝对路径复制到会话目录并以相对路径登记；外部 URL 直接登记为 URL
- 高层 API：Add-MessageWithAssets 一次性追加消息并登记资产，默认把资产作为引用写入 JSONL（本地资产写相对路径，外部写 URL）

## 用法示例
```
$sess = Start-ChatSession -id "0002" -topic "output-dirs"
Add-MessageWithAssets -sessDir $sess -role "user" -content "请查看示意图" `
  -assetPathsOrUrls @("E:\images\diagram.png","https://example.com/spec.pdf") `
  -extraTags @("cmake","proposal") -model "gpt-5-medium"
Close-ChatSession -sessDir $sess
```

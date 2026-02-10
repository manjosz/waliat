---
name: session-20260209-01
description: Chat Session Record for chat-standards
id: 20260209-01
date: 2026-02-09
timezone: UTC+8
participants: ["user", "assistant"]
topic: chat-standards
tags: ["records", "chat", "session-bundle", "readme"]
summary: 设计并更新 records/chat 规范，按会话单目录存放全部资产
confidentiality: internal
retention: standard-2y
---

# 目录
- [m1 提议建立聊天记录规范](#m1-提议建立聊天记录规范)
- [m2 建议采用 records/chat 结构](#m2-建议采用-recordschat-结构)
- [m3 会话独立包与同级资产](#m3-会话独立包与同级资产)

## m1 提议建立聊天记录规范
2026-02-09 10:30:00+08 [user]
希望在项目内建立聊天记录目录与规范，清晰描述规则和标准，便于日后检索与复盘。

## m2 建议采用 records/chat 结构
2026-02-09 10:38:00+08 [assistant]
建议将聊天记录放在 records/chat 下，目录按 sessions/YYYY-MM 分桶；每次会话使用 session-<id>-<topic> 独立目录，包含 index.md、index.jsonl、manifest.json，并将所有相关资产与索引文件同级存放，形成类似“网页包”的可移植结构。

## m3 会话独立包与同级资产
2026-02-09 10:46:00+08 [assistant]
已将规范更新为“单会话单目录，所有附件与复合文件与 index.* 同级存放”，index.md 内使用相对路径引用附件，索引通过 manifest.json 聚合生成 attachments.index.json。该结构便于拷贝分享与长期归档。

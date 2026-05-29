---
name: retention
description: Auto-generated description for retention.md
license: Apache-2.0
compatibility: waliat-codex
metadata:
  version: 1.0
  author: waliat-codex Auto-Fixer
---

# 保留与脱敏最小规则

- confidentiality：public | internal | confidential
- retention：
  - confidential ≤ 1 年
  - internal 2 年
  - public 长期
- 脱敏：
  - 密钥/令牌/账号统一替换为 [REDACTED:*]
  - 二进制附件在 manifest 标注脱敏说明

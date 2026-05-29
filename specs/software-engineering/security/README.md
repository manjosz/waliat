---
name: 安全
description: 本工程体系安全标准与规范
license: Apache-2.0
compatibility: waliat-codex current standard
metadata:
  version: 1.0
  author: Project Architect
  status: Active
---

# 安全 (Security)

## 1. 核心目的 (Purpose)
安全是软件产品的生命线。在 本工程体系中，必须将安全左移（Shift Left），在设计和编码阶段就消除常见的安全隐患，而不是依赖后期的渗透测试。

## 2. 解决的核心问题 (Problem Solved)
-   **漏洞预防**: 建立标准化的编码防御机制。
-   **合规性**: 满足数据安全法等法规要求。
-   **意识提升**: 将安全思维植入开发流程。

### 1.1 历史背景 (Background)
早期项目缺乏统一的安全标准，开发人员依赖个人经验，导致 SQL 注入、XSS 等低级漏洞频发，且敏感数据泄露风险极高。

## 3. 适用场景 (When to Use)
1.  **查阅**: 在设计阶段查阅本目录下的安全 checklist。
2.  **编码**: 遵循各语言规范中的安全章节。
3.  **审计**: 使用 `rules/automation` 下的安全扫描工具进行检查。

## 5. 使用相关示例
-   **输入验证**: 所有外部输入必须经过 Sanitization。
-   **加密存储**: 密码必须加盐哈希存储 (e.g., Argon2)，禁止明文。
-   **最小权限**: 数据库连接仅授予必要的 CRUD 权限。

## 6. 标准与约束
-   **零信任**: 默认不信任任何内外部网络请求。
-   **OWASP Top 10**: 必须针对 OWASP Top 10 漏洞进行防御。
-   **数据脱敏**: 日志中严禁打印 PII (个人敏感信息)。

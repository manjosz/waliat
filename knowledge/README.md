---
name: knowledge
description: 领域知识库
license: Apache-2.0
compatibility: LNS v3.0+
metadata:
  version: 1.0
  author: LNS Architect
---

# 领域知识 (Knowledge)

## 1. 为什么要用这个
Knowledge 是 Agent 的“长期记忆”和“图书馆”。它提供特定领域的上下文信息 (RAG)，弥补 LLM 训练数据的滞后性和通用性不足。

## 2. 产生这个的历史背景
LLM 存在知识幻觉和知识截止日期。为了让 Agent 懂业务、懂特定技术栈、懂私有协议，必须外挂高质量的知识库。

## 3. 解决了什么问题
-   **幻觉**: 提供事实依据，减少模型胡编乱造。
-   **上下文缺失**: 补充 Agent 不知道的私有业务逻辑和历史背景。
-   **Token 节约**: 通过检索相关片段而非全部 context，节省 Context Window。

## 4. 怎么使用
1.  **沉淀**: 将高质量文档、协议、规范放入本目录。
2.  **索引**: (可选) 运行脚本生成向量索引。
3.  **检索**: Agent 在需要时通过关键词或语义检索相关知识。

## 5. 使用相关示例
-   `knowledge/HTTP协议详解.md`: 供网络开发 Agent 参考。
-   `knowledge/公司财务报销制度.pdf`: 供行政 Agent 参考。
-   `knowledge/legacy-system-api-docs/`: 遗留系统接口文档。

## 6. 标准与约束
-   **真实性**: 知识内容必须真实可靠，标明来源。
-   **命名**: 允许保留原始文件名（中文/空格），建议新文件使用 Kebab-case。
-   **格式**: Markdown 为主，支持 PDF/TXT 等纯文本格式。

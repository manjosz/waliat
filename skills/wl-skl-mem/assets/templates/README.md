# 模板文件目录

## 目录功能

`assets/templates/` 目录用于存放记忆体架构的 JSON Schema 模板文件，定义了三种记忆体的数据结构规范。

## 文件说明

### context.schema.json

**功能**：定义当前上下文 (context) 数据的 JSON Schema 模式。

**内容概述**：
- 当前任务描述
- 相关 Agent 信息
- 项目上下文
- 会话历史摘要

**用途**：
- 验证 context 数据结构是否符合规范
- 为新 context 文件提供模板

### long-term.schema.json

**功能**：定义长期记忆 (long-term) 数据的 JSON Schema 模式。

**内容概述**：
- Agent 身份和角色定义
- 战略愿景声明
- 关键决策记录
- 经验教训总结

**用途**：
- 验证 long-term 数据结构是否符合规范
- 为新 long-term 文件提供模板

### short-term.schema.json

**功能**：定义短期会话记忆 (short-term) 数据的 JSON Schema 模式。

**内容概述**：
- 本次会话笔记
- 待处理事项
- 临时信息
- 会话元数据

**用途**：
- 验证 short-term 数据结构是否符合规范
- 为新 short-term 文件提供模板

## 目录结构

```
assets/templates/
├── README.md                 # 模板目录说明
├── context.schema.json       # 当前上下文数据结构模式
├── long-term.schema.json     # 长期记忆数据结构模式
└── short-term.schema.json   # 短期会话记忆数据结构模式
```

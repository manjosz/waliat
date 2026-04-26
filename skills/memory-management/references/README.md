# references 目录

## 目录功能

references 目录用于存放记忆管理技能的参考资料和详细规范文档，提供技能使用的技术支持和标准定义。

## 文件说明

### memory-architecture.md
- **功能**：详细描述记忆体架构设计，包括三层记忆结构、目录组织和数据流转
- **用途**：作为记忆体架构的权威参考文档，指导记忆系统的设计和实现

### memory-schema.json
- **功能**：定义记忆体数据结构的 JSON Schema
- **用途**：用于验证记忆文件的格式正确性，确保数据结构的一致性

### memory-best-practices.md
- **功能**：提供记忆管理的最佳实践和建议
- **用途**：指导用户如何高效使用和维护记忆系统

### experience-record-standard.md
- **功能**：定义经验记录的标准规范和约束边界
- **用途**：指导 Agent 执行任务时的经验记录格式，确保错误追踪和经验沉淀的标准化

## 目录结构

```
references/
├── README.md                      # 本目录说明文件
├── memory-architecture.md         # 记忆体架构设计文档
├── memory-schema.json             # 记忆体数据结构 Schema
├── memory-best-practices.md       # 记忆管理最佳实践
└── experience-record-standard.md  # 经验记录标准规范
```
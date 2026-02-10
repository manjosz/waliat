# SoloPark 资产管理规则参考资料

## 目录结构规范详解

### 根目录命名规则
根目录必须使用英文命名，推荐使用 `SoloParkAssets` 或其他有意义的英文名词。这种设计考虑了以下因素：

1. **跨平台兼容性**：英文目录名在不同操作系统和工具链中具有更好的兼容性
2. **工具友好性**：多数开发工具对英文路径的支持更加完善
3. **国际化协作**：便于国际团队协作

### 分类目录命名规则
分类子目录必须使用中文命名，以提高可读性和易理解性。中文目录名应遵循以下原则：

1. **语义清晰**：目录名应准确反映其内容类型
2. **长度适中**：避免过长或过短的目录名
3. **术语统一**：同一项目中相同概念应使用相同术语

### 文档命名与内容规范
所有文档文件名和内容必须使用中文，确保团队成员能够无障碍理解和使用。

## 推荐目录结构

```
SoloParkAssets/
├── 产品需求文档/ (PRD Documents)
│   ├── 项目定义/ (Project Definitions)
│   ├── 市场调研/ (Market Research)
│   └── 用户故事/ (User Stories)
├── 架构设计文档/ (Architecture Design)
│   ├── 系统架构/ (System Architecture)
│   ├── 技术选型/ (Technology Selection)
│   └── 部署架构/ (Deployment Architecture)
├── 流程设计文档/ (Process Design)
│   ├── 业务流程/ (Business Processes)
│   ├── 工作流/ (Workflows)
│   └── 操作手册/ (Operation Manuals)
├── 类设计文档/ (Class Design)
│   ├── UML图/ (UML Diagrams)
│   ├── 接口定义/ (Interface Definitions)
│   └── 数据模型/ (Data Models)
├── 开发规范/ (Development Standards)
│   ├── 编码规范/ (Coding Standards)
│   ├── 测试规范/ (Testing Standards)
│   └── 部署规范/ (Deployment Standards)
├── 测试文档/ (Testing Documents)
│   ├── 测试计划/ (Test Plans)
│   ├── 测试用例/ (Test Cases)
│   └── 测试报告/ (Test Reports)
├── 项目管理/ (Project Management)
│   ├── 里程碑/ (Milestones)
│   ├── 会议纪要/ (Meeting Minutes)
│   └── 风险评估/ (Risk Assessments)
└── 其他资料/ (Other Resources)
    ├── 参考文献/ (References)
    ├── 培训材料/ (Training Materials)
    └── 相关法规/ (Regulations)
```

## 中文文档规范

### 命名约定
- 使用中文描述性名称，避免拼音或缩写
- 文件名应简洁明了，反映文档内容
- 使用连字符(-)或下划线(_)分隔多词文件名

### 内容规范
- 使用正式、准确的中文表达
- 避免口语化或不规范的表达
- 保持术语一致性
- 遵循中文写作规范和标点符号使用规则

## 转换现有结构的注意事项

当需要将现有的英文分类目录转换为中文时，需要注意以下几点：

1. **备份原始数据**：在执行任何重命名操作前，务必备份重要数据
2. **更新引用路径**：确保代码、文档和其他资源中的路径引用得到相应更新
3. **权限确认**：确认有足够的权限执行重命名操作
4. **工具选择**：推荐使用Python脚本而非PowerShell处理包含中文字符的路径，以避免编码问题
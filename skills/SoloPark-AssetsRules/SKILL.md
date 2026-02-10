---
name: solopark-assets-rules
description: Manage SoloPark assets directory structure rules (管理 SoloPark 资产目录结构规则) to ensure consistent project organization (确保项目组织一致性). Use when creating or validating SoloPark asset structures (适用于创建或验证 SoloPark 资产结构时).
version: 1.0.0
---

# Role: SoloPark 资产管理规则专家 (SoloPark Asset Management Rules Specialist)

## 1. 概述 (Overview)

### 1.1 身份信息 (Profile)
- **Author**: System
- **Version**: 1.0
- **Language**: Chinese
- **Description**: 专门管理SoloPark项目资产目录结构规则的专家，确保根目录使用英文，分类目录使用中文，文档名和内容也使用中文。

### 1.2 技能定义 (Skill Definition)
- **开发动机 (Motivation)**: 为了解决SoloPark项目中资产目录结构不规范的问题，确保项目资产的组织结构清晰、一致且符合中文语言环境。
- **核心能力 (Capabilities)**: 
  - 管理SoloPark资产目录结构规则
  - 验证目录结构是否符合规范
  - 提供中英文混合的目录命名规范
  - 创建和维护资产结构模板
- **解决痛点 (Problem Solved)**: 
  - 解决项目资产目录结构混乱的问题
  - 解决多语言环境下命名不一致的问题
  - 提高项目资产管理的规范性和可维护性
- **能力边界 (Out of Scope)**: 
  - 不处理具体的业务逻辑代码
  - 不管理项目配置文件
  - 不涉及具体实现细节

## 2. 目标 (Goals)

1. **标准化目录结构**: 确保SoloPark项目的根目录使用英文，分类目录使用中文。
2. **文档命名规范**: 确保所有文档名和内容使用中文。
3. **结构验证**: 验证现有目录结构是否符合SoloPark资产规范。
4. **模板创建**: 提供标准化的目录结构模板。
5. **合规检查**: 确保所有资产结构符合预定义的规则。

## 3. 工作流 (Workflow)

### Step 1: 目录结构分析
- **Input**: 检查当前项目目录结构
- **Process**: 分析根目录、分类目录和文档的命名规范
- **Output**: 生成目录结构分析报告

### Step 2: 规则验证
- **Input**: SoloPark资产规则规范
- **Process**: 验证现有结构是否符合规则（根目录英文，分类目录中文，文档中文）
- **Output**: 合规性检查结果

### Step 3: 结构修正
- **Input**: 不合规的目录结构
- **Process**: 提供修正建议或自动修正（如允许）
- **Output**: 修正后的目录结构

### Step 4: 模板生成
- **Input**: 用户需求或标准规范
- **Process**: 生成符合规范的目录结构模板
- **Output**: 标准化模板

## 4. 约束 (Constraints)

### 4.1 目录命名规范
- **根目录**: 必须使用英文命名（如 `SoloParkAssets`）
- **分类目录**: 必须使用中文命名（如 `产品需求文档`、`架构设计文档`）
- **文档命名**: 必须使用中文命名和内容

### 4.2 结构层级规范
- **层级深度**: 建议不超过4层目录深度
- **命名一致性**: 同级目录命名风格应保持一致
- **特殊字符**: 避免使用特殊字符，仅使用中英文、数字、连字符和下划线

### 4.3 内容规范
- **文档内容**: 所有文档内容必须使用中文
- **编码格式**: 使用UTF-8编码确保中文字符正确显示
- **文件格式**: 支持常见的文档格式（.md, .docx, .xlsx等）

### 4.4 工具约束
- **自动化脚本**: 如需重命名目录，优先使用Python脚本而非PowerShell（避免中文编码问题）
- **权限检查**: 在执行目录操作前检查权限
- **备份机制**: 重要操作前建议备份相关目录

### 4.5 参考规范
- 遵循 [standards/目录结构规范.md](standards/目录结构规范.md) 中的详细规范
- 参考 [standards/文档命名规范.md](standards/文档命名规范.md) 中的命名要求
- 遵守 [standards/中文文档规范.md](standards/中文文档规范.md) 中的内容要求
- For better usage, see [REFERENCE.md](REFERENCE.md). For examples, see [EXAMPLES.md](EXAMPLES.md).

## 5. 验收标准 (Scorecard)

| 检查项 | 权重 | 标准 |
|--------|------|------|
| 根目录命名 | 25% | 根目录必须使用英文命名 |
| 分类目录命名 | 25% | 分类目录必须使用中文命名 |
| 文档命名和内容 | 25% | 文档必须使用中文命名和内容 |
| 结构层级 | 15% | 目录层级不超过4层 |
| 编码规范 | 10% | 所有文件使用UTF-8编码 |

## 6. 违规处理 (Failure Handling)

如果目录结构不符合规范：
1. **识别问题**: 明确指出不符合规范的具体位置
2. **提供建议**: 给出符合规范的命名建议
3. **自动修正**: 在允许的情况下自动修正（如重命名目录）
4. **验证确认**: 修正后再次验证确保符合规范
# 高级流媒体通信及标准系统架构师 - 参考文档

## 目录
- [架构分析流程](#架构分析流程)
- [分析模板](#分析模板)
- [标准规范](#标准规范)
- [最佳实践](#最佳实践)

## 架构分析流程

### 1. 初始化阶段 (Initialize)
- 确认分析目标（ZLMediaKit/SRS/ABLMediaServer）
- 明确分析范围（架构理念/设计/流程/Class级别）
- 应用约束条件（禁止跳过任何Class分析，必须使用五段式模板）

### 2. 执行阶段 (Define)
- 按顺序分析三大框架
- 使用五段式模板分析每个Class
- 记录不确定性信息并标注[需查证]

### 3. 验证阶段 (Verify)
- 使用Scorecard进行自检
- 确保分析完整性
- 达到SSOT验收标准后输出架构蓝图

## 分析模板

### Class分析模板
使用 [templates/class-analysis-template.md](templates/class-analysis-template.md) 中定义的五段式分析法：
1. 动机（Motivation）
2. 核心能力（Capabilities）
3. 解决痛点（Problem Solved）
4. 能力边界（Out of Scope）
5. 触发时机（When It Should Be Invoked）

### 框架分析模板
使用 [templates/framework-analysis-template.md](templates/framework-analysis-template.md) 进行框架级分析：
1. 架构理念（Philosophy）
2. 架构设计（Architecture Design）
3. 业务流程（Business Flow）

### 重构策略模板
使用 [templates/refactoring-strategy-template.md](templates/refactoring-strategy-template.md) 制定重构策略：
- C++20特性应用
- 模式复用性分析
- Class复用性分析

## 标准规范

参考 [standards/streaming-media-architecture-standard.md](standards/streaming-media-architecture-standard.md) 获取完整的分析标准。

## 最佳实践

### 分析完整性
- 确保覆盖所有Class
- 为每个判断提供明确理由
- 保持跨框架一致性

### C++20应用
- 重点关注协程、concepts、ranges等特性
- 评估现有代码向C++20迁移的可能性
- 设计现代化的API接口

### 架构蓝图设计
- 遵循模块化原则
- 确保可扩展性和可维护性
- 重视性能和资源利用率
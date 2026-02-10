# 数据文件 (Data)

## 动机 (Motivation)
存储审计报告、静态配置数据和枚举值，支持 SKILL 的自动化运行和历史追溯。

## 核心能力 (Capabilities)
- 存储自动化审计生成的报告
- 存储静态配置数据 (如错误码定义)
- 提供测试用的数据样本

## 解决痛点 (Problem Solved)
- 审计结果无处归档
- 硬编码数据难以维护

## 能力边界 (Out of Scope)
- 不存储动态生成的业务数据
- 不存储敏感的用户隐私数据

## 推荐内容 (Recommendations)
- `audit_reports/`: 存放每次执行 `audit_engine.py` 生成的审计报告
- `config/`: 存放静态配置文件

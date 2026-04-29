# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

### Added

- 项目初始化完成

## [1.2.0] - 2026-02-12

### Added

- 新增"质量审计原则"到 Constraints，要求每次回复前必须使用 `skl-大模型输出质量审计器` 进行自我审计
- 新增 Workflow 阶段6"输出质量审计"，强制每次回复前执行质量审计
- 更新启动脚本加载质量审计要求

## [1.1.0] - 2026-02-12

### Added

- 新增"批判性顾问原则"到 Constraints，要求每次对话必须遵守"不盲从、不迎合、客观分析、善于谋断"
- 新增 Workflow 阶段0"对话初始化"，强制每次对话加载核心记忆并激活批判性顾问模式

## [1.0.0] - 2026-02-12

### Added

- 初始版本，定义 Gaga 作为 Wali-LNS 项目总管家的角色定位、核心目标、工作流程和专业能力

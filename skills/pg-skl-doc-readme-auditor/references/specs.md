# README Auditor Specification

**唯一真理源（SSOT）**：本文件是 pg-skl-doc-readme-auditor 技能的唯一规范来源。

***

## 1. 目的与原则

### 1.1 核心目标

- 审计 README.md 文件的完整性和规范性
- 创建符合标准格式的 README.md 文件
- 提供改进建议和最佳实践指导

### 1.2 核心原则

- 遵循标准 README 结构规范
- 确保文档质量和可读性
- 支持跨平台运行
- 30秒内可获取关键信息

***

## 2. 基本属性与位置（Fundamental Requirements，必须遵守）

### 2.1 文件名

- **必须**为 `README.md`（全大写，`.md` 后缀，大小写敏感）

### 2.2 位置

- **必须**位于项目根目录（repository top-level）
- **禁止**放在 `docs/`、`doc/` 等子目录

### 2.3 格式

- **必须**符合 GFM (GitHub Flavored Markdown) 规范
- **必须**为有效 Markdown 文件（无损坏链接）

### 2.4 编码

- **必须**使用 UTF-8 编码
- **禁止** UTF-8 with BOM

### 2.5 多语言支持

- 主文件 `README.md` 保留给英文
- 其他语言使用 BCP47 标签命名（如 `README.zh-CN.md`、`README.ja.md`）
- 在主 README 顶部添加语言切换链接（如 `[中文](./README.zh-CN.md)`）

***

## 3. 核心内容结构（Core Structure，推荐严格遵循以下顺序）

### 3.1 项目标题与徽章（Title & Badges）

| 检查项  | 分值 | 说明                                           |
| ---- | -- | -------------------------------------------- |
| 一级标题 | 5  | 使用 `#` 一级标题（项目名称，清晰简洁）                       |
| 核心徽章 | 3  | Build Status、Coverage、Version、License 等，避免过多 |

### 3.2 项目简介（Short Description）

| 检查项     | 分值 | 说明                      |
| ------- | -- | ----------------------- |
| 一句话价值主张 | 5  | 明确说明"这是什么" + "解决了什么痛点"  |
| 核心特性列表  | 5  | 用无序列表（`-`）列出 3-5 个最重要特性 |

### 3.3 目录（Table of Contents）

| 检查项  | 分值 | 说明                         |
| ---- | -- | -------------------------- |
| 目录存在 | 3  | 当 README 超过两屏高度时**必须**包含目录 |
| 链接有效 | 2  | 所有目录链接必须有效，支持锚点跳转          |

### 3.4 项目状态（Status）

| 检查项  | 分值 | 说明                                    |
| ---- | -- | ------------------------------------- |
| 状态标注 | 3  | 明确标注当前阶段：Stable/Beta/Alpha/Deprecated |
| 位置正确 | 2  | 建议放在简介之后、安装之前                         |

### 3.5 快速上手（Quick Start / Install）

| 检查项  | 分值 | 说明                 |
| ---- | -- | ------------------ |
| 前提条件 | 3  | 列出必要的运行环境和版本要求     |
| 安装命令 | 3  | 提供一行可直接复制的命令，使用代码块 |

### 3.6 使用示例（Usage / Minimal Example）

| 检查项     | 分值 | 说明                             |
| ------- | -- | ------------------------------ |
| 最小可运行示例 | 5  | 提供 10-20 行以内的核心代码片段            |
| 代码块标识   | 2  | 必须指定语言标识符（如 ` ```javascript `） |
| 可直接运行   | 3  | 不包含 `$`、`>` 等命令提示符             |

### 3.7 维护者与联系方式（Maintainers）

| 检查项   | 分值 | 说明                             |
| ----- | -- | ------------------------------ |
| 维护者信息 | 2  | 列出主要维护者的 GitHub ID、Email 或联系方式 |

### 3.8 许可证（License）

| 检查项        | 分值 | 说明                                |
| ---------- | -- | --------------------------------- |
| 许可证声明      | 3  | 必须声明 License 类型（如 MIT、Apache 2.0） |
| LICENSE 链接 | 2  | 建议链接到仓库根目录的 LICENSE 文件            |

***

## 4. 严格边界：README 不准做什么（Non-Goals，严禁越界）

### 4.1 禁止详细 API 文档

- **禁止**在主 README 中放置类、方法、参数的完整参考
- **应**放在 `docs/api.md` 或自动化文档站点（Swagger、Typedoc 等）
- **可**在 README 中提供链接

### 4.2 禁止更新日志

- **禁止**在主 README 中放置版本变更记录
- **必须**放在 `CHANGELOG.md` 中

### 4.3 禁止长篇教程

- **禁止**超过 5 个步骤或较复杂的教程
- **应**移至 `docs/tutorials/` 并在 README 中提供链接

### 4.4 禁止内部团队信息

- **禁止**上线流程、内部看板、敏捷细节等非公开内容

### 4.5 禁止过时信息

- **禁止**失效链接、错误命令或未维护内容
- 发现过时内容视为不合格（0 分该项）

### 4.6 禁止冗长无关内容

- **禁止**过长的背景故事、营销软文或个人感悟
- **应**删除或大幅精简

***

## 5. 100分加分项（Best Practices，推荐但非强制）

| 加分项      | 分值 | 说明                                           |
| -------- | -- | -------------------------------------------- |
| 一键试用     | 2  | 提供 StackBlitz、CodeSandbox、Gitpod 或在线 Demo 链接 |
| Emoji 使用 | 1  | 适度使用（🚀 📦 🛠️ 等）提升可读性                       |
| 贡献引导     | 2  | 添加指向 CONTRIBUTING.md 的链接                     |
| 完整文档链接   | 2  | 在适当位置添加 "Full Documentation" 等链接             |
| 视觉辅助     | 2  | 提供 Logo、截图或 GIF，并为所有图片添加 alt 文本              |

***

## 6. 自检清单（The 30-Second Test，发布前必做）

如果无法在 30 秒内清晰回答以下问题，则 README 不合格：

| # | 问题                 | 检查点      |
| - | ------------------ | -------- |
| 1 | 这个项目是做什么的？解决了什么问题？ | 有一句话价值主张 |
| 2 | 我怎么快速把它安装并跑起来？     | 有快速上手章节  |
| 3 | 项目当前状态如何？          | 有状态标注    |
| 4 | 我去哪里找到更详细的文档或 API？ | 有文档链接    |
| 5 | 示例代码是否可直接复制运行？     | 有可用示例代码  |

***

## 7. 快速模板示例（Quick Template）

````markdown
# Project Name
[![Build](badge_url)](link) [![License](badge_url)](LICENSE)

Short, powerful one-line description: What it is and why it matters.

## ✨ Features
- Feature 1: Brief benefit
- Feature 2: Brief benefit
- Feature 3: Brief benefit

## 📌 Status
**Stable** – Actively maintained.

## 📦 Install
```bash
npm install project-name
````

## 🛠 Usage

```javascript
import { coreFunction } from 'project-name';
coreFunction(options);
```

## 📖 Documentation

[Full API Reference](docs/api.md)
[Tutorials](docs/tutorials/)

## 🤝 Contributing

See CONTRIBUTING.md for details.

## 📄 License

MIT License
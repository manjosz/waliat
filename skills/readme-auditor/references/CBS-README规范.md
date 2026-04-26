# README.md 100分标准规范（Final Edition）

---

## 一、基本属性与位置（Fundamental Requirements，必须遵守）

**文件名**：必须为 `README.md`（全大写，`.md` 后缀，大小写敏感）。
**位置**：必须位于项目根目录（repository top-level），不得放在 `docs/`、`doc/` 等子目录。
**格式**：必须符合 GFM (GitHub Flavored Markdown) 规范，并为有效 Markdown 文件（无损坏链接）。
**编码**：必须使用 UTF-8 编码。

**多语言支持**：
- 主文件 `README.md` 保留给英文。
- 其他语言使用 BCP47 标签命名，例如 `README.zh-CN.md`、`README.ja.md`。
- 在主 README 顶部添加语言切换链接（如 `[中文](./README.zh-CN.md)`）。

---

## 二、核心内容结构（Core Structure，推荐严格遵循以下顺序）

推荐顺序以实现"快速扫描友好"（用户在 30~60 秒内获取关键信息）：

### 1. 项目标题与徽章（Title & Badges）

- **标题**：使用 `#` 一级标题（项目名称，清晰简洁）。
- **徽章**：紧随标题下方，仅保留核心徽章（Build Status、Coverage、Version、License 等）。避免过多外部徽章以防加载缓慢。
- **视觉辅助**（强推荐，尤其 UI/CLI 项目）：在标题或简介下方提供 Logo、代表性截图或 GIF，并为所有图片添加有意义的 alt 文本（Accessibility）。

### 2. 项目简介（Short Description）

- **一句话价值主张**（Value Proposition）：明确说明"这是什么" + "解决了什么痛点"。
- **核心特性**（Features）：用无序列表（`-`）列出 3–5 个最重要特性。

### 3. 目录（Table of Contents）

- 当 README 超过两屏高度时，必须包含目录。
- 所有目录链接必须有效，支持锚点跳转。

### 4. 项目状态（Status）

明确标注当前阶段，例如：
- **Stable**（稳定且积极维护）
- **Beta**（测试中）
- **Alpha**（开发中）
- **Deprecated**（已弃用，不推荐新项目使用）

建议放在简介之后、安装之前，让用户尽早了解成熟度。

### 5. 快速上手（Quick Start / Install）

- **前提条件**（Prerequisites）：列出必要的运行环境和版本要求（例如 Node.js >= 18、Python >= 3.10）。
- **安装命令**：提供一行可直接复制的命令，使用代码块。

### 6. 使用示例（Usage / Minimal Example）

- **最小可运行示例**（MVE）：提供 10–20 行以内的核心代码片段，展示最常用场景。
- **代码块必须指定语言标识符**（例如 ` ```javascript`）。
- **示例代码必须符合项目自身的 Lint/Style 规则**，且可直接复制运行（Copy-Friendly：不要包含 `$`、`>` 等命令提示符）。

### 7. 维护者与联系方式（Maintainers）

列出主要维护者的 GitHub ID、Email 或其他联系方式（符合 Google "Points of contact" 要求）。

### 8. 许可证（License）

- 必须声明 License 类型（例如 MIT、Apache 2.0）。
- 建议链接到仓库根目录的 LICENSE 文件。

---

## 三、严格边界：README 不准做什么（Non-Goals，严禁越界）

为了保持 README 简洁高效，以下内容严禁直接放入主 README.md：

| 禁止内容 | 说明 |
|:---|:---|
| ❌ 详细 API 文档 | 类、方法、参数的完整参考应放在 `docs/api.md` 或自动化文档站点（Swagger、Typedoc 等），README 只提供链接。 |
| ❌ 更新日志 | 版本变更记录必须放在 `CHANGELOG.md` 中。 |
| ❌ 长篇教程 | 超过 5 个步骤或较复杂的教程应移至 `docs/tutorials/` 并提供链接。 |
| ❌ 内部团队信息 | 上线流程、内部看板、敏捷细节等非公开内容不得放入。 |
| ❌ 过时信息 | 任何失效链接、错误命令或未维护内容均视为不合格（0 分）。 |
| ❌ 冗长无关内容 | 过长的背景故事、营销软文或个人感悟应删除或大幅精简。 |

---

## 四、100分加分项（Best Practices，推荐但非强制）

- **一键试用**：提供 StackBlitz、CodeSandbox、Gitpod 或在线 Demo 链接。
- **Emoji 使用**：适度使用（🚀 📦 🛠️ 等）提升可读性，但避免过度堆砌。
- **贡献引导**：添加指向 `CONTRIBUTING.md` 的链接，明确如何参与贡献。
- **指向完整文档**：在适当位置添加 "Full Documentation" 等链接。
- **视觉与辅助功能**：所有图片必须有清晰 alt 文本；适当使用表格或折叠区块提升阅读体验。

---

## 五、自检清单（The 30-Second Test，发布前必做）

如果无法在 30 秒内清晰回答以下问题，则 README 不合格：

1. 这个项目是做什么的？解决了什么问题？
2. 我怎么快速把它安装并跑起来？
3. 项目当前状态如何（是否稳定/推荐使用）？
4. 我去哪里找到更详细的文档或 API？
5. 示例代码是否可直接复制运行？

---

## 六、快速模板示例（Quick Template）

```markdown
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
```

## 🛠 Usage

```javascript
import { coreFunction } from 'project-name';

coreFunction(options);  // Does the magic
```

## 📖 Documentation

- [Full API Reference](docs/api.md)
- [Tutorials](docs/tutorials/)

## 🤝 Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md) for details on how to contribute.

## 📄 License

[MIT License](LICENSE)
```

---

## 七、合规检查清单

| 检查项 | 要求 | 状态 |
|:---|:---|:---|
| 文件命名 | README.md（大小写敏感） | [ ] |
| 文件位置 | 项目根目录 | [ ] |
| 编码 | UTF-8 | [ ] |
| 格式 | 有效 GFM Markdown | [ ] |
| 标题 | 一级标题清晰 | [ ] |
| 简介 | 一句话价值主张 | [ ] |
| 特性 | 3-5 个核心特性 | [ ] |
| 目录 | 长文档包含目录 | [ ] |
| 状态 | 明确标注阶段 | [ ] |
| 安装 | 一键安装命令 | [ ] |
| 使用示例 | 可复制运行代码 | [ ] |
| 维护者 | 联系方式 | [ ] |
| 许可证 | 明确声明 | [ ] |
| 无违规内容 | 无 API 文档、变更日志、教程等 | [ ] |

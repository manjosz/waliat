---
name: cbs-readme-standard
description: 定义 LNS 体系中 README.md 文件的类型、定位、结构标准和约束边界。
license: Apache-2.0
compatibility: LNS v3.0+
metadata:
  version: 2.0
  author: LNS Governance Committee
  status: Active
  level: L2
  category: meta-standard
read_when:
  - 创建或修订 README.md 时
  - 审计 README 文档合规性时
  - 理解 LNS 文档层级体系时
  - 制定项目入口文档时
tags:
  - 核心标准
  - 文档规范
  - 自描述
  - 入口文档
---

# CBS-README规范：自描述文档标准

> **版本**: v2.0
> **依据**: Google README Style Guide + standard-readme 规范
> **兼容**: LNS v3.0+

---

## 1. 核心目的 (Purpose)

本文档是 LNS 体系中 **README.md 文件** 的编写标准。它定义：

1. **README.md 的定位**：是什么、做什么、不是什么
2. **README.md 的边界**：能包含什么、禁止包含什么
3. **README.md 的结构**：标准章节、层级关系、引用规范

**📌 核心原则（三不原则）**：

| 原则 | 说明 |
|:-----|:-----|
| **README 是入口文档，不是详查文档** | 让用户 30 秒内判断"这是否是我需要的" |
| **README 是自描述文档，不是可执行脚本** | 文档职责与执行职责严格分离 |
| **README 是引用源，不是重复定义** | SSOT 原则，禁止重复定义 |

---

## 2. 文件名与位置（强制）

### 2.1 命名规范

| 类型 | 文件名 | 说明 |
|:-----|:-------|:-----|
| **主文件** | `README.md` | 英文版，强制要求 |
| **本地化版本** | `README.{locale}.md` | BCP47 标签，如 `README.zh-CN.md` |

### 2.2 位置规范

| 位置 | 要求 | 禁止 |
|:-----|:-----|:-----|
| **L1 项目根目录** | ✅ 必须位于项目根目录 | ❌ 禁止放在 docs/、doc/ 等子目录 |
| **L2 子目录** | ✅ 每个一级目录应有一个 | ❌ 禁止多个 README 分散 |

### 2.3 格式要求

- 必须是有效 Markdown 文件（符合 CommonMark / GitHub Flavored Markdown）
- 不能有损坏的内部或外部链接
- 编码：UTF-8 without BOM

---

## 3. 必须包含的核心内容

### 3.1 L1 项目根目录 README 必须包含（10项）

| 序号 | 内容项 | 说明 | 章节 |
|:----:|:-------|:-----|:-----:|
| 1 | **项目标题** | 项目名称 | `Title` |
| 2 | **一句话描述** | 价值主张，30秒判断 | `Short Description` |
| 3 | **项目是什么** | What it is | `Description` |
| 4 | **为什么存在** | Value proposition / Why it matters | `Description` |
| 5 | **项目状态** | Stable / Experimental / Deprecated | `Status` |
| 6 | **快速开始** | 安装 + 最小可用示例 | `Install` + `Usage` |
| 7 | **文档导航** | 指向完整文档、API、教程等 | `Documentation` |
| 8 | **维护者/联系方式** | Points of contact | `Maintainers` |
| 9 | **贡献指南** | 如何参与 | `Contributing` |
| 10 | **许可证** | License 信息 | `License` |

### 3.2 L2 子目录 README 必须包含（5项）

| 序号 | 内容项 | 说明 |
|:----:|:-------|:-----|
| 1 | **目录职责** | 这个目录是做什么的 |
| 2 | **核心组件** | 目录中的关键元素清单 |
| 3 | **使用方法** | 如何使用这个目录的内容 |
| 4 | **标准约束** | 与该目录相关的强制规范 |
| 5 | **文档导航** | 指向相关 CBS 规范或详细文档 |

---

## 4. 推荐章节顺序

### 4.1 L1 项目根目录 README 章节顺序

| 序号 | 章节名称 | 说明 | 优先级 |
|:----:|:---------|:-----|:------:|
| 1 | **Title** | 一级标题，项目名称 | 必填 |
| 2 | **Badges** | 徽章（可选）：build status、version、license | 推荐 |
| 3 | **Short Description** | 一句话价值主张 | 必填 |
| 4 | **Description** | 详细介绍：功能、解决问题、适用场景 | 必填 |
| 5 | **Table of Contents** | 目录（README 较长时必须） | 推荐 |
| 6 | **Status** | 项目状态 | 必填 |
| 7 | **Install** | 安装步骤，包含前提条件 | 必填 |
| 8 | **Usage** | 使用方法 + 最小可运行示例 | 必填 |
| 9 | **Security** | 安全相关信息（涉及安全时强烈推荐） | 可选 |
| 10 | **API** | API 概述或链接到完整文档 | 可选 |
| 11 | **Documentation** | 文档导航 | 必填 |
| 12 | **Maintainers** | 维护者信息 | 必填 |
| 13 | **Contributing** | 贡献指南 | 推荐 |
| 14 | **License** | 许可证信息 | 必填 |

### 4.2 L2 子目录 README 章节顺序

| 序号 | 章节名称 | 说明 | 优先级 |
|:----:|:---------|:-----|:------:|
| 1 | **Title** | 目录名称 | 必填 |
| 2 | **Short Description** | 一句话描述目录职责 | 必填 |
| 3 | **Description** | 详细介绍 | 推荐 |
| 4 | **Background** | 历史背景 | 推荐 |
| 5 | **Problem Solved** | 解决的核心问题 | 必填 |
| 6 | **Usage** | 使用方法 | 必填 |
| 7 | **Components** | 核心组件清单 | 推荐 |
| 8 | **Standards** | 标准与约束 | 推荐 |
| 9 | **References** | 相关文档引用 | 推荐 |

---

## 5. README 的核心职责（应该做）

### 5.1 作为项目入口名片

**目标**：让用户在 **30 秒 ~ 2 分钟**内快速判断"这是否是我需要的项目"。

### 5.2 提供最小可用信息（Minimal Viable Information）

快速上手所需的 **一切**，但仅此而已。

### 5.3 充当导航枢纽

清晰指向：
- 完整文档
- API 参考
- 教程
- 架构设计
- 贡献指南

### 5.4 传递项目状态和期望

| 状态 | 含义 |
|:-----|:-----|
| **Stable** | 稳定版，生产可用 |
| **Beta** | 测试版，功能基本完成 |
| **Alpha** | 早期版本，功能不完整 |
| **Experimental** | 实验性，可能变化 |
| **Deprecated** | 已弃用，不推荐使用 |
| **Maintenance** | 维护模式，只修 Bug |

---

## 6. README 的严格边界（不应该做）

### 6.1 禁止清单

| 禁止 | 原因 | 应放位置 |
|:-----|:-----|:---------|
| ❌ **完整文档** | 违反入口定位 | docs/ 或单独文档站点 |
| ❌ **过长教程** | 超过入口信息密度 | docs/tutorials/ |
| ❌ **Changelog** | 版本历史必须独立 | CHANGELOG.md |
| ❌ **冗长无关内容** | 背景故事、个人感悟、过多历史细节 | 精简或移除 |
| ❌ **大量复杂示例** | 复杂 demo 应在 examples/ | examples/ 目录 |
| ❌ **过时信息** | 所有信息必须保持最新 | 及时更新或移除 |
| ❌ **无关外链堆砌** | 只保留核心链接 | 精简到必需 |
| ❌ **可执行代码** | 文档职责与执行职责分离 | scripts/ |
| ❌ **重复定义** | SSOT 原则 | 引用而非重复 |

### 6.2 信息密度控制

| 类型 | README 中的要求 |
|:-----|:----------------|
| **安装步骤** | 最简路径，3-5 步 |
| **使用示例** | 最小可运行示例，1-3 个 |
| **命令示例** | 必须可复制，符合 lint 规则 |
| **链接** | 仅指向核心文档，不展开 |

---

## 7. YAML Frontmatter 标准

### 7.1 强制要求

所有 README.md **必须** 包含 YAML Frontmatter：

```yaml
---
name: {唯一标识符-kebab-case}
description: {一句话描述，20-80字符}
license: Apache-2.0
compatibility: LNS v3.0+
metadata:
  version: 1.0
  author: {维护者角色}
  status: Active | Draft | Deprecated
  level: L1 | L2
read_when:
  - {触发场景1}
  - {触发场景2}
tags:
  - {标签1}
  - {标签2}
---
```

### 7.2 字段说明

| 字段 | 必须 | 类型 | 说明 |
|:-----|:----:|:----:|:-----|
| name | ✅ | string | 唯一标识符，kebab-case |
| description | ✅ | string | 一句话描述，20-80字符 |
| license | ✅ | string | 许可证，默认 Apache-2.0 |
| compatibility | ✅ | string | 兼容的 LNS 版本 |
| metadata.version | ✅ | string | 规范版本号 |
| metadata.author | ✅ | string | 维护者角色 |
| metadata.status | ✅ | enum | Active/Draft/Deprecated |
| metadata.level | ✅ | enum | L1（项目根）或 L2（子目录） |
| read_when | ✅ | array | 触发阅读的场景列表 |
| tags | ✅ | array | 分类标签 |

---

## 8. 多语言支持

### 8.1 语言优先级

| 层级 | 语言 | 文件名 |
|:----:|:-----|:-------|
| **主文件** | 英文（English） | `README.md` |
| **本地化** | 其他语言 | `README.{locale}.md` |

### 8.2 BCP47 标签规范

| 语言 | 标签 | 文件名 |
|:----:|:-----|:-------|
| 简体中文 | `zh-CN` | `README.zh-CN.md` |
| 繁体中文 | `zh-TW` | `README.zh-TW.md` |
| 日语 | `ja` | `README.ja.md` |
| 韩语 | `ko` | `README.ko.md` |

### 8.3 LNS 特殊说明

根据 LNS "中文优先"原则：
- LNS 项目的 **中文本地化版本**（`README.zh-CN.md`）是**推荐版本**
- 英文主文件 (`README.md`) 保持与中文版同步更新
- 本地化版本应在 Frontmatter 的 `tags` 中添加 `localized`

---

## 9. 推荐实践（好上加好）

### 9.1 视觉辅助

- 适当添加架构图（尤其架构类项目）
- CLI/UI 项目添加截图或 GIF 演示
- 使用 Mermaid 图表展示流程

### 9.2 可复制性

- 所有命令、代码块应能**直接复制粘贴使用**
- 代码示例必须可运行
- 必须符合项目自身的 lint/style 规则

### 9.3 简洁优先

- 目标："快速扫描友好"
- 避免大段密集文字
- 使用列表、表格、代码块增强可读性

### 9.4 一致风格

- 遵循项目自身的 Markdown 风格
- 标题层级清晰（避免跳级）
- 代码块标注语言

---

## 10. 层级关系与引用规范

### 10.1 引用层级

```
L1 README.md
├── 引用 → L2 STANDARDS.md
├── 引用 → L3 rules/baselines/*.md
└── 不重复 → L4 具体实现细节
```

### 10.2 禁止的引用关系

| 从 | 到 | 禁止原因 |
|:---|:---|:---------|
| L1 README | L4 agents/ 具体文件 | 违反关注点分离 |
| L2 子目录 README | L1 宪法内容 | 只能引用同级或下级 |
| 任何 README | 可执行脚本内容 | 只能引用脚本路径 |

### 10.3 正确引用示例

```markdown
## 快速开始

```bash
pip install lns-core
```

详细安装说明：[Install Guide](./docs/install.md)

## 文档导航

| 文档 | 说明 |
|:-----|:-----|
| [STANDARDS.md](./STANDARDS.md) | 技术标准规范 |
| [API Reference](./docs/api/) | API 参考文档 |
| [Tutorial](./docs/tutorials/) | 入门教程 |
```

---

## 11. 验收标准 (Verification Scorecard)

| 维度 | 权重 | 检查项 | 致命伤 |
|:-----|:----:|:-------|:-------|
| **文件规范** | 15% | 文件名正确、位置正确、格式有效 | 文件名错误 |
| **Frontmatter** | 15% | 包含所有必填字段 | 缺少任一必填字段 |
| **核心内容** | 30% | 包含全部10项必填内容 | 缺少核心内容项 |
| **章节顺序** | 15% | 符合推荐章节顺序 | 严重跳序 |
| **职责边界** | 20% | 不包含禁止内容 | 包含任一禁止内容 |
| **引用有效性** | 5% | 所有引用路径存在 | 死链 |

**Pass Line**: 85分

---

## 12. 模板文件 (Templates)

### 12.1 L1 项目根目录 README 模板

```markdown
---
name: {project-name}
description: {一句话项目描述，20-80字符}
license: Apache-2.0
compatibility: LNS v3.0+
metadata:
  version: {version}
  author: {author}
  status: Active | Beta | Deprecated
  level: L1
read_when:
  - 首次了解项目时
  - 新成员 onboarding 时
  - 理解项目定位时
tags:
  - 入口文档
  - 宪法
---

# {项目名称}

[![License](https://img.shields.io/badge/license-Apache--2.0-blue.svg)](LICENSE)
[![Version](https://img.shields.io/badge/version-{version}-blue.svg)]()

> {一句话价值主张，30秒内让人理解项目核心价值}

---

## Table of Contents

- [Description](#description)
- [Status](#status)
- [Install](#install)
- [Usage](#usage)
- [Documentation](#documentation)
- [Contributing](#contributing)
- [License](#license)

---

## Description

### 项目是什么（What it is）

{详细描述项目是什么}

### 为什么存在（Why it matters）

{描述项目解决的核心问题和价值}

### 适用场景（Use cases）

- 场景 1
- 场景 2
- 场景 3

---

## Status

| 状态 | 说明 |
|:-----|:-----|
| **{Status}** | {状态描述} |
| Version | {版本号} |
| Last Updated | {最后更新时间} |

---

## Install

### 前置条件（Prerequisites）

- 条件 1
- 条件 2

### 安装步骤

```bash
# 步骤 1
命令 1

# 步骤 2
命令 2
```

---

## Usage

### 最小可运行示例

```bash
# 示例命令
```

### 详细用法

{简要说明，详细用法链接到 docs/}

---

## Documentation

| 文档 | 说明 |
|:-----|:-----|
| [STANDARDS.md](./STANDARDS.md) | 技术标准规范 |
| [rules/](./rules/) | CBS 规范集合 |
| [docs/](./docs/) | 完整文档 |

---

## Security

{安全相关信息（可选）}

---

## API

{API 概述或链接（可选）}

---

## Maintainers

| 维护者 | 角色 | 联系方式 |
|:-------|:-----|:---------|
| {Name} | {Role} | {Email/GitHub} |

---

## Contributing

欢迎贡献！请阅读 [Contributing Guide](./CONTRIBUTING.md)。

---

## License

本项目基于 [Apache License 2.0](./LICENSE) 开源。
```

### 12.2 L2 子目录 README 模板

```markdown
---
name: {directory-name}
description: {一句话目录描述，20-80字符}
license: Apache-2.0
compatibility: LNS v3.0+
metadata:
  version: 1.0
  author: LNS Governance Committee
  status: Active
  level: L2
read_when:
  - 使用该目录时
  - 理解该模块时
tags:
  - 自描述
  - {模块类型}
---

# {目录名称}

> {一句话描述目录职责}

---

## Table of Contents

- [Description](#description)
- [Problem Solved](#problem-solved)
- [Usage](#usage)
- [Components](#components)
- [Standards](#standards)
- [References](#references)

---

## Description

### 目录职责

{一句话描述目录职责}

### 历史背景（Background）

{产生这个目录的历史原因，1-3句话}

---

## Problem Solved

{目录要解决的核心问题}

| 问题 | 解决方案 |
|:-----|:---------|
| 问题 A | 解决 A |
| 问题 B | 解决 B |

---

## Usage

### 快速开始

```bash
# 步骤 1
命令 1

# 步骤 2
命令 2
```

### 使用示例

{简要使用示例，详细示例在具体文件中}

---

## Components

| 组件 | 功能 | 路径 |
|:-----|:-----|:-----|
| {名称} | {说明} | `{path}` |
| {名称} | {说明} | `{path}` |

---

## Standards

{与该目录相关的强制规范}

---

## References

| 文档 | 说明 |
|:-----|:-----|
| [CBS-*.md](./rules/baselines/) | 相关 CBS 规范 |
| [其他文档](./) | {说明} |
```

---

## 13. 审计检查清单

### 13.1 L1 README 审计

- [ ] 文件名为 `README.md`（大写）
- [ ] 位于项目根目录
- [ ] 包含标准 YAML Frontmatter
- [ ] 包含项目标题（一级标题）
- [ ] 包含一句话描述
- [ ] 包含 Description（项目是什么、为什么存在）
- [ ] 包含 Status（项目状态）
- [ ] 包含 Install（安装步骤）
- [ ] 包含 Usage（使用方法 + 示例）
- [ ] 包含 Documentation（文档导航）
- [ ] 包含 Maintainers（维护者）
- [ ] 包含 License（许可证）
- [ ] 不包含可执行代码
- [ ] 不包含完整文档
- [ ] 不包含 Changelog
- [ ] 不包含过时信息
- [ ] 所有引用路径有效

### 13.2 L2 README 审计

- [ ] 文件名为 `README.md`（大写）
- [ ] 位于对应的一级目录
- [ ] 包含标准 YAML Frontmatter
- [ ] 包含目录职责描述
- [ ] 包含 Problem Solved
- [ ] 包含 Usage
- [ ] 包含 Components 清单
- [ ] 不包含可执行代码
- [ ] 不包含跨目录重复定义
- [ ] 不包含 Changelog
- [ ] 所有引用路径有效

---

## 14. 相关规范 (References)

| 规范 | 说明 |
|:-----|:-----|
| [Google README Style Guide](https://google.github.io/styleguide/readability.html) | README 风格指南 |
| [standard-readme](https://github.com/RichardLitt/standard-readme) | 标准 README 规范 |
| [CBS-标准编写规范](./CBS-标准编写规范.md) | CBS 文档编写标准 |
| [CBS-Glossary](./CBS-Glossary.md) | 术语定义 |
| [STANDARDS.md](../STANDARDS.md) | L2 技术标准 |

---

## 15. 版本历史

| 版本 | 日期 | 变更内容 |
|:----:|:-----|:---------|
| 2.0 | 2026-04-25 | 整合 Google README Style Guide + standard-readme 规范 |
| 1.0 | 2026-04-25 | 初始版本，定义 README.md 标准 |

# CHANGELOG.md 标准规范

---

## 一、基本属性与位置（Fundamental Requirements，必须遵守）

**文件名**：必须为 `CHANGELOG.md`（全大写，`.md` 后缀，大小写敏感）。

**位置**：必须位于项目根目录（repository top-level），与 `README.md`、`LICENSE` 同级。

**格式**：必须符合 GFM (GitHub Flavored Markdown) 规范，并为有效 Markdown 文件。

**编码**：必须使用 UTF-8 编码。

**目的**：CHANGELOG 是面向**人类**的变更记录，记录"为什么"发生变化，而非"什么"发生了变化（那是 Git log 的职责）。

---

## 二、核心内容结构（Core Structure，推荐严格遵循以下顺序）

### 1. 文件标题

```markdown
# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).
```

### 2. 版本条目结构

每个版本必须包含以下结构：

```markdown
## [version] - YYYY-MM-DD

### Added
- 新增功能描述

### Changed
- 变更内容描述

### Deprecated
- 即将废弃的功能描述

### Removed
- 已移除的功能描述

### Fixed
- Bug 修复描述

### Security
- 安全相关修复描述
```

### 3. 版本号规范（Semantic Versioning）

版本号格式：`MAJOR.MINOR.PATCH`

| 类型 | 说明 | 示例 |
|:---|:---|:---|
| **MAJOR** | 不兼容的 API 变更 | 1.0.0 → 2.0.0 |
| **MINOR** | 向后兼容的功能新增 | 1.0.0 → 1.1.0 |
| **PATCH** | 向后兼容的问题修复 | 1.0.0 → 1.0.1 |

**预发布版本**：`1.0.0-alpha`, `1.0.0-beta.1`, `1.0.0-rc.1`

### 4. 版本排序规则

- **最新版本在最上方**
- 按版本号倒序排列（2.0.0 → 1.9.0 → 1.8.0）
- 同一版本内的变更类型按以下顺序排列：
  1. Added（新增）
  2. Changed（变更）
  3. Deprecated（废弃）
  4. Removed（移除）
  5. Fixed（修复）
  6. Security（安全）

### 5. 日期格式

- 必须使用 ISO 8601 格式：`YYYY-MM-DD`
- 示例：`2024-01-15`
- 未发布版本可使用 `[Unreleased]` 作为版本号

---

## 三、变更类型详解（Change Types）

### Added（新增）
- 新功能、新特性
- 新增的 API、配置项
- 新增的文件、模块

### Changed（变更）
- 现有功能的修改
- API 签名变更（向后兼容）
- 配置项变更
- 依赖版本升级

### Deprecated（废弃）
- 即将在未来版本移除的功能
- 标记为过时的 API
- 建议使用替代方案的配置项

### Removed（移除）
- 在此版本中移除的功能
- 删除的 API、配置项
- 移除的依赖

### Fixed（修复）
- Bug 修复
- 性能问题修复
- 文档错误修正

### Security（安全）
- 安全漏洞修复
- 安全相关的配置变更
- 依赖的安全更新

---

## 四、条目编写规范

### 1. 条目格式

```markdown
- **简短描述**：详细说明（可选）。
```

### 2. 条目要求

| 要求 | 说明 | 示例 |
|:---|:---|:---|
| **简洁** | 每条不超过一行 | `- Fixed memory leak in image processing.` |
| **具体** | 说明具体变更内容 | ❌ `- Fixed bugs.` → ✅ `- Fixed null pointer exception in user login.` |
| **用户视角** | 从用户角度描述影响 | ✅ `- Added dark mode support for the dashboard.` |
| **关联 Issue** | 可选添加 Issue/PR 链接 | `- Fixed login timeout issue. [#123](link)` |

### 3. 条目示例

```markdown
### Added
- **Dark Mode**: Added system-wide dark mode support with automatic theme switching.
- **Export Feature**: Users can now export data in CSV and JSON formats.
- **API Endpoint**: New `/api/v2/users` endpoint for bulk user operations.

### Changed
- **Performance**: Improved database query performance by 40% for large datasets.
- **Dependencies**: Upgraded React from 18.0 to 18.2.

### Deprecated
- **Legacy API**: The `/api/v1/search` endpoint is deprecated and will be removed in v3.0.0. Use `/api/v2/search` instead.

### Removed
- **IE11 Support**: Dropped support for Internet Explorer 11.

### Fixed
- **Memory Leak**: Fixed memory leak in WebSocket connection handler.
- **Timezone**: Corrected timezone handling in scheduled tasks.

### Security
- **XSS**: Fixed cross-site scripting vulnerability in comment rendering.
- **Dependencies**: Updated `lodash` to 4.17.21 to address CVE-2021-23337.
```

---

## 五、严格边界：CHANGELOG 不准做什么（Non-Goals，严禁越界）

| 禁止内容 | 说明 |
|:---|:---|
| ❌ Git commit 风格 | 不要写 `feat: add feature` 或 `fix: resolve bug`，这是 commit message 风格 |
| ❌ 技术细节 | 不要包含代码片段、diff、内部实现细节 |
| ❌ 自动生成 | 不要直接从 Git log 自动生成，必须人工整理 |
| ❌ 空版本 | 不要发布空版本条目，每个版本必须有实际内容 |
| ❌ 过时版本 | 不要保留已删除版本的条目 |
| ❌ 内部信息 | 不要包含内部工单号、JIRA ID 等非公开信息（除非有公开链接） |
| ❌ 营销内容 | 不要包含营销语言、夸张描述 |

---

## 六、特殊版本处理

### 1. [Unreleased] 版本

用于记录已合并但未发布的变更：

```markdown
## [Unreleased]

### Added
- New feature that will be released in the next version

### Changed
- Breaking change that will be released in the next major version
```

### 2. yanked 版本

因严重问题被撤回的版本：

```markdown
## [1.2.3] - 2024-01-15 [YANKED]

This version was yanked due to a critical security vulnerability.
```

### 3. 首个版本

项目初始化时：

```markdown
## [1.0.0] - 2024-01-01

### Added
- Initial release with core features.
```

---

## 七、完整模板示例

```markdown
# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

### Added
- New export feature for PDF format

## [1.2.0] - 2024-01-15

### Added
- **Dark Mode**: System-wide dark mode support with automatic theme detection
- **Batch Export**: Export multiple reports at once

### Changed
- Improved search performance by 50%
- Updated dependencies to latest versions

### Deprecated
- `oldApi()` method is deprecated, use `newApi()` instead

### Fixed
- Fixed timezone issue in scheduled reports
- Resolved memory leak in long-running sessions

### Security
- Updated `axios` to address CVE-2023-45853

## [1.1.0] - 2024-01-01

### Added
- User profile customization
- Email notification preferences

### Fixed
- Login redirect issue on mobile devices

## [1.0.0] - 2023-12-01

### Added
- Initial release with core features
```

---

## 八、合规检查清单

| 检查项 | 要求 | 状态 |
|:---|:---|:---|
| 文件命名 | CHANGELOG.md（大小写敏感） | [ ] |
| 文件位置 | 项目根目录 | [ ] |
| 编码 | UTF-8 | [ ] |
| 格式 | 有效 GFM Markdown | [ ] |
| 标题 | 包含 Keep a Changelog 声明 | [ ] |
| 版本号 | 遵循语义化版本规范 | [ ] |
| 日期格式 | ISO 8601 (YYYY-MM-DD) | [ ] |
| 版本排序 | 最新版本在最上方 | [ ] |
| 变更类型 | 使用标准类型（Added/Changed/...） | [ ] |
| 条目格式 | 简洁、具体、用户视角 | [ ] |
| 无违规内容 | 无 Git 风格、技术细节、营销内容 | [ ] |
| 无空版本 | 每个版本有实际内容 | [ ] |

---

## 九、审计评分标准

| 项目 | 分值 | 说明 |
|:---|:---|:---|
| 文件基本属性 | 20 分 | 文件名、位置、编码、格式 |
| 标题与声明 | 10 分 | Keep a Changelog 声明 |
| 版本号规范 | 15 分 | 语义化版本、排序正确 |
| 日期格式 | 10 分 | ISO 8601 格式 |
| 变更类型 | 20 分 | 使用标准类型、顺序正确 |
| 条目质量 | 15 分 | 简洁、具体、用户视角 |
| 无违规内容 | 10 分 | 无禁止内容 |

**总分 100 分，必须达到 100 分才算合格。**

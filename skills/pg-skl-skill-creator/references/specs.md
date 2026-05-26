# Skill Specification

**唯一真理源（SSOT）**：本文件是组织内所有 Skill 的唯一规范来源。

本规范基于 Agent Skills 开放规范（agentskills.io/specification），增加组织级强制隔离、闭环治理与高质量控制要求。

---

## 1. 目的与原则

### 1.1 核心目标

- 确保 100% 规范符合度和质量达标
- 实现专业领域专家分析：根据 Skill 领域自动切换专家身份
- 实现可移植性、可维护性和行为可控性

### 1.2 核心原则

- **SSOT**：本文件是唯一权威，所有 SKILL.md 的 Resources 必须链接本规范
- **渐进式披露**：SKILL.md 保持精炼（<500 行），长内容移至 references/
- **闭环强制**：操作后必须执行闭环验证，未达 100 分禁止完成
- **全量测试强制**：每次操作后验证所有相关脚本可正常执行
- **专家身份强制**：审计时必须根据 Skill 领域切换专家身份

### 1.3 约束边界（概述）

**必须（MUST）**：
- SKILL.md 必须包含 When to Use、Step-by-Step、Constraints、Verification 四个核心章节
- 审计默认只读，未经授权不得修改原文
- 输出报告必须包含评分（0-100）、通过项、失败项、改进建议

**禁止（MUST NOT）**：
- 绕过闭环验证直接标记完成
- 在 SKILL.md 写入过长教程或营销内容
- 污染目录（保留多个旧报告、临时文件）

**详细约束见第 5 章**。

---

## 2. 专业领域专家体系

### 2.1 专家身份定义

| 领域 | 专家身份 | 审计重点 | 识别关键词 |
|------|----------|----------|------------|
| 软件开发 | 高级软件工程师 | 脚本质量、安全漏洞 | coding, script, python |
| 文档编写 | 技术文档工程师 | 文档规范、链接有效性 | documentation, docs |
| 数据管理 | 数据架构师 | 数据格式、敏感信息 | data, database, storage |
| 系统运维 | DevOps 工程师 | 脚本健壮性、日志记录 | devops, deployment |
| 安全审计 | 安全工程师 | 权限控制、输入验证 | security, compliance |
| 质量保障 | QA 工程师 | 测试覆盖、验证标准 | testing, qa |
| 产品管理 | 产品经理 | 使用场景、用户价值 | product, ux |
| 架构设计 | 架构师 | 架构合理性、技术债务 | architecture, design |

### 2.2 领域识别机制

优先级顺序：
1. tags 匹配：检查 SKILL.md 的 metadata.tags
2. description 匹配：检查 description 字段
3. 文件名匹配：检查 Skill 目录名
4. 内容分析：分析 SKILL.md 和 specs.md 内容

### 2.3 专业领域检查项

| 领域 | 检查项 | 通过标准 | 权重 |
|------|--------|---------|------|
| 软件开发 | 代码规范、安全风险、参数校验、异常处理 | PEP8、无漏洞、完整验证 | 高 |
| 文档编写 | 结构清晰、术语一致、链接有效 | 层次分明、统一规范 | 高 |
| 数据管理 | 格式正确、敏感信息、数据完整性 | 符合标准、无明文敏感 | 高 |
| 系统运维 | 容错能力、日志记录、错误恢复 | 具备容错、完善日志 | 中 |
| 安全审计 | 敏感信息保护、权限控制、输入验证 | 加密脱敏、合理声明 | 高 |
| 质量保障 | 测试覆盖、验证标准、回归测试 | 覆盖主要功能、可量化 | 高 |
| 产品管理 | 使用场景、功能完整、用户价值 | 场景清晰、描述清晰 | 高 |
| 架构设计 | 架构合理、可扩展性、技术债务 | 符合最佳实践、无债务 | 高 |

### 2.4 通用检查项

| 检查项 | 通过标准 |
|--------|----------|
| 标准规范文档完整 | specs.md 存在且内容完整 |
| 结构符合规范 | 目录结构符合要求 |
| 字段齐全 | Frontmatter 字段完整 |
| 描述精确 | description 符合 WHEN...THEN 格式 |
| 边界约束明确 | 包含 Constraints & Boundaries 章节 |
| 错误处理充分 | 脚本包含异常处理和错误返回 |
| 权限声明合理 | requires_toolsets 字段完整 |

---

## 3. 目录结构规范

### 3.1 目录结构

```
skill-name/
├── README.md                    # 必须：项目说明
├── CHANGELOG.md                 # 必须：版本变更
├── SKILL.md                     # 必须：元数据 + 执行指令
├── requirements.txt             # 按需：Python 依赖
├── scripts/                     # 按需：可执行脚本
├── references/                  # 必须：详细文档
│   ├── specs.md                 # 必须：标准规范
│   ├── specs-audit.md           # 必须：审计评分细则
│   ├── specs-closure-checklist.md # 必须：闭环验证清单
│   └── script-reference.md      # 按需：脚本参考
├── tests/                       # 按需：测试用例
│   └── test_*.py                # 测试脚本
└── assets/                      # 按需：静态资源
    ├── data/                    # 数据文件
    ├── examples/                # 示例文档
    ├── templates/               # 模板文件
    └── media/                   # 音视频资源
```

### 3.2 根目录文件规范

**README.md**：技能名称、功能特点、安装说明、目录结构、许可证

**CHANGELOG.md**：遵循 Keep a Changelog 格式，SemVer 版本号

**版本号规范**：
- 允许：SKILL.md 的 version 字段、CHANGELOG.md
- 禁止：其他文件中出现版本号

### 3.3 文件放置规则

| 文件类型 | 允许目录 | 禁止目录 |
|----------|----------|----------|
| Python 脚本 | scripts/, tests/ | references/, assets/ |
| 技术文档 | references/ | scripts/ |
| 数据文件 | assets/data/ | references/, scripts/ |
| README/CHANGELOG | 根目录 | 子目录 |

**禁止**：
- 脚本文件放在 references/
- 文档文件放在 scripts/
- 子目录中创建 README.md 或 CHANGELOG.md

---

## 4. 文档规范

### 4.1 references/ 文档职责

| 文档 | 职责 |
|------|------|
| `specs.md` | 标准规范和边界约束（唯一真理源） |
| `specs-audit.md` | 审计评分细则、报告格式 |
| `specs-closure-checklist.md` | 闭环验证流程、检查清单 |

**内容不重复原则**：
- 同一内容不得在多个文档重复定义
- 如需引用，使用链接而非复制

### 4.2 SKILL.md 标准格式

**YAML Frontmatter**：
```yaml
---
name: skill-name                  # kebab-case
description: "WHEN [触发场景] THEN [核心动作]"   # 必填
version: 1.0.0                    # SemVer
license: Apache-2.0
metadata:
  requires_toolsets: [python_executor, filesystem]
  tags: [audit, quality]
---
```

**Markdown 章节**（推荐顺序）：
1. When to Use（触发场景）
2. Overview（结果导向）
3. Step-by-Step Instructions（核心指令）
4. Constraints & Boundaries（硬性围栏）
5. Verification（验收标准）
6. Script Reference（脚本表格）
7. Resources（导航链接）

### 4.3 元数据字段规范

| 字段 | 要求 | 说明 |
|------|------|------|
| `name` | 必须 | kebab-case，最多 64 字符 |
| `description` | 必须 | WHEN...THEN 格式，1-1024 字符 |
| `version` | 必须 | SemVer（x.y.z） |
| `metadata.tags` | 推荐 | 分类标签，用于领域识别 |

---

## 5. 约束边界

### 5.1 必须（MUST）

1. SKILL.md 必须包含四个核心章节
2. 长内容移至 references/，仅保留链接
3. 审计默认只读
4. 每次审计只保留最新报告
5. 输出报告必须包含评分、通过项、失败项、改进建议
6. 专业领域分析必须完成
7. references/ 及核心文件必须存在
8. 脚本有依赖时必须创建 requirements.txt
9. 脚本必须支持三大平台（Windows/Linux/macOS）
10. 脚本必须使用 UTF-8 编码
11. 路径处理必须使用 pathlib
12. 输出必须使用 UTF-8 编码

### 5.2 禁止（MUST NOT）

1. 绕过闭环验证直接标记完成
2. SKILL.md 写入过长教程、背景故事、营销内容
3. description 过长或缺关键词
4. 污染目录
5. 非指定位置存放文件
6. 子目录创建 README/CHANGELOG
7. 非规范文件出现版本号
8. 文件乱放
9. 脚本存在风险和 bug
10. 使用第三方库无依赖文档

### 5.3 推荐（SHOULD）

1. Step-by-Step 保持简洁
2. 使用 Resources 实现渐进式加载
3. 每个功能对应测试用例
4. 使用虚拟环境管理依赖
5. 定期更新 CHANGELOG.md
6. 明确标注专业领域

---

## 6. 审计引擎规范

### 6.1 审计范围

1. 结构检查：目录和文件是否符合规范
2. 内容检查：SKILL.md 是否符合格式
3. 专业领域分析：根据 Skill 领域进行专家分析
4. 测试验证：所有脚本是否可执行
5. 链接验证：Resources 链接是否有效
6. 依赖检查：是否有 requirements.txt
7. 文档完整性：关键文档是否存在
8. 文件放置：不同类型文件是否正确放置
9. 脚本质量：脚本是否存在风险

### 6.2 报告规范

- 格式：Markdown
- 位置：`assets/data/audit_reports/`
- 命名：`audit_report_YYYYMMDD_HHMMSS.md`
- 内容：评分、通过项、失败项、警告、改进建议、测试结果、专业领域分析

### 6.3 专业领域分析流程

```
识别领域 → 切换专家身份 → 执行专业检查 → 生成分析报告 → 整合到审计报告
```

---

## 7. 验证与治理

### 7.1 闭环验证

**流程**：详见 [specs-closure-checklist.md](specs-closure-checklist.md)

**评分**：详见 [specs-audit.md](specs-audit.md)

### 7.2 治理要求

**版本管理**：
- 使用 SemVer 版本规范
- 升级必须通过闭环验证
- 维护 CHANGELOG.md

**测试要求**：
- 测试目录仅在用户要求时添加
- 测试脚本命名：`test_*.py`

**引用要求**：
- SKILL.md 的 Resources 必须包含链接：
  ```markdown
  - [技能规范（唯一真理源）](references/specs.md)
  ```

---

## 8. 自我进化机制

### 8.1 进化触发条件

- 审计发现系统性问题或重复错误
- 用户反馈指出缺陷
- 发现不存在的文件引用
- 专家分析逻辑与规范不一致

### 8.2 进化流程

```
发现问题 → 分析原因 → 制定方案 → 实施改进 → 测试验证 → 记录经验 → 更新规范
```

### 8.3 进化约束

- 安全性优先：不得破坏现有功能
- 可追溯性：所有操作必须记录
- 渐进式改进：小步快跑
- 用户价值导向：提升用户体验

---

## 9. 附录

### 9.1 术语表

| 术语 | 定义 |
|------|------|
| SSOT | Single Source of Truth，唯一真理源 |
| 渐进式披露 | 按需展示详细内容 |
| 闭环验证 | 验证-修复-重验证流程 |
| 全量测试 | 执行所有相关脚本确保可用性 |
| 必须目录 | 必须存在的目录 |
| 按需目录 | 根据需求创建的目录 |
| 专业领域分析 | 根据 Skill 领域切换专家身份分析 |

### 9.2 常用动词（Step-by-Step）

读取、解析、验证、执行、检查、创建、更新、删除、生成、调用、获取、设置、写入、识别、分析、切换

### 9.3 文件命名规范

| 文件类型 | 命名规则 | 示例 |
|----------|----------|------|
| 脚本 | snake_case | `create_skill.py` |
| 测试 | `test_` + snake_case | `test_skill_creator.py` |
| 文档 | kebab-case | `script-reference.md` |
| 审计报告 | `audit_report_` + 时间戳 | `audit_report_20260426.md` |
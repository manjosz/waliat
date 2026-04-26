# 脚本参考文档

## 脚本列表

| 脚本名 | 功能描述 | 示例调用命令 |
|--------|----------|--------------|
| `create_skill.py` | 创建符合标准的新 Skill 结构 | `python scripts/create_skill.py --name my-skill --title "我的技能"` |
| `audit_engine.py` | 单 Skill 审计并生成报告 | `python scripts/audit_engine.py --target ../target-skill` |
| `optimize_skill.py` | **优化 Skill**：基于审计结果自动修复问题，将不标准的 Skill 转换为标准格式 | `python scripts/optimize_skill.py --target ../target-skill` |
| `domain_expert_analyzer.py` | 专业领域专家分析：自动识别 Skill 领域并切换专家身份进行深度分析 | `python scripts/domain_expert_analyzer.py --target ../target-skill` |
| `batch_auditor.py` | 批量审计目录下所有 Skill | `python scripts/batch_auditor.py --target ../../skills/` |
| `fix_lns_encoding.py` | 编码修复工具：支持 GBK/GB2312 到 UTF-8 的转换 | `python scripts/fix_lns_encoding.py ../target-skill` |

## 详细说明

### create_skill.py

创建符合组织标准的新 Skill 结构。

**参数：**
- `--name`：技能名称（必填，kebab-case 格式）
- `--title`：中文标题（可选）
- `--description`：描述（可选，WHEN...THEN 格式）

**示例：**
```bash
python scripts/create_skill.py --name my-skill --title "我的技能" --description "WHEN 用户说'使用技能' THEN 执行技能功能"
```

**输出：**
```
Created: my-skill/README.md
Created: my-skill/CHANGELOG.md
Created: my-skill/SKILL.md
Created: my-skill/scripts/
Created: my-skill/references/
Created: my-skill/references/specs.md
Created: my-skill/tests/
Created: my-skill/assets/
Created: my-skill/assets/data/
Created: my-skill/assets/data/audit_reports/
Created: my-skill/assets/examples/
```

### audit_engine.py

对单个 Skill 进行审计，生成详细报告并评分。

**参数：**
- `--target`：目标 Skill 目录路径（必填）

**示例：**
```bash
python scripts/audit_engine.py --target ../memory-management
```

**输出：**
- 审计报告文件：`assets/data/audit_reports/audit_report_YYYYMMDD_HHMMSS.md`
- 控制台输出包含评分和改进建议

### optimize_skill.py

**优化 Skill**：基于审计结果自动修复问题，将不标准的 Skill 转换为符合标准的格式。

**核心功能：**
- 创建缺失的必需目录（scripts/、references/、tests/、assets/ 等）
- 创建缺失的必需文件（README.md、CHANGELOG.md、SKILL.md、specs.md、specs-audit.md、specs-closure-checklist.md、script-reference.md 等）
- **基于审计报告修复**：根据 audit_engine.py 生成的审计报告进行针对性修复
- 修复文件编码问题（移除 UTF-8 BOM 字符）
- 确保符合最新规范标准

**参数：**
- `--target`：目标 Skill 目录路径（必填）
- `--audit-report`：审计报告路径（JSON格式，可选）

**示例：**
```bash
# 标准优化（不基于审计报告）
python scripts/optimize_skill.py --target ../my-skill

# 基于审计报告优化
python scripts/optimize_skill.py --target ../my-skill --audit-report ../my-skill/assets/data/audit_reports/audit_report_20260426_152832.json
```

**修复流程：**
1. **结构修复**：创建缺失的目录和文件
2. **审计驱动修复**：根据审计报告中的问题类型进行针对性修复
   - `missing_directory`：创建缺失目录
   - `missing_file`：创建缺失文件
   - `encoding_error`：修复编码问题
   - `invalid_format`：修复格式问题
3. **编码统一**：移除所有文本文件的 UTF-8 BOM 字符
4. **结果报告**：输出修复清单和问题列表

**输出：**
- 控制台输出修复清单和问题列表
- 返回退出码：0 表示成功，1 表示存在问题

### domain_expert_analyzer.py

**专业领域专家分析器**：自动识别 Skill 的专业领域，切换到对应专家身份进行深度分析和审计。

**核心功能：**
- 领域识别：基于 tags、description、文件名自动识别专业领域
- 专家身份切换：根据识别的领域切换到对应专家视角
- 专业检查：从专家视角执行专业检查项
- 报告生成：生成包含专业分析的详细报告

**支持的专业领域：**
| 领域 | 专家身份 | 检查重点 |
|------|----------|----------|
| 软件开发 | 高级软件工程师 | 代码规范、安全风险、参数校验、异常处理 |
| 文档编写 | 技术文档工程师 | 文档结构、术语一致、链接有效、内容完整 |
| 数据管理 | 数据架构师 | 数据格式、敏感信息、数据完整性、安全合规 |
| 系统运维 | DevOps 工程师 | 容错能力、日志记录、错误恢复、运维实践 |
| 安全审计 | 安全工程师 | 敏感信息保护、权限控制、输入验证、合规性 |
| 质量保障 | QA 工程师 | 测试覆盖、验证标准、回归测试、报告完整 |
| 产品管理 | 产品经理 | 使用场景、功能完整、用户价值、设计原则 |
| 架构设计 | 架构师 | 架构合理、可扩展性、技术选型、技术债务 |

**参数：**
- `--target`：目标 Skill 目录路径（必填）

**示例：**
```bash
python scripts/domain_expert_analyzer.py --target ../memory-management
```

**输出：**
- 控制台输出专业领域分析报告
- 报告文件：`assets/data/audit_reports/expert_analysis_YYYYMMDD_HHMMSS.md`

**领域识别机制：**
1. **tags 匹配**：检查 SKILL.md 的 metadata.tags 字段（权重最高）
2. **description 匹配**：检查 description 字段
3. **文件名匹配**：检查 Skill 目录名
4. **内容分析**：分析 SKILL.md 和 specs.md 的内容

### batch_auditor.py

批量审计指定目录下的所有 Skill。

**参数：**
- `--target`：目标目录路径（必填）

**示例：**
```bash
python scripts/batch_auditor.py --target ../../skills/
```

**输出：**
- 为每个 Skill 生成审计报告
- 生成汇总报告显示所有 Skill 的评分统计

### fix_lns_encoding.py

**编码修复工具**：批量转换文件编码，支持 GBK/GB2312 到 UTF-8 的转换。

**核心功能：**
- 支持多种编码格式识别（UTF-8、GBK、GB18030、CP936）
- 自动检测并移除 UTF-8 BOM 字符
- 备份机制（自动创建 .bak 文件）
- 保留文件原有内容，仅转换编码

**参数：**
- 命令行参数：目标目录路径（必填）

**示例：**
```bash
python scripts/fix_lns_encoding.py ../my-skill
```

**修复内容：**
- 移除 UTF-8 BOM 字符
- 将 GBK/GB2312 编码文件转换为 UTF-8
- 统一换行符为 LF
- 确保所有文件使用 UTF-8 编码

## 脚本执行流程

### 标准工作流程

```
1. 创建 Skill → create_skill.py
2. 开发脚本和文档
3. 审计检查 → audit_engine.py
4. 优化格式 → optimize_skill.py
5. 专业领域分析 → domain_expert_analyzer.py
6. 完成确认（得分 100/100）
```

### 批量处理流程

```
1. 批量审计 → batch_auditor.py
2. 优化格式 → optimize_skill.py
3. 验证结果 → audit_engine.py
```

### 专业领域分析流程

```
1. 识别 Skill 领域 → domain_expert_analyzer.py
2. 切换专家身份
3. 执行专业检查
4. 生成专业分析报告
5. 整合到审计报告
```

---

**参考**: [技能规范（唯一真理源）](specs.md)
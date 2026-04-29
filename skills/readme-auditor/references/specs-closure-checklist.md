# README Auditor 闭环验证检查清单 v2.0.0

## 1. 必需要素检查

- [ ] README.md 存在且完整
- [ ] CHANGELOG.md 存在且使用标准格式
- [ ] SKILL.md 存在且符合规范
- [ ] requirements.txt 存在
- [ ] tests/ 目录存在且包含测试脚本
- [ ] scripts/ 目录仅包含 Python 脚本
- [ ] references/ 目录不含脚本文件
- [ ] assets/ 目录结构正确

## 2. SKILL.md 检查

- [ ] Front Matter 完整（name, description, version, author, license, platforms）
- [ ] 版本号更新至 v2.0.0
- [ ] 包含必需章节（When to Use, Overview, Step-by-Step Instructions, Constraints & Boundaries）
- [ ] 包含推荐章节（Capabilities, Verification, Script Reference, Resources, Follow-Up）
- [ ] 所有链接有效
- [ ] 引用正确的 specs.md 版本

## 3. 脚本检查

### 3.1 audit_readme.py
- [ ] UTF-8 编码声明
- [ ] 平台检测代码
- [ ] 异常处理
- [ ] pathlib 处理路径
- [ ] 36 项检查项覆盖 specs.md
- [ ] 评分标准符合 specs.md
- [ ] 违规检测逻辑正确
- [ ] 返回码正确（0=通过，1=失败）

### 3.2 create_readme.py
- [ ] UTF-8 编码声明
- [ ] 平台检测代码
- [ ] 异常处理
- [ ] 支持多语言（en, zh-CN）
- [ ] 生成的模板符合 specs.md 标准模板
- [ ] 参数验证逻辑正确

## 4. 参考文档检查

### 4.1 specs.md
- [ ] 版本号 v2.0.0
- [ ] 基本属性标准完整（2.1-2.5）
- [ ] 核心内容结构完整（3.1-3.8）
- [ ] 严格边界完整（4.1-4.6）
- [ ] 加分项完整（5.1-5.5）
- [ ] 自检清单完整（6.1-6.5）
- [ ] 快速模板示例正确
- [ ] 目录结构正确

### 4.2 specs-audit.md
- [ ] 版本号 v2.0.0
- [ ] 36 项检查项列表完整
- [ ] 评分标准正确
- [ ] 报告格式正确
- [ ] 审计流程正确

### 4.3 specs-closure-checklist.md
- [ ] 版本号 v2.0.0
- [ ] 闭环验证清单完整
- [ ] 测试验证要求明确

## 5. 测试验证

- [ ] audit_readme.py 可正常执行
- [ ] create_readme.py 可正常执行
- [ ] 测试用例执行通过（退出码为 0）
- [ ] 审计报告格式正确

## 6. 评分标准验证

| 类别 | 分值 | 检查项 |
|------|------|--------|
| 基本属性 | 20 | 5 |
| 核心内容结构 | 45 | 15 |
| 严格边界 | 20 | 6 |
| 加分项 | 10 | 5 |
| 自检清单 | 5 | 5 |
| **总计** | **100** | **36** |

### 6.1 通过标准
- [ ] 审计得分达到 85/100 以上
- [ ] 无失败项（FAIL）
- [ ] 无严格边界违规
- [ ] 自检清单通过至少 3/5

### 6.2 评级标准
- [ ] 优秀 (A): 95-100 分
- [ ] 良好 (B): 85-94 分
- [ ] 一般 (C): 70-84 分
- [ ] 需改进 (D): 50-69 分
- [ ] 不合格 (F): 0-49 分

## 7. 文档质量检查

- [ ] 无语法错误
- [ ] 无损坏链接
- [ ] 无过时内容
- [ ] 无冗长无关内容
- [ ] 无内部信息泄露
- [ ] 格式统一（GFM）

## 8. 版本管理

- [ ] CHANGELOG.md 更新
- [ ] 版本号一致性（SKILL.md, specs.md, specs-audit.md）
- [ ] 变更记录完整

## 9. 审计技能自身检查（自审）

使用 audit_readme.py 审计本技能自身的 README.md：

```bash
python scripts/audit_readme.py README.md
```

- [ ] 自审得分 >= 85
- [ ] 无违规项
- [ ] 自检清单 >= 3/5

## 10. 最终确认

- [ ] 所有 TODO 项已完成
- [ ] 所有检查项已通过
- [ ] 文档已更新
- [ ] 版本已发布
- [ ] 变更已记录

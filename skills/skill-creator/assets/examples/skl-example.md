# SKILL.md 示例

> **说明**：这是一个完整的 SKILL.md 示例，展示如何正确编写技能文档。

---

## 📋 完整示例

```markdown
---
name: weather-report
description: "WHEN 用户说'查询天气'、'今天天气怎么样'、'天气预报' THEN 获取指定城市的实时天气信息并生成详细报告"
version: 2.1.0
license: Apache-2.0
platforms: [windows, linux, macos]

metadata:
  hermes:
    tags: [weather, api, utility, daily]
    category: utility
    difficulty: easy
    requires_toolsets: [python_executor, web_search, http_client]
    related_skills: [news-summary, calendar-reminder]
---

# 天气查询技能

## When to Use
- 用户说"查询天气"、"今天天气怎么样"、"天气预报"、"天气情况"时
- 需要获取指定城市的实时天气信息时
- **不适用**：需要历史天气数据或长期气候分析时（请使用专业气象服务）

## Overview
提供实时天气查询服务，支持全球主要城市，返回温度、湿度、天气状况、风力、紫外线指数等详细信息，并给出出行建议。

## Step-by-Step Instructions
1. 读取用户输入的城市名称（默认使用当前定位）
2. 验证城市名称格式正确性
3. 调用天气 API 获取实时数据
4. 解析 API 返回结果
5. 生成结构化天气报告
6. 输出报告并给出出行建议

## ⚠️ CRITICAL: Constraints & Boundaries
- **必须** 使用可靠的天气 API 数据源
- **必须** 在报告中注明数据更新时间
- **禁止** 提供未经验证的天气信息
- **禁止** 预测超过 7 天的天气（API 限制）
- **约束** 仅支持中文城市名称或拼音
- **约束** 网络不可用时无法获取数据

## Verification
- 操作返回码为 0（成功）
- 输出包含城市名称、温度、天气状况
- API 调用成功且数据更新时间在 10 分钟内
- 无错误信息输出

## Script Reference

| 脚本名 | 功能 | 示例命令 |
|--------|------|----------|
| `weather_api.py` | 调用天气 API 获取数据 | `python scripts/weather_api.py --city 北京` |
| `report_generator.py` | 生成天气报告 | `python scripts/report_generator.py --data weather.json` |
| `main.py` | 主入口脚本 | `python scripts/main.py --city 上海 --format markdown` |

## Resources
- [API 文档](references/api-documentation.md)
- [支持城市列表](references/supported-cities.md)
- [错误码说明](references/error-codes.md)
- [技能规范（唯一真理源）](references/specs.md)

## Follow-Up
- 是否需要查询其他城市的天气？
- 是否需要设置天气提醒？
</markdown>

---

## 📊 示例解析

### 1. 关键要素

| 要素 | 示例内容 | 说明 |
|------|----------|------|
| **触发条件** | "查询天气"、"今天天气怎么样" | 明确的触发关键词 |
| **核心功能** | 获取实时天气信息 | 结果导向的描述 |
| **执行步骤** | 6 步，均以动词开头 | 清晰的操作流程 |
| **边界约束** | API 限制、城市名称格式 | 明确的使用限制 |
| **验收标准** | 返回码、数据完整性 | 可量化的验证标准 |

### 2. 设计亮点

#### ✅ WHEN...THEN 格式
```
description: "WHEN 用户说'查询天气'、'今天天气怎么样'、'天气预报' THEN 获取指定城市的实时天气信息并生成详细报告"
```

#### ✅ 动词开头的步骤
```
1. 读取用户输入的城市名称（默认使用当前定位）
2. 验证城市名称格式正确性
3. 调用天气 API 获取实时数据
...
```

#### ✅ 清晰的约束边界
```
- **必须** 使用可靠的天气 API 数据源
- **禁止** 提供未经验证的天气信息
- **约束** 仅支持中文城市名称或拼音
```

#### ✅ 可量化的验证标准
```
- 操作返回码为 0（成功）
- 输出包含城市名称、温度、天气状况
- API 调用成功且数据更新时间在 10 分钟内
```

---

## 🧪 示例验证

如果使用 `audit_engine.py` 审计此示例，应该获得：

```
🔍 开始审计 SKILL: weather-report
✅ 通过项:
   - SKILL.md 文件存在
   - 标准目录存在: scripts/
   - 标准目录存在: references/
   - Front Matter: name 符合 kebab-case 英文且不超过 64 字符
   - Front Matter: description 使用 WHEN...THEN 格式且包含中文
   - ✓ 包含必需章节 '## When to Use'
   - ✓ 包含必需章节 '## Step-by-Step Instructions'
   - ✓ 包含必需章节 '## ⚠️ CRITICAL: Constraints & Boundaries'
   - ✓ 包含必需章节 '## Verification'
   - ✓ Step-by-Step Instructions 每步均以动词开头
   - ✓ 使用相对路径引用
   - ✓ Resources 包含 Skill Protocol 链接
   
最终得分: 100/100
✅ 闭环验证通过！
```

---

## 💡 编写建议

1. **保持真实**：示例应反映实际功能，不要虚构不存在的能力
2. **语言简洁**：避免冗长描述，每个章节突出重点
3. **标准一致**：遵循组织协议规范
4. **可验证性**：Verification 章节必须可量化、可测试

---

**最后更新**: 2026-04-26  
**参考**: [技能规范（唯一真理源）](specs.md)
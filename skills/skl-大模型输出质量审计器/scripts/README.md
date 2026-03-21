# Scripts

此 Skill 为 **Prompt 驱动型**，无需 Python 脚本执行。

## 执行方式

审计逻辑由 LLM 根据 SKILL.md 中的 Workflow 直接执行：

| 步骤 | 说明 |
|:---|:---|
| Parse | 读取待审计内容 |
| Evaluate | 执行 A/B/C 三维度检查 |
| Score | 计算总分 |
| Report | 生成审计报告 |

## SSOT

审计标准参考：[CBS-大模型输出质量审计标准](../../rules/baselines/大模型规范/CBS-大模型输出质量审计标准.md)

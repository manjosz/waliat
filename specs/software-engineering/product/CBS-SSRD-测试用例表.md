---
name: ssrd-test-case-standard
description: 定义具体的测试步骤与预期结果，确保测试执行的标准化。
license: Apache-2.0
compatibility: waliat-codex current standard
metadata:
  version: 2.0
  author: QA Engineer
---

# SSRD 测试用例表 (SSRD Test Case Table) v2.0

> **定位**: 定义具体的测试步骤与预期结果，确保测试执行的标准化。
> **适用范围**: 功能测试、集成测试用例编写。



## 1. 角色定义 (Role Definition)

### 1.1 QA Engineer (测试工程师)
- **职责**: 设计覆盖率高、逻辑严密的测试用例。
- **能力**: 具备边界思维，能够设计异常场景 (Negative Testing)。
- **Input**: 测试计划, PRD, 接口文档。
- **Output**: 测试用例集 (Test Suite)。

---

## 2. 强制约束 (Mandatory Constraints)

### 2.1 核心模型 (P-S-E-P Model)
所有测试用例必须遵循 **P-S-E-P** 模型：
1.  **Pre-condition (前置条件)**: 测试执行前的环境状态（如“用户已登录”、“购物车有商品”）。
2.  **Steps (步骤)**: 明确、原子化的操作步骤（必须编号 1, 2, 3）。
3.  **Expected Result (预期结果)**: 可观测的、唯一的验证点（如“弹出 'Success' 提示框”）。
4.  **Post-condition (后置条件)**: 测试执行后的环境清理或状态确认（如“数据库回滚”、“用户自动登出”），确保用例独立性。

### 2.2 质量约束
1.  **可复现性**: 步骤必须详尽到“傻瓜式”，任何人按步骤执行应得到相同结果。
2.  **测试数据**: 必须明确指定使用的测试数据（如 "User: admin/123456"），严禁使用 "任意数据"。
3.  **Sad Path (异常测试)**: 每个功能点必须包含至少一个异常场景（如“断网”、“输入非法字符”）。
4.  **专业边界**: 严禁包含代码调试步骤（如“查看 Logcat 日志”），QA 关注黑盒/灰盒表现。

---

## 3. 验收标准 (Scorecard)

| 维度 | 权重 | 检查项 |
| :--- | :--- | :--- |
| **结构完整性** | 30% | - [ ] 是否包含 P-S-E 三要素？ |
| **步骤清晰度** | 30% | - [ ] 步骤是否编号？<br>- [ ] 是否无歧义？ |
| **预期结果** | 20% | - [ ] 结果是否具体可测（非“操作成功”）？ |
| **覆盖率** | 20% | - [ ] 是否包含 Sad Path？ |

> **Pass Line**: 遵循 [CBS-大模型产物审计]. 预期结果模糊 (e.g. "it works") 为 Fatal Error。

## 4. 版本管理
- **v2.1** (2026-01-31): 升级为 P-S-E-P 模型，新增 Post-condition 和测试数据约束。
- **v2.0** (2026-01-30): 架构升级，符合 本工程标准。
- **v1.0**: 初始版本。

---

## Appendix: 输出模板 (Output Template)

> **Note**: 文档编写者必须严格遵循以下 Markdown 结构，必须严格遵循以下 Markdown 结构，并将其保存至 `ProjectAssets/其他杂项/test-plans/`。

# 测试用例文档 (Test Case) - [模块名称]

| ID | Title | Priority | Pre-condition | Steps | Expected Result |
| :--- | :--- | :--- | :--- | :--- | :--- |
| TC-001 | User Login Success | P0 | User exists in DB | 1. Open login page<br>2. Enter valid user/pass<br>3. Click Login | Redirect to Dashboard. |
| TC-002 | Login Fail (Password) | P1 | User exists | 1. Enter valid user<br>2. Enter wrong pass<br>3. Click Login | Show error "Invalid Credentials". |




---
name: ssrd-api-spec-standard
description: 定义 API 接口的设计与文档标准，确保前后端协作一致性。
license: Apache-2.0
compatibility: waliat-codex current standard
metadata:
  version: 2.0
  author: API Designer
---

# SSRD 接口设计说明书 (SSRD API Design Document) v2.0

> **定位**: 定义 API 接口的设计与文档标准，确保前后端协作一致性。
> **适用范围**: 所有系统间接口、前后端接口定义。



## 1. 角色定义 (Role Definition)

### 1.1 API Designer (接口设计师)
- **职责**: 定义接口路径、参数、响应及错误码。
- **能力**: 熟悉 RESTful/RPC 规范，具备契约优先 (Contract-First) 思维。
- **Input**: 业务流程图、UI 原型、数据字典。
- **Output**: API 接口文档 (OpenAPI/Swagger Spec)。

---

## 2. 强制约束 (Mandatory Constraints)

### 2.1 核心模型 (R-R-E Model)
所有 API 必须遵循 **R-R-E** 模型：
1.  **Request (请求)**: Method (GET/POST/...), URL Path, Headers, Query/Body Params。
2.  **Response (响应)**: HTTP Status Code, Body Structure (Schema)。
3.  **Errors (错误处理)**: 具体的 Business Error Codes 与含义。

### 2.2 质量约束
1.  **RESTful/RPC 明确**: 必须明确声明采用哪种风格，并保持一致。
2.  **示例强制**: 每个接口必须包含 Request 和 Response 的具体 JSON 示例（不能只有 Schema）。
3.  **Sad Path (异常流)**: 必须定义 4xx/5xx 场景（如 401 Unauthorized, 429 Too Many Requests）。
4.  **幂等性 (Idempotency)**: 必须明确哪些接口是幂等的（如 GET, PUT, DELETE），哪些不是（如 POST）。
5.  **分页标准**: 列表类接口必须定义分页策略（Page/Size 或 Cursor），严禁全量返回。

### 2.3 专业性与边界控制 (Professionalism & Boundary Control)
1.  **Role Immersion (角色沉浸)**:
    -   **API Designer**: 必须具备“契约优先”思维，不仅定义字段，还要定义字段的约束（MaxLen, Regex, Required）。
    -   **Security Mindset**: 必须在设计阶段考虑安全（HTTPS, Auth, Rate Limit, CORS）。
2.  **Boundary Cleaning (边界清洗)**:
    -   **No Implementation**: 严禁包含后端实现细节（如 "SQL Query", "Service Function Name"）。API 文档只关注接口契约。
    -   **No Frontend Logic**: 严禁包含前端 UI 逻辑（如 "Button Color", "Click Event"）。
3.  **Professional Completeness (专业补全)**:
    -   **Error Codes**: 必须提供全局唯一的业务错误码表，而不仅仅是 HTTP 状态码。
    -   **Versioning**: 必须明确 API 版本策略（如 URL Path Versioning `/v1/`）。

---

## 3. 验收标准 (Scorecard)

| 维度 | 权重 | 检查项 |
| :--- | :--- | :--- |
| **完整性** | 30% | - [ ] Method, URL, Params, Response 是否齐全？ |
| **示例质量** | 30% | - [ ] 是否包含 JSON 请求/响应示例？<br>- [ ] 示例是否合法 JSON？ |
| **错误处理** | 20% | - [ ] 是否列出了错误码？<br>- [ ] 状态码使用是否正确？ |
| **命名规范** | 20% | - [ ] URL 是否遵循 RESTful 规范（名词复数等）？ |

> **Pass Line**: 遵循 [CBS-大模型产物审计]. 无 JSON 示例或 URL 动词混用为 Fatal Error。

## 4. 版本管理
- **v2.0** (2026-01-30): 架构升级，符合 本工程标准。
- **v1.0**: 初始版本。

---

## Appendix: 输出模板 (Output Template)

> **Note**: 文档编写者必须严格遵循以下 Markdown 结构，必须严格遵循以下 Markdown 结构，并将其保存至 `ProjectAssets/架构设计原理/system/`。

# 接口规范文档 (API Specification) - [服务名称]

> **Base URL**: `/api/v1`
> **Protocol**: HTTP/REST

## 1. 鉴权 (Authentication)
- **Mechanism**: Bearer Token
- **Header**: `Authorization: Bearer <token>`

## 2. 接口列表 (Endpoints)

### 2.1 [Action Name]
- **Method**: `GET` / `POST`
- **Path**: `/users/{id}`
- **Description**: ...

**Request Parameters**:
| Name | Type | Required | Description |
| :--- | :--- | :--- | :--- |
| id | string | Yes | User ID |

**Request Body (JSON)**:
```json
{
  "name": "John"
}
```

**Success Response (200)**:
```json
{
  "id": "123",
  "status": "active"
}
```

**Error Responses**:
- `400 Bad Request`: Invalid input.
- `404 Not Found`: User not found.

## 3. 错误码表 (Error Codes)
| Code | Message | Description |
| :--- | :--- | :--- |
| 1001 | Invalid Token | ... |



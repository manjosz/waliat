---
tags: ['srs', 'streaming', 'server', 'api']
---

# HTTP API 接口

## 概述

`SrsHttpApi` 是 SRS 的 HTTP API 服务模块，提供 RESTful API 接口用于管理和监控服务器。

## API 架构

### 接口分类

```
┌─────────────────────────────────────────────────────┐
│                   SrsHttpApi                        │
│              (HTTP API 控制器)                      │
│                        │                            │
│    ┌───────────────────┼───────────────────┐        │
│    ▼                   ▼                   ▼        │
│  统计接口          管理接口          调试接口         │
│    │                   │                   │        │
│    ▼                   ▼                   ▼        │
│  /api/v1/stats    /api/v1/control    /api/v1/debug │
│  /api/v1/sessions /api/v1/reload     /api/v1/pprof │
│  /api/v1/version  /api/v1/metrics                  │
└─────────────────────────────────────────────────────┘
```

### 接口列表

#### 版本接口

| 方法 | 路径 | 说明 |
|------|------|------|
| GET | `/api/v1/version` | 获取服务器版本信息 |

**响应示例**：
```json
{
    "code": 0,
    "data": {
        "version": "5.0.0",
        "build": "2024-01-01",
        "branch": "master"
    }
}
```

#### 统计接口

| 方法 | 路径 | 说明 |
|------|------|------|
| GET | `/api/v1/stats` | 获取服务器统计信息 |
| GET | `/api/v1/sessions` | 获取会话列表 |
| GET | `/api/v1/sessions/{id}` | 获取指定会话信息 |
| DELETE | `/api/v1/sessions/{id}` | 断开指定会话 |

**统计信息响应**：
```json
{
    "code": 0,
    "data": {
        "connections": 100,
        "max_connections": 1000,
        "bandwidth": {
            "in": 1024000,
            "out": 2048000
        },
        "streams": {
            "total": 10,
            "publish": 2,
            "play": 8
        }
    }
}
```

#### 管理接口

| 方法 | 路径 | 说明 |
|------|------|------|
| POST | `/api/v1/reload` | 热重载配置 |
| POST | `/api/v1/shutdown` | 优雅关闭服务器 |
| POST | `/api/v1/metrics` | 获取监控指标 |

**重载响应**：
```json
{
    "code": 0,
    "data": {
        "message": "reload success"
    }
}
```

#### 调试接口

| 方法 | 路径 | 说明 |
|------|------|------|
| GET | `/api/v1/debug/pprof` | 获取性能分析数据 |
| GET | `/api/v1/debug/leaks` | 检查内存泄漏 |
| GET | `/api/v1/debug/stacks` | 获取线程堆栈 |

## 工作流程

```
HTTP 请求 → 路由匹配 → 参数解析 → 业务处理 → 返回响应
```

### 路由匹配

```cpp
virtual srs_error_t serve_http(ISrsHttpMessage *req, ISrsHttpResponseWriter *w);
```

### 参数解析

支持的参数类型：
- 查询参数（Query Parameters）
- 路径参数（Path Parameters）
- 请求体（Request Body）

### 响应格式

统一的 JSON 响应格式：
```json
{
    "code": 0,
    "data": {...},
    "message": "success"
}
```

**错误响应**：
```json
{
    "code": -1,
    "data": null,
    "message": "error message"
}
```

## 安全特性

### 访问控制

支持配置允许访问 API 的 IP 地址列表：

```conf
http_server {
    http_api {
        enabled on;
        allow_ips 127.0.0.1;
        allow_ips 192.168.1.0/24;
    }
}
```

### API 密钥

支持配置 API 访问密钥：

```conf
http_server {
    http_api {
        enabled on;
        api_key secret-key;
    }
}
```

## 配置示例

```conf
http_server {
    enabled on;
    listen 8080;
    
    http_api {
        enabled on;
        allow_ips 127.0.0.1;
        allow_ips 10.0.0.0/8;
        api_key my-secret-key;
    }
}
```

## 设计要点

1. **RESTful 设计**：遵循 REST 设计原则
2. **统一响应**：统一的 JSON 响应格式
3. **安全防护**：IP 白名单和 API 密钥保护
4. **可扩展性**：支持添加自定义 API 接口
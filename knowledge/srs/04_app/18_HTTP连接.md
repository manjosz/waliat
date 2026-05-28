---
tags: ['srs', 'streaming', 'server']
---

# 418 HTTP 连接

> 对应源码：`src/app/srs_app_http_conn.hpp`

## 1. 模块概述

HTTP 连接模块实现了 SRS 中的 HTTP 请求处理流程，包括 HTTP 解析、路由分发、CORS 跨域处理、认证和连接管理。它是 SRS HTTP API、HTTP-FLV 流媒体、HLS/DASH 静态文件服务的基础。

## 2. 核心类

### ISrsHttpConnOwner

HTTP 连接所有者接口，定义连接生命周期回调：

```cpp
class ISrsHttpConnOwner {
    virtual srs_error_t on_start() = 0;                                    // 连接启动
    virtual srs_error_t on_http_message(ISrsHttpMessage *r,                // 处理 HTTP 消息
                                        SrsHttpResponseWriter *w) = 0;
    virtual srs_error_t on_message_done(ISrsHttpMessage *r,                // 消息处理完成
                                        SrsHttpResponseWriter *w) = 0;
    virtual srs_error_t on_conn_done(srs_error_t r0) = 0;                 // 连接关闭
};
```

### SrsHttpConn

HTTP 连接主类，继承 4 个接口：

```cpp
class SrsHttpConn : public ISrsConnection,       // 连接管理
                    public ISrsStartable,         // 启动控制
                    public ISrsCoroutineHandler,  // 协程处理
                    public ISrsExpire             // 过期检测
```

**成员变量**：
- `parser_` — HTTP 请求解析器
- `http_mux_` — HTTP 路由分发器
- `cors_` — CORS 跨域处理器
- `auth_` — HTTP 认证处理器
- `handler_` — 连接所有者
- `skt_` — 读写套接字
- `trd_` — 协程
- `ip_` / `port_` — 客户端地址
- `delta_` — 网络统计
- `create_time_` — 创建时间

**关键方法**：

| 方法 | 说明 |
|------|------|
| `start()` | 启动连接协程 |
| `cycle()` → `do_cycle()` | 协程主循环：读取 → 解析 → 处理 |
| `process_request()` | 处理单个 HTTP 请求 |
| `set_crossdomain_enabled()` | 启用/禁用 CORS |
| `set_auth_enabled()` | 启用/禁用认证 |
| `set_jsonp()` | 启用/禁用 JSONP |
| `expire()` | 连接过期处理 |

**请求处理流程**：

```
SrsHttpConn::do_cycle()
  │
  ▼
SrsHttpParser 解析 HTTP 请求
  │
  ▼
CORS 预检处理 (SrsHttpCorsMux)
  │
  ▼
认证检查 (SrsHttpAuthMux)
  │
  ▼
路由分发 (ISrsHttpServeMux)
  │
  ├── /api/v1/   → SrsHttpApiHandler
  ├── *.flv      → SrsHttpStreamHandler
  ├── *.m3u8     → SrsHttpStaticHandler
  └── ...
  │
  ▼
handler->on_http_message(r, w)
```

### SrsHttpxConn

HTTP/HTTPS 连接封装，委托给 `SrsHttpConn`：

```cpp
class SrsHttpxConn : public ISrsConnection,
                     public ISrsStartable,
                     public ISrsHttpConnOwner,
                     public ISrsReloadHandler {
    ISrsResourceManager *manager_;
    ISrsProtocolReadWriter *io_;
    SrsSslConnection *ssl_;      // SSL 连接（HTTPS）
    SrsHttpConn *conn_;          // 实际 HTTP 连接
    bool enable_stat_;           // 是否启用统计
    const std::string ssl_key_file_;   // SSL 私钥文件
    const std::string ssl_cert_file_;  // SSL 证书文件

    srs_error_t pop_message(ISrsHttpMessage **preq);  // 弹出已解析的 HTTP 消息
};
```

**设计意图**：`SrsHttpxConn` 是对 `SrsHttpConn` 的包装，增加了 SSL 支持和资源管理。HTTP-FLV 流媒体连接使用 `pop_message()` 直接获取已解析的 HTTP 请求，而不走完整处理流程。

### SrsHttpServer

HTTP 服务器，聚合静态文件服务和流媒体服务：

```cpp
class SrsHttpServer : public ISrsHttpServeMux {
    SrsServer *server_;
    SrsHttpStaticServer *http_static_;   // 静态文件服务
    SrsHttpStreamServer *http_stream_;   // 流媒体服务

    virtual srs_error_t handle(std::string pattern, ISrsHttpHandler *handler);
    virtual srs_error_t serve_http(ISrsHttpResponseWriter *w, ISrsHttpMessage *r);
    virtual srs_error_t http_mount(ISrsRequest *r);     // 挂载 HTTP 流
    virtual void http_unmount(ISrsRequest *r);           // 卸载 HTTP 流
};
```

## 3. 类关系图

```
ISrsHttpConnOwner (接口)
  ↑                    ↑
  │                    │
SrsHttpxConn ──→ SrsHttpConn → ISrsHttpServeMux
                    ↑
                    │
              SrsHttpServer ──→ SrsHttpStaticServer
                             ──→ SrsHttpStreamServer
```

## 4. 相关文档

- 310_HTTP连接.md — Protocol 层 HTTP 连接（`srs_protocol_http_conn.hpp`）
- 311_HTTP栈.md — Protocol 层 HTTP 路由
- 06_HTTP接口与回调.md — HTTP API 详解
- 11_HTTP协议与流媒体.md — HTTP 流媒体协议

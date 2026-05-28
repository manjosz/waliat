---
tags: ['srs', 'streaming', 'server', 'api']
---

# SRS HTTP接口与回调

> **版本**: v1.0  
> **更新日期**: 2026-04-20  
> **适用版本**: SRS 最新版  
> **相关源码**: src/app/srs_app_http_api.cpp, src/app/srs_app_http.cpp

---

## 1. SRS HTTP 服务概述

### 1.1 HTTP 服务类型

SRS 提供多种 HTTP 服务：

| 服务 | 端口 | 作用 |
|------|------|------|
| **HTTP API** | 1985 | 管理接口 |
| **HTTP Stream** | 8080 | HTTP-FLV/HLS 播放 |
| **HTTP Server** | 8080 | 静态文件服务 |

---

## 2. HTTP API 接口

### 2.1 API 基础路径

所有 API 以 `/api/v1` 开头

### 2.2 获取版本

```http
GET /api/v1/versions
```

**响应**:
```json
{
    "code": 0,
    "server": "srs-server",
    "version": "4.0.133"
}
```

### 2.3 获取流信息

```http
GET /api/v1/streams
```

**响应**:
```json
{
    "code": 0,
    "streams": [
        {
            "url": "/live/livestream",
            "name": "livestream",
            "vhost": "__defaultVhost__",
            "app": "live",
            "publish": {
                "active": true,
                "cid": "xxx"
            },
            "clients": 2
        }
    ]
}
```

### 2.4 获取客户端信息

```http
GET /api/v1/clients
```

### 2.5 踢人

```http
DELETE /api/v1/clients/:id
```

### 2.6 关闭流

```http
DELETE /api/v1/streams/:url
```

---

## 3. HTTP 回调 (Hooks)

### 3.1 回调事件

SRS 支持多种回调事件：

| 事件 | 说明 | 触发时机 |
|------|------|----------|
| `on_connect` | 连接 | 客户端连接时 |
| `on_close` | 断开 | 客户端断开时 |
| `on_publish` | 推流 | 推流开始时 |
| `on_unpublish` | 停推 | 推流结束时 |
| `on_play` | 播放 | 播放开始时 |
| `on_stop` | 停播 | 播放结束时 |
| `on_dvr` | 录制 | 录制完成时 |

### 3.2 回调配置

```conf
# conf/http_hooks.conf
vhost __defaultVhost__ {
    http_hooks {
        enabled         on;
        on_connect      http://127.0.0.1:8080/api/on_connect;
        on_close        http://127.0.0.1:8080/api/on_close;
        on_publish      http://127.0.0.1:8080/api/on_publish;
        on_unpublish    http://127.0.0.1:8080/api/on_unpublish;
        on_play         http://127.0.0.1:8080/api/on_play;
        on_stop         http://127.0.0.1:8080/api/on_stop;
    }
}
```

### 3.3 回调请求格式

```http
POST http://your-server/api/on_publish
Content-Type: application/json

{
    "action": "on_publish",
    "client_id": "xxx",
    "ip": "192.168.1.100",
    "vhost": "__defaultVhost__",
    "app": "live",
    "stream": "livestream",
    "param": ""
}
```

### 3.4 回调响应

**成功响应**:
```json
{
    "code": 0,
    "data": "ok"
}
```

**拒绝响应**:
```json
{
    "code": 1,
    "data": "auth failed"
}
```

---

## 4. HTTP-FLV 播放

### 4.1 播放地址

```
http://server:8080/live/livestream.flv
```

### 4.2 实现原理

```
HTTP 请求 /live/livestream.flv
  ↓
SrsHttpFlvConnection 处理
  ↓
创建 SrsConsumer
  ↓
从 Source 获取数据
  ↓
封装成 FLV Tag
  ↓
通过 HTTP Chunked 发送
```

### 4.3 FLV 流格式

```
HTTP Response:
HTTP/1.1 200 OK
Content-Type: video/x-flv

[FLV Header]
[Previous Tag Size 0]
[Tag 1 (Video Keyframe)]
[Previous Tag Size]
[Tag 2 (Audio)]
[Previous Tag Size]
...
```

---

## 5. 热重载

### 5.1 什么是热重载

热重载允许修改配置后，不重启 SRS 即可生效。

### 5.2 触发热重载

```http
POST /api/v1/reload
```

或使用信号：
```bash
kill -1 <srs-pid>
```

### 5.3 可热重载配置

- ✅ vhost
- ✅ hls
- ✅ dvr
- ✅ http_hooks
- ⚠️ listen (需重启)

---

## 6. SRS HTTP 实现

### 6.1 核心类

| 类 | 作用 |
|----|------|
| `SrsHttpServer` | HTTP 服务器 |
| `SrsHttpServeMux` | 路由分发 |
| `SrsHttpApi` | API 处理 |
| `SrsHttpFlvConnection` | HTTP-FLV 连接 |

### 6.2 请求处理流程

```
HTTP 请求到达
  ↓
SrsServer::accept()
  ↓
创建 SrsHttpConn
  ↓
创建协程处理
  ↓
解析 HTTP 请求
  ↓
路由分发 (SrsHttpServeMux)
  ↓
调用对应的 Handler
  ↓
返回 HTTP 响应
```

---

## 7. 知识检查清单

学习完本文档后，您应该能够：

- [ ] 知道 SRS 提供的 HTTP 服务类型
- [ ] 会使用常用的 HTTP API
- [ ] 理解 HTTP 回调机制
- [ ] 配置回调事件
- [ ] 理解 HTTP-FLV 的实现原理
- [ ] 知道如何热重载配置
- [ ] 理解 SRS HTTP 服务的工作流程

---

## 8. 下一步

- 如果想理解设计模式 → [07_架构设计模式.md](./07_架构设计模式.md)
- 如果想理解性能优化 → [08_性能优化技术.md](./08_性能优化技术.md)
- 如果想理解 HTTP 流媒体 → [11_HTTP协议与流媒体.md](./11_HTTP协议与流媒体.md)

---

**文档版本**: v1.0  
**更新日期**: 2026-04-20  
**维护者**: SRS 学习文档项目组

---

*祝您学习愉快！🚀

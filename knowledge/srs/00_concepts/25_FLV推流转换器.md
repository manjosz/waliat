---
tags: ['srs', 'streaming', 'server']
---

# 27 FLV 推流转换器

> 对应源码：`src/app/srs_app_caster_flv.hpp`

## 1. 模块概述

FLV 推流转换器（Stream Caster）允许通过 HTTP POST 方式将 FLV 流推送到 SRS，类似于 Nginx 的 `rtmp_push`，但使用 HTTP 协议。

## 2. 核心类

### SrsHttpFlvListener

HTTP 监听器，用于接收 HTTP POST 请求：

```cpp
class SrsHttpFlvListener : public ISrsTcpHandler, public ISrsListener {
    SrsTcpListener *listener_;
    SrsAppCasterFlv *caster_;
    
public:
    srs_error_t initialize(SrsConfDirective *c);
    virtual srs_error_t listen();
    virtual srs_error_t on_tcp_client(ISrsListener *listener, srs_netfd_t stfd);
};
```

### SrsAppCasterFlv

FLV 推流转换器主类：

```cpp
class SrsAppCasterFlv : public ISrsTcpHandler, public ISrsResourceManager, public ISrsHttpHandler {
    std::string output_;                    // 输出地址
    SrsHttpServeMux *http_mux_;           // HTTP 多路复用器
    std::vector<ISrsConnection *> conns_;  // 连接列表
    SrsResourceManager *manager_;           // 资源管理器
    
public:
    virtual srs_error_t initialize(SrsConfDirective *c);
    virtual srs_error_t on_tcp_client(ISrsListener *listener, srs_netfd_t stfd);
    virtual void remove(ISrsResource *c);
    virtual srs_error_t serve_http(ISrsHttpResponseWriter *w, ISrsHttpMessage *r);
};
```

### SrsDynamicHttpConn

动态 HTTP 连接，代理 FLV 流到 RTMP：

```cpp
class SrsDynamicHttpConn : public ISrsConnection, public ISrsStartable, 
                          public ISrsHttpConnOwner, public ISrsReloadHandler {
    ISrsResourceManager *manager_;
    std::string output_;
    SrsPithyPrint *pprint_;
    SrsSimpleRtmpClient *sdk_;         // RTMP 客户端
    SrsTcpConnection *skt_;             // TCP 连接
    SrsHttpConn *conn_;                // HTTP 连接
    
public:
    virtual srs_error_t proxy(ISrsHttpResponseWriter *w, ISrsHttpMessage *r, std::string o);
    virtual srs_error_t on_start();
    virtual srs_error_t on_http_message(ISrsHttpMessage *r, SrsHttpResponseWriter *w);
};
```

### SrsHttpFileReader

HTTP 文件读取器，将 HTTP POST 流当作文件读取：

```cpp
class SrsHttpFileReader : public SrsFileReader {
    ISrsHttpResponseReader *http_;
    // ... 实现文件读取接口
};
```

## 3. 工作流程

```
HTTP POST /flv push
    ↓
SrsHttpFlvListener 监听
    ↓
SrsAppCasterFlv 创建连接
    ↓
SrsDynamicHttpConn 接收 FLV
    ↓
SrsFlvDecoder 解码 FLV
    ↓
SrsSimpleRtmpClient 推送 RTMP
    ↓
SrsLiveSource 发布
```

## 4. 配置示例

```nginx
# conf/docker.conf
vhost __defaultVhost__ {
    # FLV 推流转换器配置
    http_static {
        enabled on;
        # ... 其他配置
    }
}
```

## 5. 使用场景

- **CDN 回源**：CDN 边缘节点通过 HTTP 回源
- **低延迟推流**：HTTP 推流延迟低于 RTMP
- **跨防火墙**：HTTP 端口更容易穿越防火墙
- **移动端推流**：移动端更容易实现 HTTP 推流

## 6. 与 RTMP 推流对比

| 特性 | RTMP 推流 | HTTP-FLV 推流 |
|------|----------|---------------|
| 协议 | RTMP | HTTP POST |
| 端口 | 1935 | 80/8080 |
| 防火墙 | 需开放 | 通常开放 |
| 延迟 | 较高 | 较低 |
| SDK | Flash/AAC | 通用 HTTP |

---

*对应源码文件：srs_app_caster_flv.hpp*

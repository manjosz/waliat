---
tags: ['srs', 'streaming', 'server']
---

# Edge 边缘服务器

## 概述

`SrsEdge` 是 SRS 的边缘服务器模块，实现 Origin-Edge 架构，支持从源站拉流（Play Edge）和向源站推流（Publish Edge）。边缘服务器可减轻源站压力，实现负载均衡和就近访问。

## 核心架构

### 组件层次

```
┌─────────────────────────────────────────────────────────────────────┐
│                        Edge Server                                  │
│                                                                     │
│  ┌──────────────────────────┐    ┌──────────────────────────┐       │
│  │       Play Edge          │    │     Publish Edge         │       │
│  │  (从源站拉流给客户端)     │    │   (从客户端推流到源站)    │       │
│  └───────────┬──────────────┘    └───────────┬──────────────┘       │
│              │                               │                      │
│              ▼                               ▼                      │
│  ┌──────────────────────────┐    ┌──────────────────────────┐       │
│  │    SrsEdgeIngester       │    │   SrsEdgeForwarder       │       │
│  │   (协程: 拉流任务)        │    │   (协程: 推流任务)        │       │
│  └───────────┬──────────────┘    └───────────┬──────────────┘       │
│              │                               │                      │
│              ▼                               ▼                      │
│  ┌──────────────────────────┐    ┌──────────────────────────┐       │
│  │    SrsEdgeUpstream       │    │   SrsSimpleRtmpClient    │       │
│  │   (上游连接抽象)          │    │     (RTMP客户端)          │       │
│  └───────────┬──────────────┘    └──────────────────────────┘       │
│              │                                                      │
│    ┌─────────┴─────────┐                                            │
│    ▼                   ▼                                            │
│  RTMP              HTTP-FLV                                         │
│  Upstream          Upstream                                         │
└─────────────────────────────────────────────────────────────────────┘
```

### 状态机

**Edge 状态**（自动机）：

| 状态 | 值 | 说明 |
|------|-----|------|
| `SrsEdgeStateInit` | 0 | 初始状态 |
| `SrsEdgeStatePlay` | 100 | Play Edge 播放中 |
| `SrsEdgeStateIngestConnected` | 101 | 拉流连接已建立 |
| `SrsEdgeStatePublish` | 200 | Publish Edge 推流中 |
| `SrsEdgeStateIngestStopping` | 300 | 停止拉流中 |

**User 状态**（手动机）：

| 状态 | 值 | 说明 |
|------|-----|------|
| `SrsEdgeUserStateInit` | 0 | 初始状态 |
| `SrsEdgeUserStateReloading` | 100 | 重载中 |

## 核心类职责

| 类名 | 职责 |
|------|------|
| `SrsPlayEdge` | Play Edge 控制器，管理客户端播放和源站拉流 |
| `SrsPublishEdge` | Publish Edge 控制器，管理客户端推流和源站转发 |
| `SrsEdgeIngester` | 拉流协程处理器，从源站拉取 RTMP/HTTP-FLV |
| `SrsEdgeForwarder` | 推流协程处理器，向源站推送 RTMP |
| `SrsEdgeUpstream` | 上游连接抽象接口 |
| `SrsEdgeRtmpUpstream` | RTMP 协议上游 |
| `SrsEdgeFlvUpstream` | HTTP-FLV 协议上游 |

## Play Edge 工作流程

### 客户端播放

```cpp
class SrsPlayEdge
{
    SrsEdgeState state_;
    SrsEdgeIngester *ingester_;
    
    // 客户端开始播放
    virtual srs_error_t on_client_play();
    
    // 所有客户端停止播放
    virtual void on_all_client_stop();
    
    // 拉流成功
    virtual srs_error_t on_ingest_play();
};
```

### 拉流协程

```cpp
class SrsEdgeIngester : public ISrsCoroutineHandler
{
    SrsLiveSource *source_;
    SrsEdgeUpstream *upstream_;
    ISrsLbRoundRobin *lb_;  // 负载均衡器
    
    virtual srs_error_t cycle();
    virtual srs_error_t ingest(std::string &redirect);
};
```

**拉流流程**：
1. 客户端请求播放 → 触发 `on_client_play()`
2. 创建 `SrsEdgeIngester` 协程
3. 选择上游服务器（支持负载均衡）
4. 建立连接并开始拉流
5. 将拉取的数据注入 `SrsLiveSource`
6. 所有客户端停止 → 断开上游连接

## Publish Edge 工作流程

### 客户端推流

```cpp
class SrsPublishEdge
{
    SrsEdgeState state_;
    SrsEdgeForwarder *forwarder_;
    
    virtual bool can_publish();
    virtual srs_error_t on_client_publish();
    virtual srs_error_t on_proxy_publish(SrsRtmpCommonMessage *msg);
};
```

### 推流协程

```cpp
class SrsEdgeForwarder : public ISrsCoroutineHandler
{
    SrsSimpleRtmpClient *sdk_;
    SrsMessageQueue *queue_;   // 消息队列（线程安全）
    int send_error_code_;
    
    virtual srs_error_t cycle();
    virtual srs_error_t proxy(SrsRtmpCommonMessage *msg);
};
```

**推流流程**：
1. 客户端请求推流 → 触发 `on_client_publish()`
2. 创建 `SrsEdgeForwarder` 协程
3. 连接到源站服务器
4. 使用消息队列转发客户端消息
5. 客户端断开 → 停止转发并断开连接

## 上游协议支持

### RTMP 上游

```cpp
class SrsEdgeRtmpUpstream : public SrsEdgeUpstream
{
    std::string redirect_;           // RTMP 302 重定向地址
    SrsSimpleRtmpClient *sdk_;
    std::string selected_ip_;
    int selected_port_;
};
```

### HTTP-FLV 上游

```cpp
class SrsEdgeFlvUpstream : public SrsEdgeUpstream
{
    std::string schema_;           // http 或 https
    SrsHttpClient *sdk_;
    SrsHttpFileReader *reader_;    // HTTP 文件读取器
    SrsFlvDecoder *decoder_;       // FLV 解码器
};
```

**特性**：
- 支持 HTTP 重定向（最多支持多级）
- 自动解码 FLV 为 RTMP 消息

## 负载均衡

```cpp
ISrsLbRoundRobin *lb_;  // 轮询负载均衡器
```

支持的负载均衡策略：
- 轮询（Round Robin）
- 支持多个源站地址配置
- 故障自动切换

## 线程安全

```cpp
// 单线程原则：一个 fd 只能由一个线程读写
// 发布服务线程调用 proxy()，边缘转发线程调用 cycle()
// 使用队列进行线程间通信
SrsMessageQueue *queue_;
```

## 设计要点

1. **Origin-Edge 分离**：解耦源站和边缘，支持水平扩展
2. **多协议支持**：同时支持 RTMP 和 HTTP-FLV 上游
3. **协程模型**：使用 ST 协程实现高效的并发处理
4. **线程安全**：通过消息队列保证多线程安全
5. **状态管理**：完善的状态机管理边缘状态转换
6. **故障恢复**：支持源站故障自动切换和重连
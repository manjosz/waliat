---
tags: ['srs', 'streaming', 'server', 'protocol']
---

﻿# SRS RTMP协议实现

> **版本**: v2.0  
> **更新日期**: 2026-04-21  
> **适用版本**: SRS 最新版  
> **相关源码**:
> - `src/protocol/srs_protocol_rtmp_stack.cpp/h` — RTMP 协议栈
> - `src/protocol/srs_protocol_rtmp_conn.cpp/h` — RTMP 连接
> - `src/protocol/srs_protocol_rtmp_handshake.cpp/h` — RTMP 握手
> - `src/protocol/srs_protocol_rtmp_msg_array.cpp/h` — RTMP 消息数组
> - `src/protocol/srs_protocol_amf0.cpp/h` — AMF0 编解码
> - `src/protocol/srs_protocol_format.cpp/h` — 格式解析
> - `src/protocol/srs_protocol_conn.cpp/h` — TCP 连接封装
> - `src/app/srs_app_recv_thread.cpp/h` — 接收线程

---

## 1. RTMP 协议简介

### 1.1 什么是 RTMP

**RTMP** (Real-Time Messaging Protocol) 是 Adobe 公司开发的流媒体协议，主要用于：
- 推流：编码器 → 服务器
- 播放：服务器 → 播放器

**特点**:
- ✅ 低延迟 (1-3秒)
- ✅ 支持音视频
- ✅ 支持消息交互
- ❌ 基于 TCP，有队头阻塞

### 1.2 RTMP 协议层次

```
┌─────────────────────────────────┐
│ RTMP Message Layer              │ ← 消息 (音视频/命令)
├─────────────────────────────────┤
│ RTMP Chunk Layer                │ ← 分块 (拆包/组包)
├─────────────────────────────────┤
│ TCP                             │ ← 传输层
└─────────────────────────────────┘
```

---

## 2. RTMP 握手流程

### 2.1 标准握手 (C0/C1/S0/S1/C2/S2)

```
客户端                    服务器
  │                        │
  │── C0 (1 byte) ───────>│  版本
  │── C1 (1536 bytes) ───>│  时间戳 + 随机
  │                        │
  │<── S0 (1 byte) ───────│  版本
  │<── S1 (1536 bytes) ───│  时间戳 + 随机
  │<── S2 (1536 bytes) ───│  时间戳 + 随机
  │                        │
  │── C2 (1536 bytes) ───>│  时间戳 + 随机
  │                        │
  │      握手完成          │
  │────────────────────────│
```

### 2.2 SRS 中的握手实现

```cpp
// src/protocol/srs_protocol_rtmp.cpp
srs_error_t SrsRtmpServer::handshake()
{
    // 1. 读取 C0+C1
    // 2. 发送 S0+S1+S2
    // 3. 读取 C2
    // 4. 完成
}
```

---

## 3. RTMP Chunking (分块)

### 3.1 为什么需要 Chunking

- **限制消息大小**，防止大消息占满连接
- **多路复用**，多个流可以交错发送
- **流量控制**，可以插入控制消息

### 3.2 Chunk 格式

```
┌─────────────────────────────────────────┐
│ Basic Header (1-3 bytes)                │
│  ├─ Chunk Type (2 bits)                 │
│  └─ Chunk Stream ID (6-31 bits)         │
├─────────────────────────────────────────┤
│ Message Header (0-11 bytes)             │
│  ├─ Timestamp (3-4 bytes)               │
│  ├─ Message Length (3 bytes)            │
│  ├─ Message Type (1 byte)               │
│  └─ Message Stream ID (4 bytes)         │
├─────────────────────────────────────────┤
│ Extended Timestamp (0-4 bytes)          │
├─────────────────────────────────────────┤
│ Chunk Data                              │
└─────────────────────────────────────────┘
```

### 3.3 Chunk 类型

| Type | Message Header | 用途 |
|------|----------------|------|
| 0 | 11 bytes | 新消息，完整头 |
| 1 | 7 bytes | 同一流，新时间戳 |
| 2 | 3 bytes | 同一流，时间戳增量 |
| 3 | 0 bytes | 同一流，继承头 |

---

## 4. RTMP 消息类型

### 4.1 协议控制消息

| Type ID | 消息 | 说明 |
|---------|------|------|
| 1 | Set Chunk Size | 协商块大小 |
| 2 | Abort | 终止消息 |
| 3 | Acknowledgement | 确认 |
| 4 | Window Acknowledgement Size | 窗口大小 |
| 5 | Set Peer Bandwidth | 带宽限制 |

### 4.2 用户控制消息

| Type ID | 消息 | 说明 |
|---------|------|------|
| 6 | User Control | 用户控制 |

### 4.3 数据消息

| Type ID | 消息 | 说明 |
|---------|------|------|
| 8 | Audio Message | 音频数据 |
| 9 | Video Message | 视频数据 |
| 18 | Data (AMF3) | 数据 (AMF3) |
| 15 | Data (AMF0) | 数据 (AMF0) |

### 4.4 命令消息

| Type ID | 消息 | 说明 |
|---------|------|------|
| 20 | Command (AMF0) | 命令 (AMF0) |
| 17 | Command (AMF3) | 命令 (AMF3) |

---

## 5. AMF 编码

### 5.1 AMF 数据类型

| Type | Marker | 说明 |
|------|--------|------|
| Number | 0x00 | 双精度浮点数 |
| Boolean | 0x01 | 布尔 |
| String | 0x02 | 字符串 |
| Object | 0x03 | 对象 |
| Null | 0x05 | null |
| Array | 0x08 | 数组 |
| Object End | 0x09 | 对象结束 |

---

## 6. RTMP 连接流程

### 6.1 connect 命令

```
客户端 → 服务器
┌─────────────────────────────────────────┐
│ Command Name: "connect"                  │
│ Transaction ID: 1                        │
│ Command Object: {                        │
│   "app": "live",                         │
│   "tcUrl": "rtmp://server/live",         │
│   ...                                    │
│ }                                        │
└─────────────────────────────────────────┘
```

### 6.2 _result 响应

```
服务器 → 客户端
┌─────────────────────────────────────────┐
│ Command Name: "_result"                  │
│ Transaction ID: 1                        │
│ Properties: {                            │
│   "fmsVer": "FMS/3,5,...",               │
│   "capabilities": ...                    │
│ }                                        │
│ Info: {                                  │
│   "code": "NetConnection.Connect.Success"│
│   ...                                    │
│ }                                        │
└─────────────────────────────────────────┘
```

---

## 7. RTMP 推流流程

### 7.1 publish 命令

```
客户端 → 服务器
┌─────────────────────────────────────────┐
│ Command Name: "publish"                  │
│ Transaction ID: 2                        │
│ Command Object: null                     │
│ Publishing Name: "livestream"            │
│ Publishing Type: "live"                  │
└─────────────────────────────────────────┘
```

### 7.2 onStatus 响应

```
服务器 → 客户端
┌─────────────────────────────────────────┐
│ Command Name: "onStatus"                 │
│ Transaction ID: 0                        │
│ Info: {                                  │
│   "code": "NetStream.Publish.Start"      │
│   ...                                    │
│ }                                        │
└─────────────────────────────────────────┘
```

### 7.3 发送音视频数据

```
客户端 → 服务器 (持续)
┌─────────────────────────────────────────┐
│ Type: 9 (Video)                         │
│ Chunk Stream ID: ...                    │
│ Video Data: ...                         │
└─────────────────────────────────────────┘

┌─────────────────────────────────────────┐
│ Type: 8 (Audio)                         │
│ Chunk Stream ID: ...                    │
│ Audio Data: ...                         │
└─────────────────────────────────────────┘
```

---

## 8. RTMP 播放流程

### 8.1 play 命令

```
客户端 → 服务器
┌─────────────────────────────────────────┐
│ Command Name: "play"                     │
│ Transaction ID: 2                        │
│ Command Object: null                     │
│ Stream Name: "livestream"                │
│ Start: -2 (live)                         │
│ Duration: -1                             │
│ Reset: false                             │
└─────────────────────────────────────────┘
```

### 8.2 onStatus 响应

```
服务器 → 客户端
┌─────────────────────────────────────────┐
│ Command Name: "onStatus"                 │
│ Info: {                                  │
│   "code": "NetStream.Play.Reset"         │
│ }                                        │
└─────────────────────────────────────────┘

┌─────────────────────────────────────────┐
│ Command Name: "onStatus"                 │
│ Info: {                                  │
│   "code": "NetStream.Play.Start"         │
│ }                                        │
└─────────────────────────────────────────┘
```

### 8.3 接收音视频数据

```
服务器 → 客户端 (持续)
┌─────────────────────────────────────────┐
│ Type: 9 (Video)                         │
│ Video Data: ...                         │
└─────────────────────────────────────────┘
```

---

## 9. SRS RTMP 协议栈实现

### 9.1 核心类

| 类 | 作用 | 文件 |
|----|------|------|
| `SrsRtmpServer` | RTMP协议栈 | src/protocol/srs_protocol_rtmp.cpp |
| `SrsProtocol` | 协议基础 | src/protocol/srs_protocol.cpp |
| `SrsChunkStream` | Chunk流 | src/protocol/srs_protocol_rtmp.cpp |

### 9.2 接收消息流程

```
SrsRtmpServer::recv_message()
  ↓
SrsRtmpServer::recv_interlaced_messages()
  ↓
循环读取 Chunk
  ↓
SrsChunkStream::input()
  ↓
Chunk 组装成 Message
  ↓
返回 Message
```

### 9.3 发送消息流程

```
SrsRtmpServer::send_and_free_message()
  ↓
SrsRtmpServer::send_message()
  ↓
SrsChunkStream::sending()
  ↓
Message 拆分成 Chunk
  ↓
发送 Chunk 数据
```

---

## 10. SrsRecvThread - 接收线程

### 10.1 为什么需要接收线程

SRS 原始方案在播放协程中直接调用 srs_rtmp_server_recv() 接收消息，每次都需要 epoll_wait 等待：
- 频繁调用 epoll_ctl 修改事件 → **性能损耗**
- 每个连接一个独立的 epoll_wait 循环 → **资源浪费**

SrsRecvThread 将接收逻辑抽离到独立协程，通过队列解耦接收和处理：
- **零等待**：无需等待 epoll 事件，直接从队列取消息
- **批量处理**：队列积攒多条消息后一次性处理
- **低延迟**：减少 epoll 操作次数

> 源码依据: https://github.com/ossrs/srs/issues/217

### 10.2 接口体系

`cpp
// src/app/srs_app_recv_thread.hpp

// 消息消费者接口
class ISrsMessageConsumer
{
public:
    virtual srs_error_t consume(SrsRtmpCommonMessage* msg) = 0;
};

// 消息泵接口
class ISrsMessagePumper : public ISrsMessageConsumer
{
public:
    virtual bool interrupted() = 0;         // 泵是否被中断
    virtual void interrupt(srs_error_t err) = 0;  // 中断泵
    virtual void on_start() = 0;            // 启动回调
    virtual void on_stop() = 0;             // 停止回调
};
`

### 10.3 SrsRecvThread - 基础接收线程

`cpp
// src/app/srs_app_recv_thread.hpp
class SrsRecvThread : public ISrsCoroutineHandler
{
protected:
    ISrsCoroutine* trd_;           // 工作协程
    ISrsMessagePumper* pumper_;    // 消息泵
    SrsRtmpServer* rtmp_;          // RTMP 服务器
    SrsContextId _parent_cid;      // 父上下文 ID
    srs_utime_t timeout_;          // 接收超时

public:
    SrsRecvThread(ISrsMessagePumper* p, SrsRtmpServer* r, srs_utime_t tm, SrsContextId parent_cid);
    virtual srs_error_t start();
    virtual void stop();
    virtual void stop_loop();

public:
    // ISrsCoroutineHandler
    virtual srs_error_t cycle();
};
`

**工作流程**:

`
播放协程 (SrsRtmpConn::playing)
  │
  ├─ 创建 SrsQueueRecvThread
  │    └─ 内部创建 SrsRecvThread 协程
  │
  └─ 独立接收协程 (SrsRecvThread::cycle)
       │
       ├─ epoll_wait 等待 socket 可读
       ├─ srs_rtmp_server_recv() 接收 RTMP 消息
       └─ pumper_->consume(msg) 推入队列
            │
            └─ SrsQueueRecvThread::queue_ 积压消息

播放协程
  │
  └─ consumer->dump_packets() 从队列取消息
       └─ 直接发送，不等待网络
`

### 10.4 SrsQueueRecvThread - 队列接收线程（播放用）

`cpp
// src/app/srs_app_recv_thread.hpp
class SrsQueueRecvThread : public ISrsMessagePumper
{
private:
    std::vector<SrsRtmpCommonMessage*> queue_;  // 消息队列
    SrsRecvThread trd_;                          // 接收协程
    SrsRtmpServer* rtmp_;
    srs_error_t recv_error_;
    SrsLiveConsumer* _consumer;

public:
    SrsQueueRecvThread(SrsLiveConsumer* consumer, SrsRtmpServer* rtmp_sdk, srs_utime_t tm, SrsContextId parent_cid);
    virtual srs_error_t start();
    virtual void stop();

public:
    virtual bool empty();
    virtual int size();
    virtual SrsRtmpCommonMessage* pump();  // 取出一条消息
    virtual srs_error_t error_code();

public:
    // ISrsMessagePumper
    virtual srs_error_t consume(SrsRtmpCommonMessage* msg);
    virtual bool interrupted();
    virtual void interrupt(srs_error_t err);
    virtual void on_start();
    virtual void on_stop();
};
`

### 10.5 SrsPublishRecvThread - 推流接收线程

`cpp
// src/app/srs_app_recv_thread.hpp
class SrsPublishRecvThread : public ISrsMessagePumper, public ISrsReloadHandler
#ifdef SRS_PERF_MERGED_READ
    , public IMergeReadHandler
#endif
{
private:
    uint32_t nn_msgs_for_yield_;
    SrsRecvThread trd_;                   // 接收协程
    SrsRtmpServer* rtmp_;
    ISrsRequest* req_;
    int64_t _nb_msgs;                      // 收到的消息数
    uint64_t video_frames_;               // 收到的视频帧数
    bool realtime_;                       // 实时模式
    srs_error_t recv_error_;
    SrsRtmpConn* _conn;
    SrsSharedPtr<SrsLiveSource> source_;  // 媒体源
    srs_cond_t error_;                   // 错误同步条件
    SrsContextId cid_;
    SrsContextId ncid_;

public:
    SrsPublishRecvThread(SrsRtmpServer* rtmp_sdk, ISrsRequest* _req,
                         int mr_sock_fd, srs_utime_t tm, SrsRtmpConn* conn,
                         SrsSharedPtr<SrsLiveSource> source, SrsContextId parent_cid);

public:
    virtual srs_error_t wait(srs_utime_t tm);  // 等待错误
    virtual int64_t nb_msgs();
    virtual uint64_t nb_video_frames();
    virtual srs_error_t error_code();
    virtual void set_cid(SrsContextId v);

public:
    virtual srs_error_t start();
    virtual void stop();

public:
    // ISrsMessagePumper
    virtual srs_error_t consume(SrsRtmpCommonMessage* msg);
    virtual bool interrupted();
    virtual void interrupt(srs_error_t err);
    virtual void on_start();
    virtual void on_stop();

#ifdef SRS_PERF_MERGED_READ
    // IMergeReadHandler
    virtual void on_read(ssize_t nread);
#endif
};
`

### 10.6 SrsHttpRecvThread - HTTP 接收线程

`cpp
// src/app/srs_app_recv_thread.hpp
// 用于 HTTP FLV 等场景：客户端关闭连接时，接收线程立即退出，避免 FD 泄漏
class SrsHttpRecvThread : public ISrsCoroutineHandler
{
private:
    SrsHttpxConn* conn_;       // HTTP 连接
    ISrsCoroutine* trd_;        // 工作协程

public:
    SrsHttpRecvThread(SrsHttpxConn* c);
    virtual ~SrsHttpRecvThread();

public:
    virtual srs_error_t start();
    virtual srs_error_t pull();
    // ISrsCoroutineHandler
    virtual srs_error_t cycle();
};
`

> 源码依据: https://github.com/ossrs/srs/issues/636#issuecomment-298208427

### 10.7 性能优化对比

| 方案 | epoll调用频率 | 延迟 | 适用场景 |
|------|-------------|------|----------|
| 原始 (无队列) | 每次接收 | 低 | 低并发 |
| SrsRecvThread | 独立协程 | 中 | 高并发 |
| SrsQueueRecvThread | 批量接收 | 低 | 播放场景 |
| SrsPublishRecvThread | 批量接收+合并读 | 最低 | 推流场景 |

---

## 10. SrsRecvThread - 接收线程

### 10.1 为什么需要接收线程

SRS 原始方案在播放协程中直接调用 srs_rtmp_server_recv() 接收消息，每次都需要 epoll_wait 等待：
- 频繁调用 epoll_ctl 修改事件 → **性能损耗**
- 每个连接一个独立的 epoll_wait 循环 → **资源浪费**

SrsRecvThread 将接收逻辑抽离到独立协程，通过队列解耦接收和处理：
- **零等待**：无需等待 epoll 事件，直接从队列取消息
- **批量处理**：队列积攒多条消息后一次性处理
- **低延迟**：减少 epoll 操作次数

> 源码依据: https://github.com/ossrs/srs/issues/217

### 10.2 接口体系

`cpp
// src/app/srs_app_recv_thread.hpp

// 消息消费者接口
class ISrsMessageConsumer
{
public:
    virtual srs_error_t consume(SrsRtmpCommonMessage* msg) = 0;
};

// 消息泵接口
class ISrsMessagePumper : public ISrsMessageConsumer
{
public:
    virtual bool interrupted() = 0;         // 泵是否被中断
    virtual void interrupt(srs_error_t err) = 0;  // 中断泵
    virtual void on_start() = 0;            // 启动回调
    virtual void on_stop() = 0;             // 停止回调
};
`

### 10.3 SrsRecvThread - 基础接收线程

`cpp
// src/app/srs_app_recv_thread.hpp
class SrsRecvThread : public ISrsCoroutineHandler
{
protected:
    ISrsCoroutine* trd_;           // 工作协程
    ISrsMessagePumper* pumper_;    // 消息泵
    SrsRtmpServer* rtmp_;          // RTMP 服务器
    SrsContextId _parent_cid;      // 父上下文 ID
    srs_utime_t timeout_;          // 接收超时

public:
    SrsRecvThread(ISrsMessagePumper* p, SrsRtmpServer* r, srs_utime_t tm, SrsContextId parent_cid);
    virtual srs_error_t start();
    virtual void stop();
    virtual void stop_loop();

public:
    // ISrsCoroutineHandler
    virtual srs_error_t cycle();
};
`

**工作流程**:

`
播放协程 (SrsRtmpConn::playing)
  │
  ├─ 创建 SrsQueueRecvThread
  │    └─ 内部创建 SrsRecvThread 协程
  │
  └─ 独立接收协程 (SrsRecvThread::cycle)
       │
       ├─ epoll_wait 等待 socket 可读
       ├─ srs_rtmp_server_recv() 接收 RTMP 消息
       └─ pumper_->consume(msg) 推入队列
            │
            └─ SrsQueueRecvThread::queue_ 积压消息

播放协程
  │
  └─ consumer->dump_packets() 从队列取消息
       └─ 直接发送，不等待网络
`

### 10.4 SrsQueueRecvThread - 队列接收线程（播放用）

`cpp
// src/app/srs_app_recv_thread.hpp
class SrsQueueRecvThread : public ISrsMessagePumper
{
private:
    std::vector<SrsRtmpCommonMessage*> queue_;  // 消息队列
    SrsRecvThread trd_;                          // 接收协程
    SrsRtmpServer* rtmp_;
    srs_error_t recv_error_;
    SrsLiveConsumer* _consumer;

public:
    SrsQueueRecvThread(SrsLiveConsumer* consumer, SrsRtmpServer* rtmp_sdk, srs_utime_t tm, SrsContextId parent_cid);
    virtual srs_error_t start();
    virtual void stop();

public:
    virtual bool empty();
    virtual int size();
    virtual SrsRtmpCommonMessage* pump();  // 取出一条消息
    virtual srs_error_t error_code();

public:
    // ISrsMessagePumper
    virtual srs_error_t consume(SrsRtmpCommonMessage* msg);
    virtual bool interrupted();
    virtual void interrupt(srs_error_t err);
    virtual void on_start();
    virtual void on_stop();
};
`

### 10.5 SrsPublishRecvThread - 推流接收线程

`cpp
// src/app/srs_app_recv_thread.hpp
class SrsPublishRecvThread : public ISrsMessagePumper, public ISrsReloadHandler
#ifdef SRS_PERF_MERGED_READ
    , public IMergeReadHandler
#endif
{
private:
    uint32_t nn_msgs_for_yield_;
    SrsRecvThread trd_;                   // 接收协程
    SrsRtmpServer* rtmp_;
    ISrsRequest* req_;
    int64_t _nb_msgs;                      // 收到的消息数
    uint64_t video_frames_;               // 收到的视频帧数
    bool realtime_;                       // 实时模式
    srs_error_t recv_error_;
    SrsRtmpConn* _conn;
    SrsSharedPtr<SrsLiveSource> source_;  // 媒体源
    srs_cond_t error_;                   // 错误同步条件
    SrsContextId cid_;
    SrsContextId ncid_;

public:
    SrsPublishRecvThread(SrsRtmpServer* rtmp_sdk, ISrsRequest* _req,
                         int mr_sock_fd, srs_utime_t tm, SrsRtmpConn* conn,
                         SrsSharedPtr<SrsLiveSource> source, SrsContextId parent_cid);

public:
    virtual srs_error_t wait(srs_utime_t tm);  // 等待错误
    virtual int64_t nb_msgs();
    virtual uint64_t nb_video_frames();
    virtual srs_error_t error_code();
    virtual void set_cid(SrsContextId v);

public:
    virtual srs_error_t start();
    virtual void stop();

public:
    // ISrsMessagePumper
    virtual srs_error_t consume(SrsRtmpCommonMessage* msg);
    virtual bool interrupted();
    virtual void interrupt(srs_error_t err);
    virtual void on_start();
    virtual void on_stop();

#ifdef SRS_PERF_MERGED_READ
    // IMergeReadHandler
    virtual void on_read(ssize_t nread);
#endif
};
`

### 10.6 SrsHttpRecvThread - HTTP 接收线程

`cpp
// src/app/srs_app_recv_thread.hpp
// 用于 HTTP FLV 等场景：客户端关闭连接时，接收线程立即退出，避免 FD 泄漏
class SrsHttpRecvThread : public ISrsCoroutineHandler
{
private:
    SrsHttpxConn* conn_;       // HTTP 连接
    ISrsCoroutine* trd_;        // 工作协程

public:
    SrsHttpRecvThread(SrsHttpxConn* c);
    virtual ~SrsHttpRecvThread();

public:
    virtual srs_error_t start();
    virtual srs_error_t pull();
    // ISrsCoroutineHandler
    virtual srs_error_t cycle();
};
`

> 源码依据: https://github.com/ossrs/srs/issues/636#issuecomment-298208427

### 10.7 性能优化对比

| 方案 | epoll调用频率 | 延迟 | 适用场景 |
|------|-------------|------|----------|
| 原始 (无队列) | 每次接收 | 低 | 低并发 |
| SrsRecvThread | 独立协程 | 中 | 高并发 |
| SrsQueueRecvThread | 批量接收 | 低 | 播放场景 |
| SrsPublishRecvThread | 批量接收+合并读 | 最低 | 推流场景 |

---

## 10. 知识检查清单

学习完本文档后，您应该能够：

- [ ] 理解 RTMP 握手流程 (C0/C1/S0/S1/C2/S2)
- [ ] 解释 Chunk 格式和类型
- [ ] 列举 RTMP 消息类型
- [ ] 理解 AMF 编码
- [ ] 画出 RTMP 推流流程
- [ ] 画出 RTMP 播放流程
- [ ] 说明 SRS 中 RTMP 协议栈的实现

---

## 11. 下一步

- 如果想理解 RTSP 协议 → [10_RTSP协议实现.md](./10_RTSP协议实现.md)
- 如果想理解 HTTP 流媒体 → [11_HTTP协议与流媒体.md](./11_HTTP协议与流媒体.md)
- 如果想理解 WebRTC → [12_WebRTC协议实现.md](./12_WebRTC协议实现.md)

---

**文档版本**: v1.0  
**更新日期**: 2026-04-20  
**维护者**: SRS 学习文档项目组

---

*祝您学习愉快！🚀

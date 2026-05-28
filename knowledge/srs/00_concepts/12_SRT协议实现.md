---
tags: ['srs', 'streaming', 'server', 'protocol']
---

# SRS SRT协议实现

> **版本**: v2.0
> **更新日期**: 2026-04-21
> **适用版本**: SRS 最新版
> **相关源码**:
> - `src/app/srs_app_srt_server.cpp/h` — SRT 服务器 (SrsSrtAcceptor, SrsSrtEventLoop)
> - `src/app/srs_app_srt_listener.cpp/h` — SRT 端口监听 (SrsSrtListener)
> - `src/app/srs_app_srt_conn.cpp/h` — SRT 连接 (SrsSrtConnection, SrsSrtRecvThread)
> - `src/app/srs_app_srt_source.cpp/h` — SRT 媒体源 (SrsSrtSource, SrsSrtSourceManager)
> - `src/protocol/srs_protocol_srt.cpp/h` — SRT 协议封装
> - `src/kernel/srs_kernel_ts.cpp/h` — TS 流处理

---

## 1. SRT 模块结构

### 1.1 源码文件对应

```
srt/
├── srs_app_srt_server.cpp/h    # SRT 服务器入口
│   ├── ISrsSrtClientHandler     # 客户端处理接口
│   ├── SrsSrtAcceptor            # SRT 接收器
│   └── SrsSrtEventLoop           # SRT 事件循环 (全局单例 _srt_eventloop)
├── srs_app_srt_listener.cpp/h   # SRT 端口监听
│   ├── ISrsSrtHandler            # SRT 句柄接口
│   └── SrsSrtListener            # UDP 端口监听器
├── srs_app_srt_conn.cpp/h        # SRT 连接
│   ├── SrsSrtConnection          # SRT 连接基类 (ISrsProtocolReadWriter)
│   └── SrsSrtRecvThread          # SRT 接收线程
├── srs_app_srt_source.cpp/h      # SRT 媒体源
│   ├── SrsSrtSourceManager        # SRT 源管理器
│   ├── SrsSrtSource               # SRT 源
│   ├── SrsSrtConsumer             # SRT 消费者
│   └── SrsSrtPacket               # SRT 数据包封装
└── srs_protocol_srt.cpp/h        # SRT 协议封装
    ├── srs_srt_socket()           # 创建 SRT 套接字
    ├── srs_srt_listen()           # 监听端口
    └── SrsSrtStat                 # 统计信息
```

### 1.2 SRT 连接建立流程

```
编码器 (Caller)                      SRS (Listener)
       │                              │
       │── srs_srt_socket() ─────────→│  创建 SRT 套接字
       │── srt_connect() ───────────→│  SrsSrtListener::listen()
       │                              │
       │←── UDP 握手 ────────────────│  SRT 握手协议
       │                              │
       │── Handshake Request ───────→│
       │←── Handshake Response ──────│
       │── Conclusion Request ──────→│
       │←── Conclusion Response ────│
       │                              │
       │   SRT 连接建立              │
       │─────────────────────────────│
       │                              │
       │   TS 数据传输               │
       │─────────────────────────────│
```

---

## 2. SrsSrtListener - SRT 端口监听

### 2.1 接口定义

```cpp
// src/app/srs_app_srt_listener.hpp
class ISrsSrtHandler
{
public:
    virtual ~ISrsSrtHandler();
public:
    // 当收到 SRT 客户端连接时
    virtual srs_error_t on_srt_client(srs_srt_t srt_fd) = 0;
};
```

### 2.2 SrsSrtListener 类

```cpp
// src/app/srs_app_srt_listener.hpp
class SrsSrtListener : public ISrsCoroutineHandler
{
private:
    srs_srt_t lfd_;                 // SRT 监听 socket
    SrsSrtSocket* srt_skt_;         // SRT socket 封装
    ISrsCoroutine* trd_;            // 工作协程
    ISrsSrtHandler* handler_;       // 客户端处理句柄
    std::string ip_;
    int port_;

public:
    SrsSrtListener(ISrsSrtHandler* h, std::string i, int p);
    virtual ~SrsSrtListener();

public:
    virtual srs_srt_t fd();
    virtual srs_error_t create_socket();  // 创建 SRT socket
    virtual srs_error_t listen();          // 绑定 + listen

public:
    // ISrsCoroutineHandler
    virtual srs_error_t cycle();  // 循环 accept SRT 客户端
};
```

### 2.3 工作流程

```
SrsSrtListener::cycle()
  │
  ├─ srt_accept() 阻塞等待客户端
  │
  ├─ on_srt_client(srt_fd) 回调
  │
  └─ SrsSrtAcceptor::on_srt_client()
       │
       └─ 创建 SrsSrtConn 处理连接
```

---

## 3. SrsSrtAcceptor - SRT 接收器

### 3.1 类定义

```cpp
// src/app/srs_app_srt_server.hpp
class ISrsSrtClientHandler
{
public:
    virtual ~ISrsSrtClientHandler();
public:
    virtual srs_error_t accept_srt_client(srs_srt_t srt_fd) = 0;
};

class SrsSrtAcceptor : public ISrsSrtHandler
{
private:
    std::string ip_;
    int port_;
    ISrsSrtClientHandler* srt_handler_;  // 客户端处理
    SrsSrtListener* listener_;

public:
    SrsSrtAcceptor(ISrsSrtClientHandler* srt_handler);
    virtual ~SrsSrtAcceptor();

public:
    virtual srs_error_t listen(std::string ip, int port);

private:
    virtual srs_error_t set_srt_opt();  // 设置 SRT 选项

public:
    // ISrsSrtHandler
    virtual srs_error_t on_srt_client(srs_srt_t srt_fd);
};
```

### 3.2 SRT 选项配置

```cpp
// src/app/srs_app_srt_server.hpp
// SrsSrtAcceptor::set_srt_opt() 中设置
// - tsbpdmode=false     // 时间戳基模式，关闭以便与标准对接
// - tlpktdrop=false     // 关闭尾部丢包（直播模式）
// - latency=0           // 使用默认值
// - sndsyn=0           // 发送同步（发送方不阻塞）
// - rcvsyn=0           // 接收同步（接收方不阻塞）
```

---

## 4. SrsSrtEventLoop - SRT 事件循环

### 4.1 类定义

```cpp
// src/app/srs_app_srt_server.hpp

// 全局单例
extern SrsSrtEventLoop* _srt_eventloop;

class SrsSrtEventLoop : public ISrsCoroutineHandler
{
private:
    ISrsSrtPoller* srt_poller_;  // SRT epoll 封装
    ISrsCoroutine* trd_;         // 事件循环协程

public:
    ISrsSrtPoller* poller() { return srt_poller_; }
    srs_error_t initialize();
    srs_error_t start();

public:
    // ISrsCoroutineHandler
    virtual srs_error_t cycle();  // 驱动 SRT epoll 事件
};
```

### 4.2 作用

- `_srt_eventloop` 是全局 SRT 事件循环单例
- 在 ST 协程中驱动 epoll 等待 SRT 事件
- 管理所有活跃的 SRT 连接

---

## 5. SrsSrtConnection - SRT 连接

### 5.1 类定义

```cpp
// src/app/srs_app_srt_conn.hpp

// SRT 连接基类
class SrsSrtConnection : public ISrsProtocolReadWriter
{
private:
    srs_srt_t srt_fd_;        // SRT socket fd
    SrsSrtSocket* srt_skt_;   // SRT socket 封装

public:
    SrsSrtConnection(srs_srt_t srt_fd);
    virtual ~SrsSrtConnection();

public:
    virtual srs_error_t initialize();

public:
    // ISrsProtocolReadWriter 接口
    virtual void set_recv_timeout(srs_utime_t tm);
    virtual srs_utime_t get_recv_timeout();
    virtual srs_error_t read_fully(void* buf, size_t size, ssize_t* nread);
    virtual srs_error_t read(void* buf, size_t size, ssize_t* nread);
    virtual void set_send_timeout(srs_utime_t tm);
    virtual srs_utime_t get_send_timeout();
    virtual srs_error_t write(void* buf, size_t size, ssize_t* nwrite);
    virtual srs_error_t writev(const iovec* iov, int iov_size, ssize_t* nwrite);
    virtual int64_t get_recv_bytes();
    virtual int64_t get_send_bytes();
};
```

### 5.2 ISrsProtocolReadWriter 接口

SrsSrtConnection 实现了统一的 `ISrsProtocolReadWriter` 接口，使得上层协议代码可以透明地使用 SRT 连接，就像使用 TCP 连接一样。

---

## 6. SrsSrtSource - SRT 媒体源

### 6.1 SrsSrtSourceManager

```cpp
// src/app/srs_app_srt_source.hpp
class SrsSrtSourceManager : public ISrsHourGlass
{
private:
    srs_mutex_t lock_;
    std::map<std::string, SrsSharedPtr<SrsSrtSource>> pool_;
    SrsHourGlass* timer_;

public:
    virtual srs_error_t initialize();
    virtual srs_error_t fetch_or_create(ISrsRequest* r, SrsSharedPtr<SrsSrtSource>& pps);
    virtual SrsSharedPtr<SrsSrtSource> fetch(ISrsRequest* r);
    virtual void dispose(SrsSrtSource* source);
};
```

### 6.2 SrsSrtSource

```cpp
class SrsSrtSource
{
private:
    SrsSrtSourceManager* manager_;
    ISrsRequest* req_;
    std::vector<SrsSrtConsumer*> consumers_;

public:
    virtual srs_error_t create_consumer(SrsSrtConn* conn, SrsSrtConsumer** pconsumer);
    virtual void destroy_consumer(SrsSrtConsumer* consumer);
    // 处理 SRT 数据包
    virtual srs_error_t on_srt_packet(SrsSrtPacket* pkt);
};
```

### 6.3 SrsSrtPacket - SRT 数据包

```cpp
class SrsSrtPacket
{
private:
    SrsMediaPacket* shared_buffer_;    // 底层缓冲区
    int actual_buffer_size_;          // 实际大小

public:
    // 封装缓冲区
    char* wrap(int size);
    char* wrap(SrsMediaPacket* msg);
    // 复制数据包
    virtual SrsSrtPacket* copy();
    char* data();
    int size();
};
```

---

## 7. SrsSrtStat - 统计信息

### 7.1 类定义

```cpp
// src/protocol/srs_protocol_srt.hpp
class SrsSrtStat
{
private:
    void* stat_;  // libsrt 内部统计结构

public:
    SrsSrtStat();
    virtual ~SrsSrtStat();

public:
    // 获取 SRT 统计信息
    virtual srs_error_t update(srs_srt_t fd);
    // 获取特定指标
    virtual int64_t get_send_bytes();
    virtual int64_t get_recv_bytes();
    virtual int get_send_rate();
    virtual int get_recv_rate();
    virtual int get_latency();
    virtual int get_rtt();
    virtual int get_pkt_reorder_distance();
    virtual int get_pkt_dropped();
    virtual int get_pkt_retransmits();
    virtual int get_loss();
    virtual int get_pkt_sent();
    virtual int get_pkt_received();
    virtual int get_pkt_snd_lost();
    virtual int get_pkt_rcv_lost();
};
```

---

## 8. SRT 推流数据流

```
SRT 编码器                         SRS
   │                               │
   │   TS 数据包                   │
   │──────────────────────────────→│
   │                               │
   │   SrsSrtListener::cycle()    │
   │        ↓                      │
   │   SrsSrtAcceptor::on_srt_client()
   │        ↓                      │
   │   SrsSrtConn                  │
   │        ↓                      │
   │   解析 TS 流                  │
   │        ↓                      │
   │   SrsSrtSource::on_srt_packet()
   │        ↓                      │
   │   提取音视频                  │
   │        ↓                      │
   │   SrsRtmpSource              │
   │        ↓                      │
   │   RTMP 播放 / HLS / DVR      │
```

---

## 9. 知识检查清单

- [x] 理解 SRT 模块结构
- [x] 理解 SrsSrtListener 端口监听
- [x] 理解 SrsSrtAcceptor 接收器
- [x] 理解 SrsSrtEventLoop 事件循环
- [x] 理解 SrsSrtConnection 连接封装
- [x] 理解 SrsSrtSource 媒体源
- [x] 理解 SrsSrtStat 统计信息
- [x] 理解 SRT 推流数据流

---

## 10. 下一步

- GB28181 → [13_GB28181协议实现.md](./13_GB28181协议实现.md)
- 配置管理 → [15_配置管理系统.md](./15_配置管理系统.md)

---

**文档版本**: v2.0
**更新日期**: 2026-04-21
**维护者**: SRS 学习文档项目组

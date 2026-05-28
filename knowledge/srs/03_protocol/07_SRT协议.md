---
tags: ['srs', 'streaming', 'server', 'protocol']
---

# 308 SRT协议

> 对应源码：`src/protocol/srs_protocol_srt.hpp`（191行）

## 1. 模块概述

SRS通过C风格自由函数封装libsrt API，提供32个Set/Get函数、统计类、事件轮询接口和ST适配Socket。

## 2. 基础操作函数

| 函数 | 说明 |
|:---|:---|
| `srs_srt_log_initialize()` | 初始化SRT日志系统 |
| `srs_srt_socket_invalid()` | 返回无效SRT socket描述符 |
| `srs_srt_socket(pfd)` | 创建SRT socket（libsrt默认选项） |
| `srs_srt_socket_with_default_option(pfd)` | 创建SRT socket（SRS推荐：tsbpdmode=false, tlpktdrop=false, latency=0） |
| `srs_srt_close(fd)` | 关闭SRT socket |
| `srs_srt_listen(srt_fd, ip, port)` | 服务端监听SRT端点 |
| `srs_srt_nonblock(srt_fd)` | 设置读写非阻塞 |

## 3. Set函数（14个）

| 函数 | SRT选项 |
|:---|:---|
| `srs_srt_set_maxbw(srt_fd, int64_t)` | SRTO_MAXBW |
| `srs_srt_set_mss(srt_fd, int)` | SRTO_MSS |
| `srs_srt_set_payload_size(srt_fd, int)` | SRTO_PAYLOADSIZE |
| `srs_srt_set_connect_timeout(srt_fd, int)` | 连接超时 |
| `srs_srt_set_peer_idle_timeout(srt_fd, int)` | 对端空闲超时 |
| `srs_srt_set_tsbpdmode(srt_fd, bool)` | SRTO_TSBPDMODE |
| `srs_srt_set_sndbuf(srt_fd, int)` | SRTO_SNDBUF |
| `srs_srt_set_rcvbuf(srt_fd, int)` | SRTO_RCVBUF |
| `srs_srt_set_tlpktdrop(srt_fd, bool)` | SRTO_TLPKTDROP |
| `srs_srt_set_latency(srt_fd, int)` | SRTO_LATENCY |
| `srs_srt_set_rcv_latency(srt_fd, int)` | SRTO_RCVLATENCY |
| `srs_srt_set_peer_latency(srt_fd, int)` | SRTO_PEERLATENCY |
| `srs_srt_set_streamid(srt_fd, const string&)` | SRTO_STREAMID |
| `srs_srt_set_passphrase(srt_fd, const string&)` | SRTO_PASSPHRASE |
| `srs_srt_set_pbkeylen(srt_fd, int)` | SRTO_PBKEYLEN |

## 4. Get函数（13个）

| 函数 | 返回类型 |
|:---|:---|
| `srs_srt_get_maxbw(srt_fd, int64_t&)` | int64_t |
| `srs_srt_get_mss(srt_fd, int&)` | int |
| `srs_srt_get_payload_size(srt_fd, int&)` | int |
| `srs_srt_get_connect_timeout(srt_fd, int&)` | int |
| `srs_srt_get_peer_idle_timeout(srt_fd, int&)` | int |
| `srs_srt_get_tsbpdmode(srt_fd, bool&)` | bool |
| `srs_srt_get_sndbuf(srt_fd, int&)` | int |
| `srs_srt_get_rcvbuf(srt_fd, int&)` | int |
| `srs_srt_get_tlpktdrop(srt_fd, bool&)` | bool |
| `srs_srt_get_latency(srt_fd, int&)` | int |
| `srs_srt_get_rcv_latency(srt_fd, int&)` | int |
| `srs_srt_get_peer_latency(srt_fd, int&)` | int |
| `srs_srt_get_streamid(srt_fd, string&)` | string |

## 5. 信息获取函数

| 函数 | 说明 |
|:---|:---|
| `srs_srt_get_local_ip_port(srt_fd, ip, port)` | 获取本地IP和端口 |
| `srs_srt_get_remote_ip_port(srt_fd, ip, port)` | 获取远端IP和端口 |

## 6. SrsSrtStat（SRT统计类）

```cpp
class SrsSrtStat {
private:
    void *stat_;  // 内部CStats指针
public:
    // 接收统计
    int64_t pktRecv();        // 接收总包数
    int pktRcvLoss();         // 接收丢包数
    int pktRcvRetrans();      // 接收重传统计
    int pktRcvDrop();         // 接收丢弃包数

    // 发送统计
    int64_t pktSent();        // 发送总包数
    int pktSndLoss();         // 发送丢包数
    int pktRetrans();         // 发送重传统计
    int pktSndDrop();         // 发送丢弃包数

    srs_error_t fetch(srs_srt_t srt_fd, bool clear);
};
```

## 7. ISrsSrtPoller（SRT事件轮询接口）

```cpp
class ISrsSrtPoller {
public:
    virtual srs_error_t initialize() = 0;
    virtual srs_error_t add_socket(SrsSrtSocket *srt_skt) = 0;
    virtual srs_error_t mod_socket(SrsSrtSocket *srt_skt) = 0;
    virtual srs_error_t del_socket(SrsSrtSocket *srt_skt) = 0;
    virtual srs_error_t wait(int timeout_ms, int *pn_fds) = 0;
    virtual int size() = 0;
};
ISrsSrtPoller *srs_srt_poller_new();
```

## 8. SrsSrtSocket（ST适配SRT Socket）

```cpp
class SrsSrtSocket {
private:
    srs_srt_t srt_fd_;
    bool has_error_;
    srs_cond_t read_cond_;    // 读条件变量（协程让出/恢复）
    srs_cond_t write_cond_;   // 写条件变量
    srs_utime_t recv_timeout_, send_timeout_;
    int64_t recv_bytes_, send_bytes_;
    int events_;
    ISrsSrtPoller *srt_poller_;

public:
    // IO操作
    srs_error_t connect(const std::string &ip, int port);
    srs_error_t accept(srs_srt_t *client_srt_fd);
    srs_error_t recvmsg(void *buf, size_t size, ssize_t *nread);
    srs_error_t sendmsg(void *buf, size_t size, ssize_t *nwrite);

    // 协程事件等待
    srs_error_t wait_readable();     // 让出协程等待可读
    srs_error_t wait_writeable();    // 让出协程等待可写
    void notify_readable/writeable/error();

    // 事件订阅管理
    srs_error_t enable_read/write();
    srs_error_t disable_read/write();
};
```

> `SrsSrtSocket`是SRT协议适配ST协程的核心类，通过条件变量实现协程让出/恢复，避免阻塞式IO。

## 9. 设计要点

- **32个Set/Get函数封装libsrt**：C风格函数接口，避免面向对象开销，同时提供类型安全的参数传递
- **SrsSrtSocket的协程适配**：通过条件变量（`read_cond_`/`write_cond_`）实现ST协程的让出/恢复
- **ISrsSrtPoller事件轮询**：类似epoll的事件驱动模型，`wait(0)` + 协程切换实现非阻塞事件等待

## 10. 工程参考

- **SrsSrtSocket的协程适配模式**是SRT-over-coroutine的经典实现
- **32个Set/Get函数的C风格API**虽然不够优雅，但零开销，适合底层协议封装
- **ISrsSrtPoller的事件驱动模型**是epoll/kqueue的抽象，可适配不同操作系统

---

*关联文档：[307_STUN协议](307_STUN协议.md)、[309_ST协程封装](309_ST协程封装.md)*
*对应源码文件：`src/protocol/srs_protocol_srt.hpp`*

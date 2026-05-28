---
tags: ['srs', 'streaming', 'server']
---

# 96 RTMP连接

> 对应源码：`src/app/srs_app_rtmp_conn.hpp`（245行）

## 1. 模块概述

本模块实现SRS App层的RTMP连接管理，包含RTMP传输层封装（TCP/SSL双路径）、客户端信息记录，以及RTMP连接核心类`SrsRtmpConn`——它实现了5个接口，管理单个RTMP连接的完整生命周期（握手、协议交互、播放/发布、断开清理）。

## 2. 类定义

### 2.1 SrsSimpleRtmpClient（继承: public SrsBasicRtmpClient）

便捷RTMP客户端，继承协议层`SrsBasicRtmpClient`，隐藏连接细节。

#### 方法签名

| 访问级别 | 返回值 | 方法名 | 参数 |
|----------|--------|--------|------|
| public | | SrsSimpleRtmpClient | (std::string u, srs_utime_t ctm, srs_utime_t stm) |
| public | | ~SrsSimpleRtmpClient | () |
| protected | srs_error_t | connect_app | () |

---

### 2.2 SrsClientInfo（无继承）

RTMP客户端信息记录类，记录客户端类型、边缘标识、请求和响应对象。

#### 成员变量

| 访问级别 | 类型 | 名称 | 说明 |
|----------|------|------|------|
| public | SrsRtmpConnType | type_ | 客户端类型，play或publish |
| public | bool | edge_ | 客户端是否连接到边缘服务器 |
| public | ISrsRequest * | req_ | 来自客户端的原始请求对象 |
| public | SrsResponse * | res_ | 发送给客户端的响应对象 |

#### 方法签名

| 访问级别 | 返回值 | 方法名 | 参数 |
|----------|--------|--------|------|
| public | | SrsClientInfo | () |
| public | | ~SrsClientInfo | () |

---

### 2.3 SrsRtmpTransport（无继承）

RTMP over TCP基础传输层，封装文件描述符和TCP连接，提供I/O接口。

#### 成员变量

| 访问级别 | 类型 | 名称 | 说明 |
|----------|------|------|------|
| protected | srs_netfd_t | stfd_ | 文件描述符 |
| protected | SrsTcpConnection * | skt_ | TCP连接对象 |

#### 方法签名

| 访问级别 | 返回值 | 方法名 | 参数 |
|----------|--------|--------|------|
| public | | SrsRtmpTransport | (srs_netfd_t c) |
| public | | ~SrsRtmpTransport | () |
| public | virtual srs_netfd_t | fd | () |
| public | virtual ISrsProtocolReadWriter * | io | () |
| public | virtual srs_error_t | handshake | () |
| public | virtual const char * | transport_type | () |
| public | virtual srs_error_t | set_socket_buffer | (srs_utime_t buffer_v) |
| public | virtual srs_error_t | set_tcp_nodelay | (bool v) |
| public | virtual int64_t | get_recv_bytes | () |
| public | virtual int64_t | get_send_bytes | () |

---

### 2.4 SrsRtmpsTransport（继承: public SrsRtmpTransport）

RTMPS (SSL/TLS) 传输层，继承`SrsRtmpTransport`，覆盖I/O和握手方法以支持SSL。

#### 成员变量

| 访问级别 | 类型 | 名称 | 说明 |
|----------|------|------|------|
| private | SrsSslConnection * | ssl_ | SSL连接对象 |

#### 方法签名

| 访问级别 | 返回值 | 方法名 | 参数 |
|----------|--------|--------|------|
| public | | SrsRtmpsTransport | (srs_netfd_t c) |
| public | | ~SrsRtmpsTransport | () |
| public | virtual ISrsProtocolReadWriter * | io | () |
| public | virtual srs_error_t | handshake | () |
| public | virtual const char * | transport_type | () |

---

### 2.5 SrsRtmpConn（继承: public ISrsConnection, public ISrsStartable, public ISrsReloadHandler, public ISrsCoroutineHandler, public ISrsExpire）

RTMP连接核心类，实现5个接口，管理单个RTMP连接的完整生命周期。

#### Friend声明

| Friend类 | 说明 |
|----------|------|
| SrsPublishRecvThread | 允许发布接收线程直接访问连接的任何字段 |

#### 成员变量

| 访问级别 | 类型 | 名称 | 说明 |
|----------|------|------|------|
| private | SrsServer * | server_ | 服务器对象指针 |
| private | SrsRtmpServer * | rtmp_ | RTMP服务对象指针 |
| private | SrsRefer * | refer_ | Refer检查对象 |
| private | SrsBandwidth * | bandwidth_ | 带宽检测对象 |
| private | SrsSecurity * | security_ | 安全检查对象 |
| private | ISrsWakable * | wakable_ | 可唤醒的处理器，可能为NULL |
| private | srs_utime_t | duration_ | 经过持续时间（用于rtmpdump录制） |
| private | srs_utime_t | mw_sleep_ | MR(merged-write)休眠时间 |
| private | int | mw_msgs_ | 消息数量 |
| private | bool | realtime_ | 是否启用实时模式 |
| private | srs_utime_t | send_min_interval_ | 投递流的最小间隔 |
| private | srs_utime_t | publish_1stpkt_timeout_ | 发布第一个包的超时时间 |
| private | srs_utime_t | publish_normal_timeout_ | 发布普通包的超时时间 |
| private | bool | tcp_nodelay_ | 是否启用tcp_nodelay |
| private | SrsClientInfo * | info_ | RTMP客户端信息 |
| private | SrsRtmpTransport * | transport_ | 传输层对象（TCP或SSL） |
| private | ISrsCoroutine * | trd_ | 协程/绿色线程 |
| private | ISrsResourceManager * | manager_ | 管理连接的manager对象 |
| private | std::string | ip_ | 客户端IP |
| private | int | port_ | 客户端端口 |
| private | SrsNetworkDelta * | delta_ | 用于统计的delta对象 |
| private | SrsNetworkKbps * | kbps_ | 网络Kbps统计 |
| private | int64_t | create_time_ | 连接创建时间（毫秒） |

#### 方法签名

| 访问级别 | 返回值 | 方法名 | 参数 | 接口归属 |
|----------|--------|--------|------|----------|
| public | | SrsRtmpConn | (SrsServer *svr, SrsRtmpTransport *transport, std::string cip, int port) | |
| public | | ~SrsRtmpConn | () | |
| public | virtual std::string | desc | () | ISrsResource |
| protected | virtual srs_error_t | do_cycle | () | |
| public | virtual ISrsKbpsDelta * | delta | () | |
| private | virtual srs_error_t | service_cycle | () | |
| private | virtual srs_error_t | stream_service_cycle | () | |
| private | virtual srs_error_t | check_vhost | (bool try_default_vhost) | |
| private | virtual srs_error_t | playing | (SrsSharedPtr\<SrsLiveSource\> source) | |
| private | virtual srs_error_t | do_playing | (SrsSharedPtr\<SrsLiveSource\> source, SrsLiveConsumer *consumer, SrsQueueRecvThread *trd) | |
| private | virtual srs_error_t | publishing | (SrsSharedPtr\<SrsLiveSource\> source) | |
| private | virtual srs_error_t | do_publishing | (SrsSharedPtr\<SrsLiveSource\> source, SrsPublishRecvThread *trd) | |
| private | virtual srs_error_t | acquire_publish | (SrsSharedPtr\<SrsLiveSource\> source) | |
| private | virtual void | release_publish | (SrsSharedPtr\<SrsLiveSource\> source) | |
| private | virtual srs_error_t | handle_publish_message | (SrsSharedPtr\<SrsLiveSource\> &source, SrsRtmpCommonMessage *msg) | |
| private | virtual srs_error_t | process_publish_message | (SrsSharedPtr\<SrsLiveSource\> &source, SrsRtmpCommonMessage *msg) | |
| private | virtual srs_error_t | process_play_control_msg | (SrsLiveConsumer *consumer, SrsRtmpCommonMessage *msg) | |
| private | virtual void | set_sock_options | () | |
| private | virtual srs_error_t | check_edge_token_traverse_auth | () | |
| private | virtual srs_error_t | do_token_traverse_auth | (SrsRtmpClient *client) | |
| private | virtual srs_error_t | on_disconnect | () | |
| private | virtual srs_error_t | http_hooks_on_connect | () | |
| private | virtual void | http_hooks_on_close | () | |
| private | virtual srs_error_t | http_hooks_on_publish | () | |
| private | virtual void | http_hooks_on_unpublish | () | |
| private | virtual srs_error_t | http_hooks_on_play | () | |
| private | virtual void | http_hooks_on_stop | () | |
| public | virtual srs_error_t | start | () | ISrsStartable |
| public | virtual srs_error_t | cycle | () | ISrsCoroutineHandler |
| public | virtual std::string | remote_ip | () | ISrsConnection |
| public | virtual const SrsContextId & | get_id | () | ISrsConnection |
| public | virtual void | expire | () | ISrsExpire |

## 3. 传输层双路径设计

```
SrsRtmpTransport (TCP/plain)
    ├── io() → SrsStSocket (TCP读写)
    └── handshake() → no-op

SrsRtmpsTransport : SrsRtmpTransport (SSL/TLS)
    ├── io() → SrsSslConnection (SSL读写)
    └── handshake() → SSL握手
```

`SrsRtmpConn` 通过 `transport_` 成员持有 `SrsRtmpTransport*`，运行时根据连接类型决定实例化 `SrsRtmpTransport`（plain TCP）还是 `SrsRtmpsTransport`（SSL）。

## 4. 连接生命周期

```
客户端连接 → Listener创建SrsRtmpConn
    → start() 启动协程
    → cycle() → do_cycle()
        → 协议栈握手
        → service_cycle()
            → check_vhost()
            → stream_service_cycle()
                ├── playing() / do_playing()  [播放路径]
                └── publishing() / do_publishing()  [发布路径]
    → on_disconnect() 断开清理
    → manager删除连接
```

---

*对应源码文件：srs_app_rtmp_conn.hpp/cpp*

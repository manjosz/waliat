---
tags: ['srs', 'streaming', 'server']
---

# 93 RTC网络

> 对应源码：`src/app/srs_app_rtc_network.hpp`（315行）

## 1. 模块概述

本模块实现SRS App层的WebRTC网络层，包含网络状态机、网络组管理、三种网络实现（UDP/TCP/Dummy）、以及WebRTC over TCP的连接封装。网络层向上通过`ISrsRtcNetwork`接口提供DTLS回调和SRTP保护，向下对接UDP socket或TCP socket。

## 2. 枚举

### 2.1 SrsRtcNetworkState（6值）

```cpp
enum SrsRtcNetworkState {
    SrsRtcNetworkStateInit = -1,          // 初始状态
    SrsRtcNetworkStateWaitingAnswer = 1,  // 等待Answer SDP
    SrsRtcNetworkStateWaitingStun = 2,    // 等待STUN保活
    SrsRtcNetworkStateDtls = 3,           // DTLS握手中
    SrsRtcNetworkStateEstablished = 4,    // 已建立
    SrsRtcNetworkStateClosed = 5          // 已关闭
};
```

## 3. 类定义

### 3.1 SrsRtcNetworks（无继承）

网络组，管理一个RTC连接的所有网络通道（UDP + TCP + Dummy），每个网络有独立的DTLS/SRTP上下文。

#### 成员变量

| 访问级别 | 类型 | 名称 | 说明 |
|----------|------|------|------|
| private | SrsRtcUdpNetwork * | udp_ | UDP网络 |
| private | SrsRtcTcpNetwork * | tcp_ | TCP网络 |
| private | SrsRtcDummyNetwork * | dummy_ | Dummy网络 |
| private | SrsRtcConnection * | conn_ | 所属RTC连接 |
| private | SrsEphemeralDelta * | delta_ | 增量统计 |

#### 方法签名

| 访问级别 | 返回值 | 方法名 | 参数 |
|----------|--------|--------|------|
| public | | SrsRtcNetworks | (SrsRtcConnection *conn) |
| public | | ~SrsRtcNetworks | () |
| public | srs_error_t | initialize | (SrsSessionConfig *cfg, bool dtls, bool srtp) |
| public | void | set_state | (SrsRtcNetworkState state) |
| public | SrsRtcUdpNetwork * | udp | () |
| public | SrsRtcTcpNetwork * | tcp | () |
| public | ISrsRtcNetwork * | available | () |
| public | virtual ISrsKbpsDelta * | delta | () |

---

### 3.2 ISrsRtcNetwork（继承: public ISrsStreamWriter）

RTC网络抽象接口，定义DTLS回调和SRTP保护方法。

#### 方法签名

| 访问级别 | 返回值 | 方法名 | 参数 |
|----------|--------|--------|------|
| public | virtual srs_error_t | on_dtls_handshake_done | () = 0 |
| public | virtual srs_error_t | on_dtls_alert | (std::string type, std::string desc) = 0 |
| public | virtual srs_error_t | protect_rtp | (void *packet, int *nb_cipher) = 0 |
| public | virtual srs_error_t | protect_rtcp | (void *packet, int *nb_cipher) = 0 |
| public | virtual bool | is_establelished | () = 0 |

---

### 3.3 SrsRtcDummyNetwork（继承: public ISrsRtcNetwork）

空网络实现，所有操作为no-op。用于调试或特殊场景。

#### 方法签名

| 访问级别 | 返回值 | 方法名 | 参数 |
|----------|--------|--------|------|
| public | virtual srs_error_t | on_dtls_handshake_done | () |
| public | virtual srs_error_t | on_dtls_alert | (std::string type, std::string desc) |
| public | virtual srs_error_t | protect_rtp | (void *packet, int *nb_cipher) |
| public | virtual srs_error_t | protect_rtcp | (void *packet, int *nb_cipher) |
| public | virtual bool | is_establelished | () |
| public | virtual srs_error_t | write | (void *buf, size_t size, ssize_t *nwrite) |

---

### 3.4 SrsRtcUdpNetwork（继承: public ISrsRtcNetwork）

UDP网络实现，处理STUN绑定请求、DTLS握手、SRTP加解密、RTP/RTCP包收发。

#### 成员变量

| 访问级别 | 类型 | 名称 | 说明 |
|----------|------|------|------|
| private | SrsRtcConnection * | conn_ | 所属RTC连接 |
| private | SrsEphemeralDelta * | delta_ | 增量统计 |
| private | SrsRtcNetworkState | state_ | 网络状态 |
| private | SrsErrorPithyPrint * | pp_address_change_ | 地址变更打印控制 |
| private | SrsUdpMuxSocket * | sendonly_skt_ | 发送用Socket |
| private | std::map\<std::string, SrsUdpMuxSocket *\> | peer_addresses_ | 对端地址列表 |
| private | ISrsRtcTransport * | transport_ | DTLS/SRTP传输 |

#### 方法签名

| 访问级别 | 返回值 | 方法名 | 参数 |
|----------|--------|--------|------|
| public | | SrsRtcUdpNetwork | (SrsRtcConnection *conn, SrsEphemeralDelta *delta) |
| public | | ~SrsRtcUdpNetwork | () |
| public | void | update_sendonly_socket | (SrsUdpMuxSocket *skt) |
| public | srs_error_t | on_stun | (SrsStunPacket *r, char *data, int nb_data) |
| public | srs_error_t | initialize | (SrsSessionConfig *cfg, bool dtls, bool srtp) |
| public | virtual srs_error_t | on_dtls | (char *data, int nb_data) |
| public | virtual srs_error_t | on_dtls_alert | (std::string type, std::string desc) |
| public | srs_error_t | on_dtls_handshake_done | () |
| public | srs_error_t | protect_rtp | (void *packet, int *nb_cipher) |
| public | srs_error_t | protect_rtcp | (void *packet, int *nb_cipher) |
| public | srs_error_t | on_rtcp | (char *data, int nb_data) |
| public | srs_error_t | on_rtp | (char *data, int nb_data) |
| public | void | set_state | (SrsRtcNetworkState state) |
| public | virtual bool | is_establelished | () |
| public | std::string | get_peer_ip | () |
| public | int | get_peer_port | () |
| public | virtual srs_error_t | write | (void *buf, size_t size, ssize_t *nwrite) |

---

### 3.5 SrsRtcTcpNetwork（继承: public ISrsRtcNetwork）

TCP网络实现，支持WebRTC over TCP（RFC 8843 Data Channel）。结构与UDP版本类似，但使用TCP socket进行数据传输。

#### 成员变量

| 访问级别 | 类型 | 名称 | 说明 |
|----------|------|------|------|
| private | SrsRtcConnection * | conn_ | 所属RTC连接 |
| private | SrsEphemeralDelta * | delta_ | 增量统计 |
| private | ISrsProtocolReadWriter * | sendonly_skt_ | 发送用Socket |
| private | ISrsRtcTransport * | transport_ | DTLS/SRTP传输 |
| private | SrsSharedResource\<SrsRtcTcpConn\> | owner_ | 拥有者（共享资源） |
| private | std::string | peer_ip_ | 对端IP |
| private | int | peer_port_ | 对端端口 |
| private | SrsRtcNetworkState | state_ | 网络状态 |

#### 方法签名

| 访问级别 | 返回值 | 方法名 | 参数 |
|----------|--------|--------|------|
| public | | SrsRtcTcpNetwork | (SrsRtcConnection *conn, SrsEphemeralDelta *delta) |
| public | | ~SrsRtcTcpNetwork | () |
| public | void | set_owner | (SrsSharedResource\<SrsRtcTcpConn\> v) |
| public | SrsSharedResource\<SrsRtcTcpConn\> | owner | () |
| public | void | update_sendonly_socket | (ISrsProtocolReadWriter *skt) |
| public | virtual srs_error_t | on_dtls_handshake_done | () |
| public | virtual srs_error_t | on_dtls_alert | (std::string type, std::string desc) |
| public | virtual srs_error_t | protect_rtp | (void *packet, int *nb_cipher) |
| public | virtual srs_error_t | protect_rtcp | (void *packet, int *nb_cipher) |
| public | srs_error_t | on_stun | (SrsStunPacket *r, char *data, int nb_data) |
| public | srs_error_t | initialize | (SrsSessionConfig *cfg, bool dtls, bool srtp) |
| public | virtual srs_error_t | on_dtls | (char *data, int nb_data) |
| public | srs_error_t | on_rtcp | (char *data, int nb_data) |
| public | srs_error_t | on_rtp | (char *data, int nb_data) |
| public | void | set_state | (SrsRtcNetworkState state) |
| public | virtual bool | is_establelished | () |
| public | std::string | get_peer_ip | () |
| public | int | get_peer_port | () |
| public | virtual srs_error_t | write | (void *buf, size_t size, ssize_t *nwrite) |
| public | void | set_peer_id | (const std::string &ip, int port) |
| public | void | dispose | () |

---

### 3.6 SrsRtcTcpConn（继承: ISrsConnection, ISrsCoroutineHandler, ISrsExecutorHandler）

WebRTC over TCP连接，处理TCP帧读取、STUN握手和TCP包分发。

#### 成员变量

| 访问级别 | 类型 | 名称 | 说明 |
|----------|------|------|------|
| private | SrsRtcConnection * | session_ | 所属RTC连接 |
| private | std::string | ip_ | 客户端IP |
| private | int | port_ | 客户端端口 |
| private | SrsNetworkDelta * | delta_ | 网络delta |
| private | ISrsProtocolReadWriter * | skt_ | TCP连接 |
| private | char * | pkt_ | 包缓存 |
| private | SrsSharedResource\<SrsRtcTcpConn\> * | wrapper_ | 共享资源包装 |
| private | ISrsInterruptable * | owner_coroutine_ | 拥有者协程 |
| private | ISrsContextIdSetter * | owner_cid_ | 拥有者CID |
| private | SrsContextId | cid_ | 上下文ID |

#### 方法签名

| 访问级别 | 返回值 | 方法名 | 参数 | 接口归属 |
|----------|--------|--------|------|----------|
| public | | SrsRtcTcpConn | () | |
| public | | SrsRtcTcpConn | (ISrsProtocolReadWriter *skt, std::string cip, int port) | |
| public | void | setup_owner | (SrsSharedResource\<SrsRtcTcpConn\> *wrapper, ISrsInterruptable *owner_coroutine, ISrsContextIdSetter *owner_cid) | |
| public | ISrsKbpsDelta * | delta | () | |
| public | void | interrupt | () | |
| public | virtual std::string | desc | () | ISrsResource |
| public | virtual const SrsContextId & | get_id | () | ISrsResource |
| public | virtual std::string | remote_ip | () | ISrsConnection |
| public | virtual void | on_executor_done | (ISrsInterruptable *executor) | ISrsExecutorHandler |
| public | virtual srs_error_t | cycle | () | ISrsCoroutineHandler |

---

*对应源码文件：srs_app_rtc_network.hpp/cpp*

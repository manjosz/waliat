---
tags: ['srs', 'streaming', 'server']
---

# 98 RTSP连接

> 对应源码：`src/app/srs_app_rtsp_conn.hpp`（199行）

## 1. 模块概述

本模块实现SRS App层的RTSP连接管理。RTSP在SRS中实际运行于RTC基础设施之上（RTSP-over-RTC架构），通过`SrsRtspConnection`处理DESCRIBE/SETUP/PLAY/TEARDOWN交互，`SrsRtspPlayStream`管理播放协程和Track分发，`SrsRtspTcpNetwork`处理TCP交织传输。

## 2. 类定义

### 2.1 SrsRtspPlayStream（继承: ISrsCoroutineHandler, ISrsRtcSourceChangeCallback）

RTSP播放流，客户端从SRS拉流并播放。每个播放流对应一个协程，管理音视频发送Track。

#### 成员变量

| 访问级别 | 类型 | 名称 | 说明 |
|----------|------|------|------|
| private | SrsContextId | cid_ | 协程上下文ID |
| private | ISrsCoroutine * | trd_ | 协程指针 |
| private | SrsRtspConnection * | session_ | 所属RTSP连接 |
| private | ISrsRequest * | req_ | 客户端请求 |
| private | SrsSharedPtr\<SrsRtspSource\> | source_ | RTSP源（共享指针） |
| private | std::map\<uint32_t, SrsRtspAudioSendTrack *\> | audio_tracks_ | 音频发送Track映射（key: publish_ssrc） |
| private | std::map\<uint32_t, SrsRtspVideoSendTrack *\> | video_tracks_ | 视频发送Track映射（key: publish_ssrc） |
| private | uint32_t | cache_ssrc0_ | Track快速缓存SSRC #0 |
| private | uint32_t | cache_ssrc1_ | Track快速缓存SSRC #1 |
| private | uint32_t | cache_ssrc2_ | Track快速缓存SSRC #2 |
| private | SrsRtspSendTrack * | cache_track0_ | Track快速缓存 #0 |
| private | SrsRtspSendTrack * | cache_track1_ | Track快速缓存 #1 |
| private | SrsRtspSendTrack * | cache_track2_ | Track快速缓存 #2 |
| private | bool | is_started | 播放器是否已启动 |

#### 方法签名

| 访问级别 | 返回值 | 方法名 | 参数 | 接口归属 |
|----------|--------|--------|------|----------|
| public | | SrsRtspPlayStream | (SrsRtspConnection *s, const SrsContextId &cid) | |
| public | | ~SrsRtspPlayStream | () | |
| public | srs_error_t | initialize | (ISrsRequest *request, std::map\<uint32_t, SrsRtcTrackDescription *\> sub_relations) | |
| public | void | on_stream_change | (SrsRtcSourceDescription *desc) | ISrsRtcSourceChangeCallback |
| public | virtual const SrsContextId & | context_id | () | |
| public | virtual srs_error_t | start | () | |
| public | virtual void | stop | () | |
| public | virtual srs_error_t | cycle | () | ISrsCoroutineHandler |
| private | srs_error_t | send_packet | (SrsRtpPacket *&pkt) | |
| public | void | set_all_tracks_status | (bool status) | |

---

### 2.2 SrsRtspConnection（继承: ISrsResource, ISrsDisposingHandler, ISrsExpire, ISrsCoroutineHandler, ISrsStartable）

RTSP连接类，处理客户端与服务端之间的RTSP交互。实现5个接口，管理连接生命周期和会话超时。

#### 成员变量

| 访问级别 | 类型 | 名称 | 说明 |
|----------|------|------|------|
| private | bool | disposing_ | 是否正在销毁 |
| private | srs_utime_t | session_timeout | Session超时时间（STUN ping pong保活） |
| private | srs_utime_t | last_stun_time | 上次STUN时间 |
| private | SrsContextId | cid_ | 协程上下文ID |
| private | ISrsRequest * | request_ | 客户端请求 |
| private | ISrsResourceManager * | manager_ | 连接管理器 |
| private | ISrsCoroutine * | trd_ | 协程（绿色线程） |
| private | std::string | ip_ | 客户端IP |
| private | int | port_ | 客户端端口 |
| private | SrsRtspStack * | rtsp_ | RTSP协议栈 |
| private | std::string | session_id_ | RTSP Session ID |
| private | SrsSharedPtr\<SrsRtspSource\> | source_ | RTSP源（共享指针） |
| private | SrsEphemeralDelta * | delta_ | 增量统计对象 |
| private | ISrsProtocolReadWriter * | skt_ | 传输层读写接口 |
| private | SrsSecurity * | security_ | 安全模块 |
| private | iovec * | cache_iov_ | IO向量缓存 |
| private | SrsBuffer * | cache_buffer_ | 缓冲区缓存 |
| private | std::map\<uint32_t, SrsRtcTrackDescription *\> | tracks_ | Track映射（key: ssrc） |
| private | std::map\<uint32_t, ISrsStreamWriter *\> | networks_ | 网络写入器映射（key: ssrc） |
| private | SrsRtspPlayStream * | player_ | 播放流对象 |

#### 方法签名

| 访问级别 | 返回值 | 方法名 | 参数 | 接口归属 |
|----------|--------|--------|------|----------|
| public | | SrsRtspConnection | (ISrsResourceManager *cm, ISrsProtocolReadWriter *skt, std::string cip, int port) | |
| public | | ~SrsRtspConnection | () | |
| public | virtual void | on_before_dispose | (ISrsResource *c) | ISrsDisposingHandler |
| public | virtual void | on_disposing | (ISrsResource *c) | ISrsDisposingHandler |
| public | virtual srs_error_t | do_send_packet | (SrsRtpPacket *pkt) | |
| public | ISrsKbpsDelta * | delta | () | |
| private | virtual srs_error_t | do_describe | (SrsRtspRequest *req, std::string &sdp) | |
| private | virtual srs_error_t | do_setup | (SrsRtspRequest *req, uint32_t *ssrc) | |
| private | virtual srs_error_t | do_play | (SrsRtspRequest *req, SrsRtspConnection *conn) | |
| private | virtual srs_error_t | do_teardown | () | |
| public | virtual std::string | desc | () | ISrsResource |
| public | virtual const SrsContextId & | get_id | () | ISrsResource |
| public | virtual std::string | remote_ip | () | ISrsConnection |
| public | virtual srs_error_t | start | () | ISrsStartable |
| public | virtual srs_error_t | cycle | () | ISrsCoroutineHandler |
| public | virtual void | expire | () | ISrsExpire |
| public | void | switch_to_context | () | |
| public | const SrsContextId & | context_id | () | |
| public | bool | is_alive | () | |
| public | void | alive | () | |
| private | srs_error_t | do_cycle | () | |
| private | srs_error_t | http_hooks_on_play | (ISrsRequest *req) | |
| private | srs_error_t | get_ssrc_by_stream_id | (uint32_t stream_id, uint32_t *ssrc) | |

---

### 2.3 SrsRtspTcpNetwork（继承: public ISrsStreamWriter）

RTSP over TCP网络写入器，实现交织传输（interleaved），RTP/RTCP数据通过RTSP TCP通道发送。

#### 成员变量

| 访问级别 | 类型 | 名称 | 说明 |
|----------|------|------|------|
| private | ISrsProtocolReadWriter * | skt_ | 传输层读写接口 |
| private | int | channel_ | 交织通道号 |

#### 方法签名

| 访问级别 | 返回值 | 方法名 | 参数 |
|----------|--------|--------|------|
| public | | SrsRtspTcpNetwork | (ISrsProtocolReadWriter *skt, int ch) |
| public | | ~SrsRtspTcpNetwork | () |
| public | virtual srs_error_t | write | (void *buf, size_t size, ssize_t *nwrite) |

## 3. RTSP交互流程

```
客户端 → DESCRIBE → SrsRtspConnection::do_describe()
                     └── 返回SDP（从RTC Source获取Track信息）

客户端 → SETUP    → SrsRtspConnection::do_setup()
                     └── 分配SSRC，创建SrsRtspTcpNetwork

客户端 → PLAY     → SrsRtspConnection::do_play()
                     └── 创建SrsRtspPlayStream，启动播放协程

播放协程 → cycle() → source_->create_consumer()
                     └── 消费RTP包 → send_packet() → SrsRtspTcpNetwork::write()

客户端 → TEARDOWN → SrsRtspConnection::do_teardown()
```

## 4. RTSP-over-RTC架构

SRS的RTSP实现复用了RTC基础设施：Track描述使用`SrsRtcTrackDescription`，Source使用`SrsRtspSource`（内部桥接`SrsRtcSource`），流变更回调使用`ISrsRtcSourceChangeCallback`。

---

*对应源码文件：srs_app_rtsp_conn.hpp/cpp*

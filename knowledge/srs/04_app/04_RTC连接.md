---
tags: ['srs', 'streaming', 'server']
---

# 91 RTC连接

> 对应源码：`src/app/srs_app_rtc_conn.hpp`（650行）

## 1. 模块概述

本模块实现SRS App层的WebRTC连接管理，包含传输层抽象（DTLS/SRTP加密双路径）、PLI请求工作协程、播放流/发布流子协程、RTCP定时反馈，以及核心连接类`SrsRtcConnection`——它实现了3个接口（ISrsResource/ISrsDisposingHandler/ISrsExpire），管理单个WebRTC Peer Connection的完整生命周期（ICE/DTLS协商、SDP交换、RTP收发、NACK/PLI反馈、连接超时清理）。

## 2. 常量定义

| 常量名 | 类型 | 值 | 说明 |
|--------|------|----|------|
| kSR | uint8_t | 200 | RTCP Sender Report 报文类型 |
| kRR | uint8_t | 201 | RTCP Receiver Report 报文类型 |
| kSDES | uint8_t | 202 | RTCP SDES 报文类型 |
| kBye | uint8_t | 203 | RTCP BYE 报文类型 |
| kApp | uint8_t | 204 | RTCP APP 报文类型 |
| kRtpFb | uint8_t | 205 | RTCP RTP Feedback 报文类型（RFC4585） |
| kPsFb | uint8_t | 206 | RTCP Payload-Specific Feedback 报文类型（RFC4585） |
| kXR | uint8_t | 207 | RTCP Extended Report 报文类型 |

## 3. 类定义

### 3.1 ISrsRtcTransport（继承: public ISrsDtlsCallback）

RTC传输层抽象接口，继承DTLS回调接口，定义DTLS握手和SRTP加解密的标准操作集。

#### 方法签名

| 访问级别 | 返回值 | 方法名 | 参数 | 归属接口 |
|----------|--------|--------|------|----------|
| public | | ISrsRtcTransport | () | 自身 |
| public virtual | | ~ISrsRtcTransport | () | 自身 |
| public pure virtual | srs_error_t | initialize | (SrsSessionConfig *cfg) | 自身 |
| public pure virtual | srs_error_t | start_active_handshake | () | 自身 |
| public pure virtual | srs_error_t | on_dtls | (char *data, int nb_data) | 自身 |
| public pure virtual | srs_error_t | on_dtls_alert | (std::string type, std::string desc) | 自身 |
| public pure virtual | srs_error_t | protect_rtp | (void *packet, int *nb_cipher) | 自身 |
| public pure virtual | srs_error_t | protect_rtcp | (void *packet, int *nb_cipher) | 自身 |
| public pure virtual | srs_error_t | unprotect_rtp | (void *packet, int *nb_plaintext) | 自身 |
| public pure virtual | srs_error_t | unprotect_rtcp | (void *packet, int *nb_plaintext) | 自身 |

---

### 3.2 SrsSecurityTransport（继承: public ISrsRtcTransport）

安全传输层实现，使用完整的DTLS/SRTP保护数据通道。

#### 成员变量

```
private:
    ISrsRtcNetwork *network_;     // 底层网络抽象
    SrsDtls *dtls_;               // DTLS协议实例
    SrsSRTP *srtp_;               // SRTP协议实例
    bool handshake_done_;         // 握手是否完成
```

#### 方法签名

| 访问级别 | 返回值 | 方法名 | 参数 | 归属接口 |
|----------|--------|--------|------|----------|
| public | | SrsSecurityTransport | (ISrsRtcNetwork *s) | 自身 |
| public virtual | | ~SrsSecurityTransport | () | 自身 |
| public | srs_error_t | initialize | (SrsSessionConfig *cfg) | ISrsRtcTransport |
| public | srs_error_t | start_active_handshake | () | ISrsRtcTransport |
| public | srs_error_t | on_dtls | (char *data, int nb_data) | ISrsRtcTransport |
| public | srs_error_t | on_dtls_alert | (std::string type, std::string desc) | ISrsRtcTransport |
| public | srs_error_t | protect_rtp | (void *packet, int *nb_cipher) | ISrsRtcTransport |
| public | srs_error_t | protect_rtcp | (void *packet, int *nb_cipher) | ISrsRtcTransport |
| public | srs_error_t | unprotect_rtp | (void *packet, int *nb_plaintext) | ISrsRtcTransport |
| public | srs_error_t | unprotect_rtcp | (void *packet, int *nb_plaintext) | ISrsRtcTransport |
| public virtual | srs_error_t | on_dtls_handshake_done | () | ISrsDtlsCallback |
| public virtual | srs_error_t | on_dtls_application_data | (const char *data, const int len) | ISrsDtlsCallback |
| public virtual | srs_error_t | write_dtls_data | (void *data, int size) | ISrsDtlsCallback |
| private | srs_error_t | srtp_initialize | () | 内部 |

---

### 3.3 SrsSemiSecurityTransport（继承: public SrsSecurityTransport）

半安全传输层，继承安全传输层，仅覆盖SRTP加解密方法。实现SRTP解密但不加密（仅接收方向安全）。

#### 方法签名

| 访问级别 | 返回值 | 方法名 | 参数 | 归属接口 |
|----------|--------|--------|------|----------|
| public | | SrsSemiSecurityTransport | (ISrsRtcNetwork *s) | 自身 |
| public virtual | | ~SrsSemiSecurityTransport | () | 自身 |
| public | srs_error_t | protect_rtp | (void *packet, int *nb_cipher) | ISrsRtcTransport |
| public | srs_error_t | protect_rtcp | (void *packet, int *nb_cipher) | ISrsRtcTransport |
| public | srs_error_t | unprotect_rtp | (void *packet, int *nb_plaintext) | ISrsRtcTransport |
| public | srs_error_t | unprotect_rtcp | (void *packet, int *nb_plaintext) | ISrsRtcTransport |

---

### 3.4 SrsPlaintextTransport（继承: public ISrsRtcTransport）

明文传输层，无DTLS或SRTP保护，所有加解密操作为透传。

#### 成员变量

```
private:
    ISrsRtcNetwork *network_;     // 底层网络抽象
```

#### 方法签名

| 访问级别 | 返回值 | 方法名 | 参数 | 归属接口 |
|----------|--------|--------|------|----------|
| public | | SrsPlaintextTransport | (ISrsRtcNetwork *s) | 自身 |
| public virtual | | ~SrsPlaintextTransport | () | 自身 |
| public virtual | srs_error_t | initialize | (SrsSessionConfig *cfg) | ISrsRtcTransport |
| public virtual | srs_error_t | start_active_handshake | () | ISrsRtcTransport |
| public virtual | srs_error_t | on_dtls | (char *data, int nb_data) | ISrsRtcTransport |
| public virtual | srs_error_t | on_dtls_alert | (std::string type, std::string desc) | ISrsRtcTransport |
| public virtual | srs_error_t | on_dtls_handshake_done | () | ISrsDtlsCallback |
| public virtual | srs_error_t | on_dtls_application_data | (const char *data, const int len) | ISrsDtlsCallback |
| public virtual | srs_error_t | write_dtls_data | (void *data, int size) | ISrsDtlsCallback |
| public | srs_error_t | protect_rtp | (void *packet, int *nb_cipher) | ISrsRtcTransport |
| public | srs_error_t | protect_rtcp | (void *packet, int *nb_cipher) | ISrsRtcTransport |
| public | srs_error_t | unprotect_rtp | (void *packet, int *nb_plaintext) | ISrsRtcTransport |
| public | srs_error_t | unprotect_rtcp | (void *packet, int *nb_plaintext) | ISrsRtcTransport |

#### 传输层继承关系

```
ISrsRtcTransport (ISrsDtlsCallback)
├── SrsSecurityTransport        // 完整DTLS+SRTP
│   └── SrsSemiSecurityTransport // 半安全：仅解密
└── SrsPlaintextTransport        // 明文透传
```

---

### 3.5 ISrsRtcPLIWorkerHandler（无继承）

PLI（Picture Loss Indication）请求处理器接口，由播放流实现，供PLI工作协程回调。

#### 方法签名

| 访问级别 | 返回值 | 方法名 | 参数 | 归属接口 |
|----------|--------|--------|------|----------|
| public | | ISrsRtcPLIWorkerHandler | () | 自身 |
| public virtual | | ~ISrsRtcPLIWorkerHandler | () | 自身 |
| public pure virtual | srs_error_t | do_request_keyframe | (uint32_t ssrc, SrsContextId cid) | 自身 |

---

### 3.6 SrsRtcPLIWorker（继承: public ISrsCoroutineHandler）

PLI请求工作协程，异步处理关键帧请求，避免阻塞网络协程。

#### 成员变量

```
private:
    ISrsCoroutine *trd_;                         // 协程实例
    srs_cond_t wait_;                            // 条件变量
    ISrsRtcPLIWorkerHandler *handler_;           // PLI处理器回调
    std::map<uint32_t, SrsContextId> plis_;      // 待处理PLI队列（key=SSRC, value=请求者CID）
```

#### 方法签名

| 访问级别 | 返回值 | 方法名 | 参数 | 归属接口 |
|----------|--------|--------|------|----------|
| public | | SrsRtcPLIWorker | (ISrsRtcPLIWorkerHandler *h) | 自身 |
| public virtual | | ~SrsRtcPLIWorker | () | 自身 |
| public virtual | srs_error_t | start | () | 自身 |
| public virtual | void | request_keyframe | (uint32_t ssrc, SrsContextId cid) | 自身 |
| public virtual | srs_error_t | cycle | () | ISrsCoroutineHandler |

---

### 3.7 SrsRtcAsyncCallOnStop（继承: public ISrsAsyncCallTask）

RTC停止异步任务，用于在连接停止时异步通知源管理器清理资源。

#### 成员变量

```
private:
    SrsContextId cid_;       // 连接上下文ID
    ISrsRequest *req_;       // 请求对象
```

#### 方法签名

| 访问级别 | 返回值 | 方法名 | 参数 | 归属接口 |
|----------|--------|--------|------|----------|
| public | | SrsRtcAsyncCallOnStop | (SrsContextId c, ISrsRequest *r) | 自身 |
| public virtual | | ~SrsRtcAsyncCallOnStop | () | 自身 |
| public virtual | srs_error_t | call | () | ISrsAsyncCallTask |
| public virtual | std::string | to_string | () | ISrsAsyncCallTask |

---

### 3.8 SrsRtcPlayStream（继承: public ISrsCoroutineHandler, ISrsReloadHandler, ISrsRtcPLIWorkerHandler, ISrsRtcSourceChangeCallback）

RTC播放流，客户端从SRS拉取并播放流。运行独立协程，管理音频/视频发送轨道，处理RTCP反馈（NACK/PLI/XR/RR）。

#### 成员变量

```
private:
    SrsContextId cid_;                                                // 协程上下文ID
    SrsFastCoroutine *trd_;                                          // 协程实例
    SrsRtcConnection *session_;                                      // 所属连接
    SrsRtcPLIWorker *pli_worker_;                                    // PLI工作协程

private:
    ISrsRequest *req_;                                               // 请求对象
    SrsSharedPtr<SrsRtcSource> source_;                              // RTC媒体源
    std::map<uint32_t, SrsRtcAudioSendTrack *> audio_tracks_;       // 音频发送轨道（key=publish_ssrc）
    std::map<uint32_t, SrsRtcVideoSendTrack *> video_tracks_;       // 视频发送轨道（key=publish_ssrc）
    SrsErrorPithyPrint *nack_epp_;                                   // NACK错误精简打印

private:
    uint32_t cache_ssrc0_;            // 快速缓存SSRC-0
    uint32_t cache_ssrc1_;            // 快速缓存SSRC-1
    uint32_t cache_ssrc2_;            // 快速缓存SSRC-2
    SrsRtcSendTrack *cache_track0_;   // 快速缓存Track-0
    SrsRtcSendTrack *cache_track1_;   // 快速缓存Track-1
    SrsRtcSendTrack *cache_track2_;   // 快速缓存Track-2

private:
    int mw_msgs_;              // 合并写消息计数
    bool realtime_;            // 是否实时模式
    bool nack_enabled_;        // 是否启用NACK
    bool nack_no_copy_;        // NACK是否零拷贝
    bool is_started_;          // 播放是否已启动
```

#### 方法签名

| 访问级别 | 返回值 | 方法名 | 参数 | 归属接口 |
|----------|--------|--------|------|----------|
| public | | SrsRtcPlayStream | (SrsRtcConnection *s, const SrsContextId &cid) | 自身 |
| public virtual | | ~SrsRtcPlayStream | () | 自身 |
| public | srs_error_t | initialize | (ISrsRequest *request, std::map<uint32_t, SrsRtcTrackDescription *> sub_relations) | 自身 |
| public | void | on_stream_change | (SrsRtcSourceDescription *desc) | ISrsRtcSourceChangeCallback |
| public virtual | const SrsContextId & | context_id | () | 自身 |
| public virtual | srs_error_t | start | () | 自身 |
| public virtual | void | stop | () | 自身 |
| public virtual | srs_error_t | cycle | () | ISrsCoroutineHandler |
| private | srs_error_t | send_packet | (SrsRtpPacket *&pkt) | 内部 |
| public | void | set_all_tracks_status | (bool status) | 自身 |
| public | srs_error_t | on_rtcp | (SrsRtcpCommon *rtcp) | 自身 |
| private | srs_error_t | on_rtcp_xr | (SrsRtcpXr *rtcp) | 内部 |
| private | srs_error_t | on_rtcp_nack | (SrsRtcpNack *rtcp) | 内部 |
| private | srs_error_t | on_rtcp_ps_feedback | (SrsRtcpFbCommon *rtcp) | 内部 |
| private | srs_error_t | on_rtcp_rr | (SrsRtcpRR *rtcp) | 内部 |
| private | uint32_t | get_video_publish_ssrc | (uint32_t play_ssrc) | 内部 |
| public virtual | srs_error_t | do_request_keyframe | (uint32_t ssrc, SrsContextId cid) | ISrsRtcPLIWorkerHandler |

---

### 3.9 SrsRtcPublishRtcpTimer（继承: public ISrsFastTimer）

发布流RTCP反馈定时器，周期性发送RTCP报告。

#### 成员变量

```
private:
    SrsRtcPublishStream *p_;     // 所属发布流
    srs_mutex_t lock_;           // 互斥锁
```

#### 方法签名

| 访问级别 | 返回值 | 方法名 | 参数 | 归属接口 |
|----------|--------|--------|------|----------|
| public | | SrsRtcPublishRtcpTimer | (SrsRtcPublishStream *p) | 自身 |
| public virtual | | ~SrsRtcPublishRtcpTimer | () | 自身 |
| private | srs_error_t | on_timer | (srs_utime_t interval) | ISrsFastTimer |

---

### 3.10 SrsRtcPublishTwccTimer（继承: public ISrsFastTimer）

发布流TWCC（Transport-Wide Congestion Control）反馈定时器，周期性发送TWCC反馈报文。

#### 成员变量

```
private:
    SrsRtcPublishStream *p_;     // 所属发布流
    srs_mutex_t lock_;           // 互斥锁
```

#### 方法签名

| 访问级别 | 返回值 | 方法名 | 参数 | 归属接口 |
|----------|--------|--------|------|----------|
| public | | SrsRtcPublishTwccTimer | (SrsRtcPublishStream *p) | 自身 |
| public virtual | | ~SrsRtcPublishTwccTimer | () | 自身 |
| private | srs_error_t | on_timer | (srs_utime_t interval) | ISrsFastTimer |

---

### 3.11 SrsRtcAsyncCallOnUnpublish（继承: public ISrsAsyncCallTask）

RTC取消发布异步任务，用于在发布停止时异步通知源管理器清理资源。

#### 成员变量

```
private:
    SrsContextId cid_;       // 连接上下文ID
    ISrsRequest *req_;       // 请求对象
```

#### 方法签名

| 访问级别 | 返回值 | 方法名 | 参数 | 归属接口 |
|----------|--------|--------|------|----------|
| public | | SrsRtcAsyncCallOnUnpublish | (SrsContextId c, ISrsRequest *r) | 自身 |
| public virtual | | ~SrsRtcAsyncCallOnUnpublish | () | 自身 |
| public virtual | srs_error_t | call | () | ISrsAsyncCallTask |
| public virtual | std::string | to_string | () | ISrsAsyncCallTask |

---

### 3.12 SrsRtcPublishStream（继承: public ISrsRtpPacketDecodeHandler, ISrsRtcPublishStream, ISrsRtcPLIWorkerHandler）

RTC发布流，客户端向SRS推送流。管理音频/视频接收轨道，处理RTP解密/解包、TWCC反馈、RTCP定时报告、NACK重传请求、PLI关键帧请求。

#### 成员变量

```
private:
    SrsRtcPublishRtcpTimer *timer_rtcp_;     // RTCP定时器
    SrsRtcPublishTwccTimer *timer_twcc_;     // TWCC定时器

private:
    SrsContextId cid_;                       // 协程上下文ID
    uint64_t nn_audio_frames_;               // 音频帧计数
    SrsRtcPLIWorker *pli_worker_;            // PLI工作协程
    SrsErrorPithyPrint *twcc_epp_;           // TWCC错误精简打印

private:
    SrsRtcConnection *session_;              // 所属连接
    uint16_t pt_to_drop_;                    // 需要丢弃的payload type
    bool nack_enabled_;                      // 是否启用NACK
    bool nack_no_copy_;                      // NACK是否零拷贝
    bool twcc_enabled_;                      // 是否启用TWCC

private:
    bool request_keyframe_;                  // 是否请求关键帧
    SrsErrorPithyPrint *pli_epp_;            // PLI错误精简打印

private:
    ISrsRequest *req_;                       // 请求对象
    SrsSharedPtr<SrsRtcSource> source_;      // RTC媒体源
    int nn_simulate_nack_drop_;              // NACK丢包模拟计数

private:
    std::vector<SrsRtcAudioRecvTrack *> audio_tracks_;   // 音频接收轨道列表
    std::vector<SrsRtcVideoRecvTrack *> video_tracks_;   // 视频接收轨道列表

private:
    int twcc_id_;                            // TWCC序列ID
    uint8_t twcc_fb_count_;                  // TWCC反馈计数
    SrsRtcpTWCC rtcp_twcc_;                  // TWCC RTCP报文
    SrsRtpExtensionTypes extension_types_;   // RTP扩展类型映射
    bool is_started_;                        // 发布是否已启动
    srs_utime_t last_time_send_twcc_;        // 上次发送TWCC时间
```

#### 方法签名

| 访问级别 | 返回值 | 方法名 | 参数 | 归属接口 |
|----------|--------|--------|------|----------|
| public | | SrsRtcPublishStream | (SrsRtcConnection *session, const SrsContextId &cid) | 自身 |
| public virtual | | ~SrsRtcPublishStream | () | 自身 |
| public | srs_error_t | initialize | (ISrsRequest *req, SrsRtcSourceDescription *stream_desc) | 自身 |
| public | srs_error_t | start | () | 自身 |
| public | void | set_all_tracks_status | (bool status) | 自身 |
| public virtual | const SrsContextId & | context_id | () | ISrsRtcPublishStream |
| private | srs_error_t | send_rtcp_rr | () | 内部 |
| private | srs_error_t | send_rtcp_xr_rrtr | () | 内部 |
| public | srs_error_t | on_rtp_cipher | (char *buf, int nb_buf) | 自身 |
| public | srs_error_t | on_rtp_plaintext | (char *buf, int nb_buf) | 自身 |
| private | srs_error_t | do_on_rtp_plaintext | (SrsRtpPacket *&pkt, SrsBuffer *buf) | 内部 |
| public | srs_error_t | check_send_nacks | () | 自身 |
| public virtual | void | on_before_decode_payload | (SrsRtpPacket *pkt, SrsBuffer *buf, ISrsRtpPayloader **ppayload, SrsRtpPacketPayloadType *ppt) | ISrsRtpPacketDecodeHandler |
| private | srs_error_t | send_periodic_twcc | () | 内部 |
| public | srs_error_t | on_rtcp | (SrsRtcpCommon *rtcp) | 自身 |
| private | srs_error_t | on_rtcp_sr | (SrsRtcpSR *rtcp) | 内部 |
| private | srs_error_t | on_rtcp_xr | (SrsRtcpXr *rtcp) | 内部 |
| public | void | request_keyframe | (uint32_t ssrc, SrsContextId cid) | 自身 |
| public virtual | srs_error_t | do_request_keyframe | (uint32_t ssrc, SrsContextId cid) | ISrsRtcPLIWorkerHandler |
| public | void | simulate_nack_drop | (int nn) | 自身 |
| private | void | simulate_drop_packet | (SrsRtpHeader *h, int nn_bytes) | 内部 |
| private | srs_error_t | on_twcc | (uint16_t sn) | 内部 |
| private | SrsRtcAudioRecvTrack * | get_audio_track | (uint32_t ssrc) | 内部 |
| private | SrsRtcVideoRecvTrack * | get_video_track | (uint32_t ssrc) | 内部 |
| private | void | update_rtt | (uint32_t ssrc, int rtt) | 内部 |
| private | void | update_send_report_time | (uint32_t ssrc, const SrsNtp &ntp, uint32_t rtp_time) | 内部 |

---

### 3.13 SrsRtcConnectionNackTimer（继承: public ISrsFastTimer）

连接级NACK反馈定时器，周期性检查并重传丢失的RTP包。

#### 成员变量

```
private:
    SrsRtcConnection *p_;     // 所属连接
    srs_mutex_t lock_;        // 互斥锁
```

#### 方法签名

| 访问级别 | 返回值 | 方法名 | 参数 | 归属接口 |
|----------|--------|--------|------|----------|
| public | | SrsRtcConnectionNackTimer | (SrsRtcConnection *p) | 自身 |
| public virtual | | ~SrsRtcConnectionNackTimer | () | 自身 |
| private | srs_error_t | on_timer | (srs_utime_t interval) | ISrsFastTimer |

---

### 3.14 ISrsExecRtcAsyncTask（无继承）

RTC异步任务执行器接口，用于将异步任务派发到执行器上下文。

#### 方法签名

| 访问级别 | 返回值 | 方法名 | 参数 | 归属接口 |
|----------|--------|--------|------|----------|
| public | | ISrsExecRtcAsyncTask | () | 自身 |
| public virtual | | ~ISrsExecRtcAsyncTask | () | 自身 |
| public pure virtual | srs_error_t | exec_rtc_async_work | (ISrsAsyncCallTask *t) | 自身 |

---

### 3.15 SrsRtcConnection（继承: public ISrsResource, ISrsDisposingHandler, ISrsExpire）

WebRTC对等连接核心类，SDP级别的连接对象。管理播放流和发布流的创建与生命周期，协调ICE/DTLS协商，收发RTP/RTCP报文，处理NACK重传和PLI关键帧请求。连接超时由STUN保活机制维持。

#### 成员变量

```
public:
    bool disposing_;          // 是否正在销毁

private:
    ISrsExecRtcAsyncTask *exec_;     // 异步任务执行器

private:
    iovec *cache_iov_;               // IO向量缓存
    SrsBuffer *cache_buffer_;        // 缓冲区

private:
    std::map<std::string, SrsRtcPlayStream *> players_;         // 播放流集合（key=stream_id）
    std::map<uint32_t, SrsRtcPlayStream *> players_ssrc_map_;   // 播放流SSRC映射
    std::map<std::string, SrsRtcPublishStream *> publishers_;   // 发布流集合（key=stream_id）
    std::map<uint32_t, SrsRtcPublishStream *> publishers_ssrc_map_; // 发布流SSRC映射

private:
    std::string username_;           // 本地:远程用户名（如 m5x0n128:jvOm）
    std::string token_;              // 随机令牌（用于WHIP DELETE验证等）
    SrsRtcNetworks *networks_;       // 网络组（每个网络有独立的DTLS/SRTP上下文）

private:
    srs_utime_t session_timeout_;    // 会话超时时间
    srs_utime_t last_stun_time_;     // 上次STUN保活时间

private:
    SrsContextId cid_;               // 调试用上下文ID
    ISrsRequest *req_;               // 请求对象
    SrsSdp remote_sdp_;              // 远端SDP
    SrsSdp local_sdp_;               // 本地SDP

private:
    int twcc_id_;                    // TWCC ID
    int nn_simulate_player_nack_drop_; // 播放器NACK丢包模拟计数
    SrsErrorPithyPrint *pli_epp_;    // PLI错误精简打印
    bool nack_enabled_;              // 是否启用NACK
```

#### 方法签名

| 访问级别 | 返回值 | 方法名 | 参数 | 归属接口 |
|----------|--------|--------|------|----------|
| public | | SrsRtcConnection | (ISrsExecRtcAsyncTask *exec, const SrsContextId &cid) | 自身 |
| public virtual | | ~SrsRtcConnection | () | 自身 |
| public virtual | void | on_before_dispose | (ISrsResource *c) | ISrsDisposingHandler |
| public virtual | void | on_disposing | (ISrsResource *c) | ISrsDisposingHandler |
| public | SrsSdp * | get_local_sdp | () | 自身 |
| public | void | set_local_sdp | (const SrsSdp &sdp) | 自身 |
| public | SrsSdp * | get_remote_sdp | () | 自身 |
| public | void | set_remote_sdp | (const SrsSdp &sdp) | 自身 |
| public | void | set_state_as_waiting_stun | () | 自身 |
| public | std::string | username | () | 自身 |
| public | std::string | token | () | 自身 |
| public virtual | ISrsKbpsDelta * | delta | () | 自身 |
| public virtual | const SrsContextId & | get_id | () | ISrsResource |
| public virtual | std::string | desc | () | ISrsResource |
| public virtual | void | expire | () | ISrsExpire |
| public | void | switch_to_context | () | 自身 |
| public | const SrsContextId & | context_id | () | 自身 |
| public | srs_error_t | add_publisher | (SrsRtcUserConfig *ruc, SrsSdp &local_sdp) | 自身 |
| public | srs_error_t | add_player | (SrsRtcUserConfig *ruc, SrsSdp &local_sdp) | 自身 |
| public | srs_error_t | initialize | (ISrsRequest *r, bool dtls, bool srtp, std::string username) | 自身 |
| public | srs_error_t | on_rtp_cipher | (char *data, int nb_data) | 自身 |
| public | srs_error_t | on_rtp_plaintext | (char *data, int nb_data) | 自身 |
| private | srs_error_t | find_publisher | (char *buf, int size, SrsRtcPublishStream **ppublisher) | 内部 |
| public | srs_error_t | on_rtcp | (char *data, int nb_data) | 自身 |
| private | srs_error_t | dispatch_rtcp | (SrsRtcpCommon *rtcp) | 内部 |
| public | srs_error_t | on_rtcp_feedback_twcc | (char *buf, int nb_buf) | 自身 |
| public | srs_error_t | on_rtcp_feedback_remb | (SrsRtcpFbCommon *rtcp) | 自身 |
| public | srs_error_t | on_dtls_handshake_done | () | 自身 |
| public | srs_error_t | on_dtls_alert | (std::string type, std::string desc) | 自身 |
| public | bool | is_alive | () | 自身 |
| public | void | alive | () | 自身 |
| public | SrsRtcUdpNetwork * | udp | () | 自身 |
| public | SrsRtcTcpNetwork * | tcp | () | 自身 |
| public | srs_error_t | send_rtcp | (char *data, int nb_data) | 自身 |
| public | void | check_send_nacks | (SrsRtpNackForReceiver *nack, uint32_t ssrc, uint32_t &sent_nacks, uint32_t &timeout_nacks) | 自身 |
| public | srs_error_t | send_rtcp_rr | (uint32_t ssrc, SrsRtpRingBuffer *rtp_queue, const uint64_t &last_send_systime, const SrsNtp &last_send_ntp) | 自身 |
| public | srs_error_t | send_rtcp_xr_rrtr | (uint32_t ssrc) | 自身 |
| public | srs_error_t | send_rtcp_fb_pli | (uint32_t ssrc, const SrsContextId &cid_of_subscriber) | 自身 |
| public | void | simulate_nack_drop | (int nn) | 自身 |
| public | void | simulate_player_drop_packet | (SrsRtpHeader *h, int nn_bytes) | 自身 |
| public | srs_error_t | do_send_packet | (SrsRtpPacket *pkt) | 自身 |
| public | void | set_all_tracks_status | (std::string stream_uri, bool is_publish, bool status) | 自身 |
| public | srs_error_t | on_binding_request | (SrsStunPacket *r, std::string &ice_pwd) | 自身 |
| private | srs_error_t | negotiate_publish_capability | (SrsRtcUserConfig *ruc, SrsRtcSourceDescription *stream_desc) | 内部 |
| private | srs_error_t | generate_publish_local_sdp | (ISrsRequest *req, SrsSdp &local_sdp, SrsRtcSourceDescription *stream_desc, bool unified_plan, bool audio_before_video) | 内部 |
| private | srs_error_t | generate_publish_local_sdp_for_audio | (SrsSdp &local_sdp, SrsRtcSourceDescription *stream_desc) | 内部 |
| private | srs_error_t | generate_publish_local_sdp_for_video | (SrsSdp &local_sdp, SrsRtcSourceDescription *stream_desc, bool unified_plan) | 内部 |
| private | srs_error_t | negotiate_play_capability | (SrsRtcUserConfig *ruc, std::map<uint32_t, SrsRtcTrackDescription *> &sub_relations) | 内部 |
| private | srs_error_t | generate_play_local_sdp | (ISrsRequest *req, SrsSdp &local_sdp, SrsRtcSourceDescription *stream_desc, bool unified_plan, bool audio_before_video) | 内部 |
| private | srs_error_t | generate_play_local_sdp_for_audio | (SrsSdp &local_sdp, SrsRtcSourceDescription *stream_desc, std::string cname) | 内部 |
| private | srs_error_t | generate_play_local_sdp_for_video | (SrsSdp &local_sdp, SrsRtcSourceDescription *stream_desc, bool unified_plan, std::string cname) | 内部 |
| private | srs_error_t | create_player | (ISrsRequest *request, std::map<uint32_t, SrsRtcTrackDescription *> sub_relations) | 内部 |
| private | srs_error_t | create_publisher | (ISrsRequest *request, SrsRtcSourceDescription *stream_desc) | 内部 |

## 4. 架构关系

```
SrsRtcConnection（Peer Connection 核心）
├── SrsRtcNetworks（网络组）
│   ├── ISrsRtcNetwork → ISrsRtcTransport
│   │   ├── SrsSecurityTransport（完整DTLS+SRTP）
│   │   │   └── SrsSemiSecurityTransport（仅解密）
│   │   └── SrsPlaintextTransport（明文）
│   └── DTLS/SRTP 握手流程
├── SrsRtcPlayStream[]（播放流，独立协程）
│   ├── SrsRtcAudioSendTrack[]（音频发送轨道）
│   ├── SrsRtcVideoSendTrack[]（视频发送轨道）
│   └── SrsRtcPLIWorker（PLI异步工作协程）
├── SrsRtcPublishStream[]（发布流）
│   ├── SrsRtcAudioRecvTrack[]（音频接收轨道）
│   ├── SrsRtcVideoRecvTrack[]（视频接收轨道）
│   ├── SrsRtcPublishRtcpTimer（RTCP定时器）
│   └── SrsRtcPublishTwccTimer（TWCC定时器）
├── SrsRtcConnectionNackTimer（连接级NACK定时器）
├── ISrsExecRtcAsyncTask（异步任务执行器）
└── 异步任务
    ├── SrsRtcAsyncCallOnStop
    └── SrsRtcAsyncCallOnUnpublish
```

## 5. 连接生命周期

```
ICE协商 → DTLS握手 → SDP交换（add_publisher/add_player）
    → 创建PlayStream/PublishStream → 开始收发RTP
    → STUN保活 → 超时/手动关闭
    → AsyncCallOnStop/OnUnpublish → 资源清理
```

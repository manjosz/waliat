---
tags: ['srs', 'streaming', 'server', 'protocol']
---

# SRS WebRTC协议实现

> **版本**: v2.0
> **更新日期**: 2026-04-21
> **适用版本**: SRS 最新版
> **相关源码**:
> - `src/app/srs_app_rtc_server.cpp/h` — WebRTC 服务器入口
> - `src/app/srs_app_rtc_conn.cpp/h` — WebRTC 连接 (SrsRtcConnection)
> - `src/app/srs_app_rtc_source.cpp/h` — WebRTC 媒体源
> - `src/app/srs_app_rtc_dtls.cpp/h` — DTLS 握手与加密
> - `src/app/srs_app_rtc_network.cpp/h` — 网络传输层
> - `src/app/srs_app_rtc_codec.cpp/h` — 音视频转码
> - `src/app/srs_app_rtc_api.cpp/h` — HTTP API
> - `src/protocol/srs_protocol_rtc_stun.cpp/h` — STUN 协议
> - `src/protocol/srs_protocol_sdp.cpp/h` — SDP 协议
> - `src/kernel/srs_kernel_rtc_rtp.cpp/h` — RTP 协议
> - `src/kernel/srs_kernel_rtc_rtcp.cpp/h` — RTCP 协议

---

## 1. WebRTC 架构概览

### 1.1 SRS WebRTC 模块结构

```
webrtc/
├── srs_app_rtc_server.cpp/h    # WebRTC 服务器，监听端口，处理连接
├── srs_app_rtc_conn.cpp/h      # WebRTC 连接，SDP 协商，媒体会话
├── srs_app_rtc_source.cpp/h    # WebRTC 媒体源，数据分发
├── srs_app_rtc_dtls.cpp/h      # DTLS 证书、握手、SRTP 加密
├── srs_app_rtc_network.cpp/h   # UDP/TCP 网络传输层
├── srs_app_rtc_codec.cpp/h     # 音频转码 (SrsAudioTranscoder)
├── srs_app_rtc_api.cpp/h       # HTTP API (/rtc/v1/play/, /rtc/v1/publish/)
└── protocol/
    ├── srs_protocol_rtc_stun.cpp/h # STUN 协议 (NAT 穿透)
    ├── srs_protocol_sdp.cpp/h      # SDP 解析与生成
    ├── srs_kernel_rtc_rtp.cpp/h    # RTP 包封装与解析
    └── srs_kernel_rtc_rtcp.cpp/h   # RTCP (SR/RR/NACK/TWCC)
```

### 1.2 WebRTC 连接建立流程

```
浏览器                          SRS
  │                              │
  │── POST /rtc/v1/play/ ──────→│  SrsGoApiRtcPlay (srs_app_rtc_api.cpp)
  │                              │  生成 Offer SDP
  │←── 200 OK {sdp: Offer} ──────│
  │                              │
  │── POST /rtc/v1/publish/ ───→│  SrsGoApiRtcPublish
  │                              │  交换 SDP
  │←── 200 OK {sdp: Answer} ────│
  │                              │
  │── UDP: STUN Binding Request ─→│  SrsStunPacket (srs_protocol_rtc_stun.cpp)
  │←── UDP: STUN Binding Response──│
  │                              │
  │── UDP: DTLS ClientHello ────→│  SrsDtls (srs_app_rtc_dtls.cpp)
  │←── UDP: DTLS ServerHello ────│
  │── ... DTLS 握手 ...          │
  │                              │
  │── SRTP 包 ─────────────────→│  SrsDtls + srtp2
  │←── SRTP 包 ────────────────│
  │                              │
  │     WebRTC 连接建立          │
```

---

## 2. SrsDtls - DTLS 握手与加密

### 2.1 证书管理

```cpp
// src/app/srs_app_rtc_dtls.hpp
class SrsDtlsCertificate
{
private:
    std::string fingerprint_;
    bool ecdsa_mode_;
    X509 *dtls_cert_;         // DTLS 证书
    EVP_PKEY *dtls_pkey_;     // 私钥
    EC_KEY *eckey_;           // ECDSA 密钥

public:
    srs_error_t initialize();
    X509* get_cert();
    EVP_PKEY* get_public_key();
    EC_KEY* get_ecdsa_key();
    std::string get_fingerprint();  // SHA-256 指纹
    bool is_ecdsa();
};

// 全局单例证书
extern SrsDtlsCertificate* _srs_rtc_dtls_certificate;
```

### 2.2 DTLS 角色与状态

```cpp
// src/app/srs_app_rtc_dtls.hpp
enum SrsDtlsRole {
    SrsDtlsRoleClient,   // 主动发起握手 (推流端)
    SrsDtlsRoleServer    // 被动等待握手 (播放端)
};

enum SrsDtlsState {
    SrsDtlsStateInit = 0,
    SrsDtlsStateHandshake = 1,
    SrsDtlsStateEstablished = 2,
    SrsDtlsStateClosed = 3,
};
```

### 2.3 SrsDtls 连接

```cpp
// src/app/srs_app_rtc_dtls.hpp
class SrsDtls
{
private:
    SrsDtlsRole role_;
    SrsDtlsState state_;
    SSL* ssl_;
    BIO* bio_read_;
    BIO* bio_write_;

private:
    // SRTP 相关
    srtp_t srtp_send_;
    srtp_t srtp_recv_;

public:
    // 初始化为 Client 或 Server 角色
    virtual srs_error_t initialize(SrsDtlsRole role, SrsDtlsCertificate* cert);
    // 处理输入的 DTLS 数据
    virtual srs_error_t on_dtls(SrsDtlsRole role, char* data, int size);
    // 发送 DTLS 数据
    virtual srs_error_t do_handshake();
    // SRTP 加密发送
    virtual srs_error_t send_srtp(const char* data, int size);
    // SRTP 解密接收
    virtual srs_error_t recv_srtp(const char* data, int size, char** out, int* out_size);
    // 是否已建立
    virtual bool is_established();
};
```

### 2.4 SRTP 安全传输

SRTP = RTP + SRTP (Secure RTP)：
- AES-CM 加密
- HMAC-SHA1 消息认证
- 重放攻击防护

---

## 3. SrsRtcNetwork - 网络传输层

### 3.1 网络状态机

```cpp
// src/app/srs_app_rtc_network.hpp
enum SrsRtcNetworkState {
    SrsRtcNetworkStateInit = -1,           // 初始状态
    SrsRtcNetworkStateWaitingAnswer = 1,  // 等待 Answer
    SrsRtcNetworkStateWaitingStun = 2,     // 等待 STUN
    SrsRtcNetworkStateDtls = 3,            // DTLS 握手
    SrsRtcNetworkStateEstablished = 4,     // 连接建立
    SrsRtcNetworkStateClosed = 5,         // 关闭
};
```

### 3.2 多网络支持

```cpp
// src/app/srs_app_rtc_network.hpp

// UDP 网络
class SrsRtcUdpNetwork
{
private:
    SrsUdpMuxSocket* socket_;
    // ... DTLS/SRTP 上下文
};

// TCP 网络 (TURN)
class SrsRtcTcpNetwork
{
private:
    SrsRtcTcpConn* conn_;
    // ... DTLS over TCP
};

// 哑网络 (本地回环测试)
class SrsRtcDummyNetwork {};

// 网络组
class SrsRtcNetworks
{
private:
    SrsRtcUdpNetwork* udp_;
    SrsRtcTcpNetwork* tcp_;
    SrsRtcDummyNetwork* dummy_;
    SrsRtcConnection* conn_;
    SrsRtcNetworkState state_;
};
```

### 3.3 连接状态

```cpp
// src/app/srs_app_rtc_network.hpp
class SrsRtcConnection : public ISrsCoroutineHandler
{
private:
    SrsRequest* req_;
    SrsRtcNetworks* networks_;     // 多网络
    SrsDtls* dtls_;                // DTLS
    SrsRtcSource* source_;          // 媒体源
    SrsRtcNetworkState state_;     // 状态机

public:
    virtual srs_error_t initialize(SrsRequest* r);
    // 处理 SDP Offer/Answer
    virtual srs_error_t on_offer(const string& sdp, string* answer);
    // 处理媒体数据
    virtual srs_error_t on_rtp_packet(SrsRtpPacket* pkt);
    // 关闭连接
    virtual void close();
};
```

---

## 4. SrsAudioTranscoder - 音频转码

### 4.1 类定义

```cpp
// src/app/srs_app_rtc_codec.hpp
class SrsAudioTranscoder
{
private:
    // 解码器
    AVCodecContext* dec_;
    AVFrame* dec_frame_;
    AVPacket* dec_packet_;

    // 编码器
    AVCodecContext* enc_;
    AVFrame* enc_frame_;
    AVPacket* enc_packet_;

    // 重采样
    SwrContext* swr_;
    uint8_t** swr_data_;
    AVAudioFifo* fifo_;

    int64_t new_pkt_pts_;
    int64_t next_out_pts_;

public:
    SrsAudioTranscoder();
    virtual ~SrsAudioTranscoder();

public:
    // 初始化转码器
    // @param from_codec 源编码器 ID (如 AV_CODEC_ID_AAC)
    // @param to_codec 目标编码器 ID
    // @param channels 输出声道数
    // @param sample_rate 输出采样率
    virtual srs_error_t initialize(AVCodecID from_codec, AVCodecID to_codec,
                                   int channels, int sample_rate);
    // 转码一帧
    virtual srs_error_t transcode(SrsMediaPacket* in, SrsMediaPacket** out);
    // 刷新编码器缓冲区
    virtual srs_error_t flush(SrsMediaPacket** out);
};
```

### 4.2 使用场景

- WebRTC 推流时，将非 Opus 音频转码为 Opus
- 音频采样率/声道转换

---

## 5. SrsStunPacket - STUN 协议

### 5.1 STUN 消息类型

```cpp
// src/protocol/srs_protocol_rtc_stun.hpp
// @see: https://tools.ietf.org/html/rfc5389
const uint32_t kStunMagicCookie = 0x2112A442;

enum SrsStunMessageType {
    BindingRequest = 0x0001,        // STUN binding 请求
    BindingResponse = 0x0101,      // STUN binding 响应
    BindingErrorResponse = 0x0111,  // STUN binding 错误
};

enum SrsStunMessageAttribute {
    // RFC 3489 属性
    MappedAddress = 0x0001,
    Username = 0x0006,
    MessageIntegrity = 0x0008,
    ErrorCode = 0x0009,

    // RFC 5389 属性
    Realm = 0x0014,
    Nonce = 0x0015,
    XorMappedAddress = 0x0020,
    Fingerprint = 0x8028,

    // ICE 属性
    Priority = 0x0024,
    UseCandidate = 0x0025,
    IceControlled = 0x8029,
    IceControlling = 0x802A,
};
```

### 5.2 SrsStunPacket 类

```cpp
// src/protocol/srs_protocol_rtc_stun.hpp
class SrsStunPacket
{
public:
    SrsStunMessageType type_;
    std::vector<SrsStunAttribute*> attrs_;

public:
    // 解析 STUN 包
    static srs_error_t parse(SrsBuffer* buf, SrsStunPacket** ppacket);
    // 编码 STUN 包
    virtual srs_error_t encode(SrsBuffer* buf);

    // 获取属性
    virtual std::string get_username();
    virtual std::string get_password();
    virtual uint32_t get_priority();
    virtual bool get_use_candidate();
    virtual std::string get_xor_mapped_address();

    // 创建响应
    virtual SrsStunPacket* create_response();
};
```

### 5.3 ICE Candidate 类型

| 类型 | 说明 | 优先级 |
|------|------|--------|
| Host | 本机网卡地址 | 最高 |
| Srflx | NAT 映射地址 (STUN 服务器发现) | 中 |
| Prflx | 对等体中继地址 | 低 |
| Relay | TURN 中继地址 | 最低 |

---

## 6. SrsRtcApi - HTTP API

### 6.1 API 端点

```cpp
// src/app/srs_app_rtc_api.hpp

// WebRTC 播放 API: POST /rtc/v1/play/
class SrsGoApiRtcPlay : public ISrsHttpHandler
{
public:
    virtual srs_error_t do_request(SrsHttpResponseWriter* w, SrsHttpRequest* r);
};

// WebRTC 推流 API: POST /rtc/v1/publish/
class SrsGoApiRtcPublish : public ISrsHttpHandler
{
public:
    virtual srs_error_t do_request(SrsHttpResponseWriter* w, SrsHttpRequest* r);
};

// WebRTC 统计 API: GET /rtc/v1/stats/
class SrsGoApiRtcStats : public ISrsHttpHandler
{
public:
    virtual srs_error_t do_request(SrsHttpResponseWriter* w, SrsHttpRequest* r);
};
```

### 6.2 API 请求格式

**POST /rtc/v1/play/**

```json
{
    "streamurl": "webrtc://localhost/live/livestream",
    "sdp": "v=0\r\no=- ...",
    "streamid": "live/livestream"
}
```

**响应**

```json
{
    "sdp": "v=0\r\no=...",
    "candidate": [
        {"candidate": "candidate:1 1 UDP 2130367 192.168.1.1 8000 typ host", "sdpMLineIndex": 0, "sdpMid": "0"}
    ]
}
```

---

## 7. WebRTC 与其他协议互转

### 7.1 WebRTC → RTMP

```
浏览器 (WebRTC 推流)
  │
  │ SRTP 解包 → SrsRtpPacket
  │      ↓
  │ SrsRtcSource (媒体源)
  │      ↓
  │ SrsFrameToRtmpBridge
  │      ↓
  │ SrsRtmpSource (RTMP 统一源)
  │      ↓
  │ RTMP 播放 / HLS / DVR
```

### 7.2 RTMP → WebRTC

```
推流端 (RTMP 推流)
  │
  │ SrsRtmpSource (RTMP 源)
  │      ↓
  │ SrsFrameToRtcBridge
  │      ↓
  │ SrsRtcSource
  │      ↓
  │ RTP 封包 → SRTP 加密
  │      ↓
  │ 浏览器 (WebRTC 播放)
```

---

## 8. 知识检查清单

- [x] 理解 SRS WebRTC 模块结构
- [x] 理解 SrsDtls DTLS 握手流程
- [x] 理解 SRTP 加密原理
- [x] 理解 SrsRtcNetwork 网络传输层
- [x] 理解 SrsAudioTranscoder 音频转码
- [x] 理解 SrsStunPacket STUN 协议
- [x] 理解 SrsRtcApi HTTP API
- [x] 理解 WebRTC 与 RTMP 互转

---

## 9. 下一步

- GB28181 → [13_GB28181协议实现.md](./13_GB28181协议实现.md)
- SRT → [14_SRT协议实现.md](./14_SRT协议实现.md)

---

**文档版本**: v2.0
**更新日期**: 2026-04-21
**维护者**: SRS 学习文档项目组

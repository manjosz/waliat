---
tags: ['zlm', 'media', 'streaming', 'server', 'protocol']
---

# WebRTC 协议栈详解

> 模块：webrtc/
> 类数量：83+ 个
> 重要性：⭐⭐⭐⭐⭐（WebRTC 是现代流媒体的核心协议）

---

## 一、模块概述

WebRTC（Web Real-Time Communication）模块是 ZLMediaKit 中实现浏览器端实时音视频通信的核心组件。该模块包含 83+ 个类，是 ZLM 中最庞大的模块。

### 1.1 核心功能

| 功能 | 说明 |
|------|------|
| **音视频传输** | 支持 P2P 和 SFU 模式的音视频传输 |
| **ICE 打洞** | NAT 穿透，建立点对点连接 |
| **DTLS 加密** | 数据传输层安全 |
| **SRTP 加密** | RTP 媒体流加密 |
| **NACK 重传** | 丢包重传机制 |
| **SDP 协商** | 会话描述协议解析与生成 |

### 1.2 目录结构

```
webrtc/
├── WebRtcTransport.h/cpp      # WebRTC 传输核心
├── WebRtcSession.h/cpp        # WebRTC 会话管理
├── WebRtcPlayer.h/cpp         # WebRTC 播放器
├── WebRtcPusher.h/cpp         # WebRTC 推流器
├── DtlsTransport.h/cpp        # DTLS 传输
├── IceServer.h/cpp            # ICE 服务器
├── SrtpTransport.h/cpp        # SRTP 传输
├── Sdp.h/cpp                  # SDP 解析器（75+ 个 SdpItem 类）
├── Nack.h/cpp                 # NACK 重传
├── StunPacket.h/cpp           # STUN 包处理
├── RtpExt.h/cpp               # RTP 扩展
├── RtxCache.h/cpp             # RTX 缓存
├── WebRtcUtils.h/cpp          # 工具函数
└── WebRtcEchoTest.h/cpp       # 回声测试
```

---

## 二、核心类详解

### 2.1 WebRtcTransport - WebRTC 传输核心

**文件**：`webrtc/WebRtcTransport.h`

**职责**：WebRTC 传输层的主控制器，管理 ICE、DTLS、SRTP 的完整生命周期。

```cpp
class WebRtcTransport : public std::enable_shared_from_this<WebRtcTransport> {
public:
    // 创建 WebRTC 传输
    static Ptr create(const EventPoller::Ptr &poller);
    
    // 设置 SDP  offer/answer
    void setOfferSdp(const string &sdp);
    void setAnswerSdp(const string &sdp);
    
    // 输入 STUN/DTLS/RTP/RTCP 数据
    void inputSockData(char *buf, int len, struct sockaddr_storage *addr);
    
    // 发送 RTP/RTCP 数据
    bool sendRtp(const char *buf, int len, bool flush = true);
    bool sendRtcp(const char *buf, int len, bool flush = true);
    
protected:
    // ICE 相关
    IceServer::Ptr _ice_server;
    
    // DTLS 相关
    DtlsTransport::Ptr _dtls_transport;
    
    // SRTP 相关
    SrtpTransport::Ptr _srtp_transport;
    
    // 会话信息
    SdpParser _sdp_parser;
    string _offer_sdp;
    string _answer_sdp;
};
```

**关键流程**：
1. 创建 `WebRtcTransport` 实例
2. 设置本地 SDP (offer)
3. 接收远端 SDP (answer)
4. ICE 候选交换，建立连接
5. DTLS 握手，交换密钥
6. SRTP 加密通道建立
7. 开始 RTP/RTCP 媒体传输

---

### 2.2 WebRtcSession - WebRTC 会话

**文件**：`webrtc/WebRtcSession.h`

**职责**：管理单个 WebRTC 连接的生命周期，处理 HTTP 信令交互。

```cpp
class WebRtcSession : public Session {
public:
    WebRtcSession(const Socket::Ptr &sock);
    ~WebRtcSession();
    
    // 处理 HTTP 请求（WHIP/WHEP 信令）
    void onRecv(const Buffer::Ptr &buf) override;
    
    // 创建 WebRTC 播放器
    void createPlayer(const string &app, const string &stream);
    
    // 创建 WebRTC 推流器
    void createPusher(const string &app, const string &stream);
    
private:
    WebRtcTransport::Ptr _transport;
    HttpRequestSplitter _http_splitter;
};
```

**信令流程**：
```
浏览器          ZLM
  |              |
  |-- HTTP POST --|  /index/api/webrtc?app=live&stream=test&type=play
  |              |
  |<-- SDP Offer--|  返回 SDP offer
  |              |
  |-- SDP Answer--|  浏览器发送 SDP answer
  |              |
  |<-- 200 OK ---|  连接建立
  |              |
  |=== RTP =====>|  媒体流传输
```

---

### 2.3 DtlsTransport - DTLS 传输

**文件**：`webrtc/DtlsTransport.h`

**职责**：处理 DTLS（Datagram TLS）握手，为 SRTP 交换加密密钥。

```cpp
class DtlsTransport : public std::enable_shared_from_this<DtlsTransport> {
public:
    enum class DtlsState {
        NEW,        // 初始状态
        CONNECTING, // 连接中
        CONNECTED,  // 已连接
        FAILED,     // 失败
        CLOSED      // 已关闭
    };
    
    // 启动 DTLS 握手
    void start(const string &offer_sdp, const string &answer_sdp);
    
    // 输入 DTLS 数据
    void inputDtlsData(char *buf, int len);
    
    // 获取 SRTP 密钥
    void getSrtpKey(string &send_key, string &recv_key);
    
private:
    SSL_CTX *_ssl_ctx;
    SSL *_ssl;
    BIO *_bio_network;
    BIO *_bio_internal;
    DtlsState _state;
};
```

**DTLS 握手流程**：
```
Client                 Server
  |                      |
  |-- ClientHello ------>|
  |                      |
  |<-- ServerHello ------|
  |<-- Certificate ------|
  |<-- ServerKeyExchange -|
  |<-- CertificateRequest |
  |<-- ServerHelloDone ---|
  |                      |
  |-- Certificate ------>|
  |-- ClientKeyExchange ->|
  |-- CertificateVerify ->|
  |-- ChangeCipherSpec -->|
  |-- Finished --------->|
  |                      |
  |<-- ChangeCipherSpec --|
  |<-- Finished ---------|
  |                      |
  |==== 加密通信 =======>|
```

---

### 2.4 IceServer - ICE 服务器

**文件**：`webrtc/IceServer.h`

**职责**：实现 ICE（Interactive Connectivity Establishment）协议，处理 NAT 穿透。

```cpp
class IceServer : public std::enable_shared_from_this<IceServer> {
public:
    enum class IceState {
        NEW,            // 初始状态
        CHECKING,       // 检查中
        CONNECTED,      // 已连接
        COMPLETED,      // 完成
        FAILED,         // 失败
        DISCONNECTED    // 断开
    };
    
    // 设置本地/远端 ICE 候选
    void setLocalCandidate(const string &candidate);
    void setRemoteCandidate(const string &candidate);
    
    // 处理 STUN 绑定请求
    void onStunPacket(const StunPacket &packet, struct sockaddr_storage *addr);
    
    // 获取选中的候选对
    void getSelectedCandidate(string &local, string &remote);
    
private:
    IceState _state;
    vector<IceCandidate> _local_candidates;
    vector<IceCandidate> _remote_candidates;
    IceCandidatePair _selected_pair;
};
```

**ICE 候选类型**：
| 类型 | 说明 | 优先级 |
|------|------|--------|
| host | 本地地址 | 最高 |
| srflx | 服务器反射地址（STUN） | 中 |
| prflx | 对端反射地址 | 中 |
| relay | 中继地址（TURN） | 最低 |

---

### 2.5 SrtpTransport - SRTP 传输

**文件**：`webrtc/SrtpTransport.h`

**职责**：实现 SRTP（Secure RTP）加密/解密，保护媒体流。

```cpp
class SrtpTransport : public std::enable_shared_from_this<SrtpTransport> {
public:
    // 初始化 SRTP 会话
    bool init(const string &send_key, const string &recv_key);
    
    // 加密 RTP 包
    bool encryptRtp(char *buf, int &len);
    
    // 解密 RTP 包
    bool decryptRtp(char *buf, int &len);
    
    // 加密 RTCP 包
    bool encryptRtcp(char *buf, int &len);
    
    // 解密 RTCP 包
    bool decryptRtcp(char *buf, int &len);
    
private:
    srtp_t _srtp_send_ctx;  // 发送上下文
    srtp_t _srtp_recv_ctx;  // 接收上下文
};
```

---

### 2.6 NackContext - NACK 重传机制

**文件**：`webrtc/Nack.h`

**职责**：实现 RTP 丢包检测和 NACK（Negative Acknowledgment）重传请求。

```cpp
class NackContext : public std::enable_shared_from_this<NackContext> {
public:
    // 接收 RTP 包，检测丢包
    void onRtp(uint16_t seq, uint32_t timestamp);
    
    // 获取需要重传的序列号列表
    vector<uint16_t> getNackList();
    
    // 收到重传包
    void onRtx(uint16_t seq);
    
private:
    NackList _nack_list;
    map<uint16_t, NackInfo> _nack_map;
    uint16_t _last_seq;
    uint32_t _last_timestamp;
};

// NACK 信息结构
struct NackInfo {
    uint16_t seq;           // 序列号
    uint32_t timestamp;     // 首次发现丢包时间
    uint8_t retry_count;    // 重试次数
};
```

**NACK 工作流程**：
```
发送端                接收端
  |                      |
  |-- RTP seq=1 -------->|
  |-- RTP seq=2 -------->|
  |-- RTP seq=4 -------->|  (seq=3 丢失)
  |                      |
  |<-- RTCP NACK(3) -----|  发送 NACK 请求
  |                      |
  |-- RTP seq=3 -------->|  重传丢失的包
  |                      |
```

---

## 三、SDP 解析系统

### 3.1 概述

SDP（Session Description Protocol）是 WebRTC 中用于协商媒体参数的协议。ZLM 实现了完整的 SDP 解析器，包含 75+ 个 `SdpItem` 派生类。

### 3.2 核心类

| 类名 | 职责 |
|------|------|
| `SdpParser` | SDP 解析器主类 |
| `SdpItem` | SDP 项基类 |
| `SdpItemRtpMap` | RTP 映射（编解码器信息） |
| `SdpItemSSRC` | SSRC 标识 |
| `SdpItemCandidate` | ICE 候选 |
| `SdpItemFingerprint` | DTLS 指纹 |
| `SdpItemIceUfrag/IcePwd` | ICE 认证信息 |
| `SdpItemFmtp` | 格式参数 |
| `SdpItemRtcpFb` | RTCP 反馈类型 |

### 3.3 SDP 示例解析

```sdp
v=0                          # SdpItemVersion
o=- 123456 2 IN IP4 127.0.0.1  # SdpItemOrigin
s=-                          # SdpItemSessionName
t=0 0                        # SdpItemTime
a=group:BUNDLE 0 1           # SdpItemGroup

# 音频轨道
m=audio 9 UDP/TLS/RTP/SAVPF 111  # SdpItemMedia
a=rtpmap:111 opus/48000/2    # SdpItemRtpMap
a=fmtp:111 minptime=10       # SdpItemFmtp
a=rtcp-fb:111 transport-cc   # SdpItemRtcpFb
a=ssrc:123456789 cname:user  # SdpItemSSRC

# 视频轨道
m=video 9 UDP/TLS/RTP/SAVPF 96
a=rtpmap:96 H264/90000       # SdpItemRtpMap
a=rtcp-fb:96 nack pli        # SdpItemRtcpFb
a=ssrc:987654321 cname:user  # SdpItemSSRC

# ICE 候选
a=candidate:1 1 UDP 2130706431 192.168.1.1 5000 typ host  # SdpItemCandidate
a=ice-ufrag:abcd             # SdpItemIceUfrag
a=ice-pwd:xxxxxxxxxxxxxxxx   # SdpItemIcePwd
a=fingerprint:sha-256 ...    # SdpItemFingerprint
```

---

## 四、数据流向

### 4.1 接收数据流

```
Socket 接收
    |
    v
[StunPacket] 解析 STUN
    |---> ICE 绑定请求/响应
    |
    v
[DtlsTransport] 解析 DTLS
    |---> DTLS 握手数据
    |
    v
[SrtpTransport] 解密 SRTP
    |---> 解密为明文 RTP/RTCP
    |
    v
[WebRtcTransport] 分发
    |---> RTP -> 媒体解码
    |---> RTCP -> 统计/反馈
```

### 4.2 发送数据流

```
媒体编码
    |
    v
[WebRtcTransport] 封装 RTP
    |
    v
[SrtpTransport] 加密 SRTP
    |
    v
[IceServer] 发送
    |
    v
Socket 发送
```

---

## 五、关键配置

### 5.1 配置文件 (config.ini)

```ini
[rtc]
# RTC 端口范围
port=8000
# 是否启用 RTC 服务
enable=1
# 外网 IP（用于 ICE 候选）
externIP=
# 是否启用 NACK
nackEnable=1
# NACK 缓存包数
nackMaxCount=3000
# 是否启用 TWCC
twccEnable=1
```

### 5.2 API 接口

| 接口 | 说明 |
|------|------|
| `/index/api/webrtc` | WebRTC 播放/推流 |
| `/index/api/addFFmpegSource` | 添加 FFmpeg 拉流源 |
| `/index/api/addStreamProxy` | 添加流代理 |

---

## 六、调试技巧

### 6.1 日志级别

```cpp
// 启用 WebRTC 详细日志
Logger::Instance().add(std::make_shared<ConsoleChannel>("Console", LTrace));
```

### 6.2 常用调试命令

```bash
# 查看 WebRTC 连接状态
curl http://127.0.0.1:8080/index/api/getMediaList

# 查看 RTP 统计
curl http://127.0.0.1:8080/index/api/getRtpInfo
```

### 6.3 Chrome 调试

1. 打开 `chrome://webrtc-internals/`
2. 查看 ICE 候选、DTLS 状态、RTP 统计
3. 分析连接问题

---

## 七、常见问题

| 问题 | 原因 | 解决方案 |
|------|------|----------|
| ICE 连接失败 | NAT 穿透失败 | 配置 TURN 服务器 |
| DTLS 握手失败 | 证书问题 | 检查证书配置 |
| 音视频不同步 | 时间戳问题 | 检查 RTP 时间戳 |
| 花屏/卡顿 | 丢包严重 | 启用 NACK，调整缓存 |
| 黑屏 | 编解码不匹配 | 检查 SDP 协商结果 |

---

## 八、参考链接

- [WebRTC 官方文档](https://webrtc.org/getting-started/overview)
- [RFC 8445 - ICE](https://tools.ietf.org/html/rfc8445)
- [RFC 6347 - DTLS](https://tools.ietf.org/html/rfc6347)
- [RFC 3711 - SRTP](https://tools.ietf.org/html/rfc3711)
- [RFC 4588 - RTP Retransmission](https://tools.ietf.org/html/rfc4588)

---

*文档生成时间：2026-04-22*
*覆盖类数：83+ 个 WebRTC 相关类*

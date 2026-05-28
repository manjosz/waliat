---
tags: ['zlm', 'media', 'streaming', 'server', 'protocol']
---

# ZLMediaKit RTSP 协议实现详解

> 模块：src/Rtsp/
> 类数量：30 个定义
> 重要性：⭐⭐⭐⭐⭐（安防监控核心协议）

---

## 一、模块概述

RTSP（Real-Time Streaming Protocol）是用于控制实时多媒体数据传输的应用层协议，广泛应用于安防监控、IP 摄像头等场景。ZLM 完整实现了 RTSP 服务器、客户端、SDP 解析、RTP 打包等功能。

### 1.1 核心功能

| 功能 | 说明 |
|------|------|
| **RTSP 服务器** | 监听 554 端口，支持推流和播放 |
| **RTSP 客户端** | 播放器（RtspPlayer）和推流器（RtspPusher） |
| **SDP 解析** | 会话描述协议解析与生成 |
| **RTP 打包** | 音视频数据 RTP 封装 |
| **TCP/UDP 传输** | 支持 RTP over RTSP (TCP) 和 RTP over UDP |

### 1.2 目录结构

```
src/Rtsp/
├── RtspSession.h/cpp        # RTSP 会话
├── RtspMediaSource.h/cpp    # RTSP 媒体源
├── RtspMuxer.h/cpp          # RTSP 复用器
├── RtspDemuxer.h/cpp        # RTSP 解复用器
├── RtspPlayer.h/cpp         # RTSP 播放器
├── RtspPusher.h/cpp         # RTSP 推流器
├── RtspSplitter.h/cpp       # RTSP 请求/响应解析
├── Sdp.h/cpp                # SDP 解析器
└── UdpTransport.h/cpp       # UDP 传输
```

---

## 二、RTSP 会话与协议

### 2.1 RtspSession - RTSP 会话

**文件**：`src/Rtsp/RtspSession.h`

**职责**：处理单个 RTSP 连接，支持推流（ANNOUNCE）和播放（DESCRIBE/PLAY）。

```cpp
class RtspSession : public Session, public RtspSplitter {
public:
    using Ptr = std::shared_ptr<RtspSession>;
    
    RtspSession(const Socket::Ptr &sock);
    ~RtspSession();
    
    // Session 接口实现
    void onRecv(const Buffer::Ptr &buf) override;
    void onErr(const SockException &err) override;
    void onManager() override;
    
protected:
    // RTSP 方法处理
    void handleReq_Options(const RtspRequest &req);
    void handleReq_Describe(const RtspRequest &req);
    void handleReq_Setup(const RtspRequest &req);
    void handleReq_Play(const RtspRequest &req);
    void handleReq_Pause(const RtspRequest &req);
    void handleReq_Teardown(const RtspRequest &req);
    void handleReq_Announce(const RtspRequest &req);
    void handleReq_Record(const RtspRequest &req);
    void handleReq_GetParameter(const RtspRequest &req);
    void handleReq_SetParameter(const RtspRequest &req);
    
    // 收到 RTP 数据（推流模式）
    void onRtpPacket(const RtpPacket::Ptr &packet);
    
    // 发送 RTP 数据（播放模式）
    void sendRtpPacket(const RtpPacket::Ptr &packet);
    
private:
    std::string _url;
    std::string _app;
    std::string _stream_id;
    
    // 传输模式
    enum class TransportMode {
        udp,           // RTP over UDP
        tcp,           // RTP over RTSP (TCP)
        multicast      // 组播
    } _transport_mode = TransportMode::udp;
    
    // UDP 传输
    Socket::Ptr _rtp_socket;
    Socket::Ptr _rtcp_socket;
    
    // TCP 传输
    uint8_t _rtp_channel = 0;
    uint8_t _rtcp_channel = 1;
    
    // 推流模式
    RtspMediaSource::Ptr _media_source;
    RtspDemuxer::Ptr _demuxer;
    
    // 播放模式
    RtspMediaSource::Ptr _play_src;
    std::vector<RingBuffer<RtpPacket::Ptr>::RingReaderDelegate> _readers;
    
    enum class SessionMode {
        unknown,
        publisher,    // 推流
        player        // 播放
    } _mode = SessionMode::unknown;
};
```

### 2.2 RtspSplitter - RTSP 请求/响应解析

**文件**：`src/Rtsp/RtspSplitter.h`

**职责**：解析 RTSP 文本协议，分割请求行、头部、正文。

```cpp
class RtspSplitter : public HttpRequestSplitter {
public:
    using Ptr = std::shared_ptr<RtspSplitter>;
    
    // 输入数据
    void input(const Buffer::Ptr &buf);
    
    // 设置回调
    void setOnRtspRequest(const std::function<void(const RtspRequest &)> &cb);
    void setOnRtpPacket(const std::function<void(const RtpPacket::Ptr &)> &cb);
    
protected:
    // 解析完成回调
    void onRecvHeader(const char *data, size_t len) override;
    void onRecvContent(const char *data, size_t len) override;
    
private:
    // 解析请求行
    bool parseRequestLine(const std::string &line);
    
    // 解析响应行
    bool parseResponseLine(const std::string &line);
    
    // 解析头部
    bool parseHeader(const std::string &line);
    
    RtspRequest _request;
    RtspResponse _response;
    std::function<void(const RtspRequest &)> _on_request;
    std::function<void(const RtpPacket::Ptr &)> _on_rtp;
};
```

### 2.3 RtspRequest - RTSP 请求

**文件**：`src/Rtsp/RtspSplitter.h`

```cpp
struct RtspRequest {
    // 请求行
    RtspMethod method;           // 方法
    std::string url;             // URL
    std::string version;         // 版本
    
    // 头部
    StrCaseMap headers;
    
    // 常用头部快捷访问
    std::string getCSeq() const;
    std::string getTransport() const;
    std::string getSession() const;
    std::string getRange() const;
    std::string getContentType() const;
    
    // 正文
    std::string body;
    
    // 生成请求字符串
    std::string toString() const;
};

// RTSP 方法
enum class RtspMethod {
    OPTIONS,
    DESCRIBE,
    SETUP,
    PLAY,
    PAUSE,
    TEARDOWN,
    ANNOUNCE,
    RECORD,
    GET_PARAMETER,
    SET_PARAMETER,
    REDIRECT
};
```

### 2.4 RtspResponse - RTSP 响应

**文件**：`src/Rtsp/RtspSplitter.h`

```cpp
struct RtspResponse {
    // 状态行
    std::string version;
    int status_code;             // 状态码
    std::string status;          // 状态描述
    
    // 头部
    StrCaseMap headers;
    
    // 常用头部快捷访问
    void setCSeq(const std::string &cseq);
    void setSession(const std::string &session);
    void setTransport(const std::string &transport);
    void setContentType(const std::string &type);
    void setContentLength(size_t len);
    
    // 正文
    std::string body;
    
    // 生成响应字符串
    std::string toString() const;
};
```

### 2.5 RtspUrl - RTSP URL 解析

**文件**：`src/Rtsp/RtspSplitter.h`

```cpp
struct RtspUrl {
    std::string protocol;        // "rtsp" 或 "rtsps"
    std::string host;
    uint16_t port = 554;
    std::string app;
    std::string stream_id;
    std::string vhost;
    std::string user;
    std::string passwd;
    
    // 从 URL 解析
    bool parse(const std::string &url);
    
    // 生成 URL
    std::string toString() const;
};
```

### 2.6 RtspTransport - 传输配置

**文件**：`src/Rtsp/RtspSplitter.h`

```cpp
struct RtspTransport {
    // 传输类型
    std::string transport;       // "RTP/AVP", "RTP/AVP/TCP", "RTP/AVP/UDP"
    
    // 单播/组播
    bool unicast = true;
    bool multicast = false;
    
    // 客户端端口（UDP）
    uint16_t client_rtp_port = 0;
    uint16_t client_rtcp_port = 0;
    
    // 服务器端口（UDP）
    uint16_t server_rtp_port = 0;
    uint16_t server_rtcp_port = 0;
    
    // TCP 通道
    uint8_t interleaved_rtp = 0;
    uint8_t interleaved_rtcp = 1;
    
    // SSRC
    uint32_t ssrc = 0;
    
    // 从 Transport 头部解析
    bool parse(const std::string &transport_str);
    
    // 生成 Transport 头部
    std::string toString() const;
};
```

### 2.7 RtspCSeq - 序列号管理

**文件**：`src/Rtsp/RtspSplitter.h`

```cpp
class RtspCSeq {
public:
    // 获取下一个序列号
    static int next();
    
    // 获取当前序列号
    static int current();
    
private:
    static std::atomic<int> _cseq;
};
```

---

## 三、SDP 解析

### 3.1 SdpParser - SDP 解析器

**文件**：`src/Rtsp/Sdp.h`

**职责**：解析和生成 SDP（Session Description Protocol）描述。

```cpp
class SdpParser {
public:
    using Ptr = std::shared_ptr<SdpParser>;
    
    // 从字符串解析
    bool parse(const std::string &sdp);
    
    // 生成 SDP 字符串
    std::string toString() const;
    
    // 获取会话信息
    const SdpOrigin &getOrigin() const;
    const std::string &getSessionName() const;
    const std::string &getSessionInfo() const;
    const SdpConnection &getConnection() const;
    
    // 获取媒体轨道
    std::vector<SdpTrack::Ptr> getTracks() const;
    
    // 获取指定类型的轨道
    SdpTrack::Ptr getTrack(TrackType type, int index = 0) const;
    
    // 获取轨道数量
    size_t getTrackCount() const;
    
private:
    SdpOrigin _origin;
    std::string _session_name;
    std::string _session_info;
    SdpConnection _connection;
    std::vector<SdpTrack::Ptr> _tracks;
};
```

### 3.2 SdpTrack - SDP 媒体轨道

**文件**：`src/Rtsp/Sdp.h`

```cpp
class SdpTrack : public Track {
public:
    using Ptr = std::shared_ptr<SdpTrack>;
    
    // 从 SDP 媒体行解析
    static Ptr parse(const std::string &media_line);
    
    // 生成 SDP 媒体描述
    std::string toString() const;
    
    // 媒体类型
    TrackType getTrackType() const override;
    
    // 编解码器类型
    CodecId getCodecId() const override;
    std::string getCodecName() const;
    
    // 负载类型
    uint8_t getPayloadType() const;
    void setPayloadType(uint8_t pt);
    
    // 采样率（音频）
    int getSampleRate() const;
    void setSampleRate(int rate);
    
    // 通道数（音频）
    int getChannel() const;
    void setChannel(int ch);
    
    // 分辨率（视频）
    int getWidth() const;
    int getHeight() const;
    void setWidth(int w);
    void setHeight(int h);
    
    // 帧率（视频）
    float getFps() const;
    void setFps(float fps);
    
    // SSRC
    uint32_t getSsrc() const;
    void setSsrc(uint32_t ssrc);
    
    // RTP 映射
    std::string getRtpMap() const;
    void setRtpMap(const std::string &map);
    
    // fmtp 参数
    std::string getFmtp() const;
    void setFmtp(const std::string &fmtp);
    
    // 获取配置帧（SPS/PPS）
    Frame::Ptr getConfigFrame() const override;
    void setConfigFrame(const Frame::Ptr &frame);
    
private:
    std::string _media_type;     // "video" 或 "audio"
    uint16_t _port;
    std::string _proto;          // "RTP/AVP"
    uint8_t _payload_type;
    std::string _codec_name;
    int _sample_rate;
    int _channel;
    std::string _fmtp;
    uint32_t _ssrc;
    Frame::Ptr _config_frame;
};
```

### 3.3 SdpMedia - SDP 媒体描述

**文件**：`src/Rtsp/Sdp.h`

```cpp
struct SdpMedia {
    std::string type;            // "video" 或 "audio"
    uint16_t port;
    std::string proto;
    std::vector<uint8_t> payload_types;
    
    // 解析媒体行 "m=video 0 RTP/AVP 96 97"
    bool parse(const std::string &line);
};
```

### 3.4 SdpOrigin - SDP 源信息

**文件**：`src/Rtsp/Sdp.h`

```cpp
struct SdpOrigin {
    std::string username;        // 用户名
    std::string session_id;      // 会话 ID
    std::string session_version; // 会话版本
    std::string nettype;         // 网络类型 "IN"
    std::string addrtype;        // 地址类型 "IP4" 或 "IP6"
    std::string address;         // 地址
    
    // 解析 "o=- 0 0 IN IP4 127.0.0.1"
    bool parse(const std::string &line);
    std::string toString() const;
};
```

### 3.5 SdpConnection - SDP 连接信息

**文件**：`src/Rtsp/Sdp.h`

```cpp
struct SdpConnection {
    std::string nettype;         // "IN"
    std::string addrtype;        // "IP4" 或 "IP6"
    std::string address;         // 地址
    
    // 解析 "c=IN IP4 0.0.0.0"
    bool parse(const std::string &line);
    std::string toString() const;
};
```

### 3.6 SdpAttr - SDP 属性

**文件**：`src/Rtsp/Sdp.h`

```cpp
struct SdpAttr {
    std::string name;
    std::string value;
    
    // 解析 "a=rtpmap:96 H264/90000"
    bool parse(const std::string &line);
    std::string toString() const;
};
```

### 3.7 SdpTime - SDP 时间描述

**文件**：`src/Rtsp/Sdp.h`

```cpp
struct SdpTime {
    uint64_t start;              // 开始时间
    uint64_t stop;               // 结束时间
    
    // 解析 "t=0 0"
    bool parse(const std::string &line);
    std::string toString() const;
};
```

### 3.8 SdpBandwidth - SDP 带宽信息

**文件**：`src/Rtsp/Sdp.h`

```cpp
struct SdpBandwidth {
    std::string type;            // "AS", "CT", "RR", "RS"
    uint32_t bandwidth;          // 带宽值 (kbps)
    
    // 解析 "b=AS:500"
    bool parse(const std::string &line);
    std::string toString() const;
};
```

---

## 四、媒体源与复用器

### 4.1 RtspMediaSource - RTSP 媒体源

**文件**：`src/Rtsp/RtspMediaSource.h`

```cpp
class RtspMediaSource : public MediaSource {
public:
    using Ptr = std::shared_ptr<RtspMediaSource>;
    using RingType = RingBuffer<RtpPacket::Ptr>;
    
    static Ptr create(const std::string &vhost,
                      const std::string &app,
                      const std::string &stream_id);
    
    std::string getSchema() const override { return "rtsp"; }
    
    // 获取 RingBuffer
    RingType::Ptr getRing() const { return _ring; }
    
    // 输入 RTP 包
    void onWrite(const RtpPacket::Ptr &packet);
    
    // 设置 SDP
    void setSdp(const std::string &sdp);
    std::string getSdp() const { return _sdp; }
    
    // 获取 SDP 解析器
    SdpParser::Ptr getSdpParser() const { return _sdp_parser; }
    
private:
    RingType::Ptr _ring;
    std::string _sdp;
    SdpParser::Ptr _sdp_parser;
};
```

### 4.2 RtspMuxer - RTSP 复用器

**文件**：`src/Rtsp/RtspMuxer.h`

**职责**：将 Frame 封装为 RTP 包。

```cpp
class RtspMuxer : public FrameWriterInterface {
public:
    using Ptr = std::shared_ptr<RtspMuxer>;
    
    static Ptr create();
    
    // 输入帧
    void inputFrame(const Frame::Ptr &frame) override;
    
    // 添加轨道
    void addTrack(const Track::Ptr &track) override;
    
    // 轨道添加完成
    void addTrackCompleted() override;
    
    // 生成 SDP
    std::string getSdp() const;
    
    // 设置输出回调
    void setOnRtpPacket(const std::function<void(const RtpPacket::Ptr &)> &cb);
    
private:
    // 获取 RTP 编码器
    RtpEncoder::Ptr getRtpEncoder(CodecId codec);
    
    std::map<TrackType, RtpEncoder::Ptr> _encoders;
    std::function<void(const RtpPacket::Ptr &)> _on_rtp;
    SdpParser _sdp_parser;
};
```

### 4.3 RtspDemuxer - RTSP 解复用器

**文件**：`src/Rtsp/RtspDemuxer.h`

**职责**：将 RTP 包解析为 Frame。

```cpp
class RtspDemuxer : public FrameWriterInterface {
public:
    using Ptr = std::shared_ptr<RtspDemuxer>;
    
    static Ptr create(const std::string &sdp);
    
    // 输入 RTP 包
    void inputRtpPacket(const RtpPacket::Ptr &packet);
    
    // 获取轨道
    std::vector<Track::Ptr> getTracks() const;
    
    // 是否准备好
    bool isReady() const;
    
    // 设置输出回调
    void setOnFrame(const std::function<void(const Frame::Ptr &)> &cb);
    void setOnTrack(const std::function<void(const Track::Ptr &)> &cb);
    
private:
    // 获取 RTP 解码器
    RtpDecoder::Ptr getRtpDecoder(uint8_t payload_type);
    
    SdpParser _sdp_parser;
    std::map<uint8_t, RtpDecoder::Ptr> _decoders;
    std::function<void(const Frame::Ptr &)> _on_frame;
    std::function<void(const Track::Ptr &)> _on_track;
};
```

---

## 五、播放器与推流器

### 5.1 RtspPlayer - RTSP 播放器

**文件**：`src/Rtsp/RtspPlayer.h`

```cpp
class RtspPlayer : public PlayerBase, public TcpClient {
public:
    using Ptr = std::shared_ptr<RtspPlayer>;
    
    static Ptr create(const EventPoller::Ptr &poller);
    
    // 开始播放
    void play(const std::string &url) override;
    
    // 停止播放
    void teardown() override;
    
    // 暂停/继续
    void pause(bool pause) override;
    
    // 跳转
    void seek(float progress) override;
    
protected:
    // TcpClient 回调
    void onConnect(const SockException &err) override;
    void onRecv(const Buffer::Ptr &buf) override;
    void onErr(const SockException &err) override;
    
    // RTSP 响应处理
    void onResponse(const RtspResponse &res);
    
    // RTP 数据处理
    void onRtpPacket(const RtpPacket::Ptr &packet);
    
private:
    // 发送 RTSP 请求
    void sendOptions();
    void sendDescribe();
    void sendSetup();
    void sendPlay();
    void sendPause();
    void sendTeardown();
    
    std::string _url;
    RtspUrl _rtmp_url;
    RtspDemuxer::Ptr _demuxer;
    
    // 会话状态
    std::string _session_id;
    std::string _sdp;
    std::vector<SdpTrack::Ptr> _tracks;
    
    enum class PlayState {
        uninitialized,
        options_sent,
        describe_sent,
        setup_sent,
        play_sent,
        playing,
        paused
    } _state = PlayState::uninitialized;
};
```

### 5.2 RtspPlayerBase - 播放器基类

**文件**：`src/Rtsp/RtspPlayer.h`

```cpp
class RtspPlayerBase : public PlayerBase {
public:
    virtual void play(const std::string &url) = 0;
    virtual void pause(bool pause) = 0;
    virtual void seek(float progress) = 0;
};
```

### 5.3 RtspPusher - RTSP 推流器

**文件**：`src/Rtsp/RtspPusher.h`

```cpp
class RtspPusher : public PusherBase, public TcpClient {
public:
    using Ptr = std::shared_ptr<RtspPusher>;
    
    static Ptr create(const EventPoller::Ptr &poller);
    
    // 开始推流
    void publish(const std::string &url) override;
    
    // 停止推流
    void teardown() override;
    
    // 输入帧
    void inputFrame(const Frame::Ptr &frame) override;
    
protected:
    // TcpClient 回调
    void onConnect(const SockException &err) override;
    void onRecv(const Buffer::Ptr &buf) override;
    void onErr(const SockException &err) override;
    
    // RTSP 响应处理
    void onResponse(const RtspResponse &res);
    
private:
    // 发送 RTSP 请求
    void sendOptions();
    void sendAnnounce();
    void sendSetup();
    void sendRecord();
    void sendTeardown();
    
    std::string _url;
    RtspUrl _rtmp_url;
    RtspMuxer::Ptr _muxer;
    
    // 会话状态
    std::string _session_id;
    std::string _sdp;
    
    enum class PushState {
        uninitialized,
        options_sent,
        announce_sent,
        setup_sent,
        record_sent,
        publishing
    } _state = PushState::uninitialized;
};
```

### 5.4 RtspPusherBase - 推流器基类

**文件**：`src/Rtsp/RtspPusher.h`

```cpp
class RtspPusherBase : public PusherBase {
public:
    virtual void publish(const std::string &url) = 0;
    virtual void inputFrame(const Frame::Ptr &frame) = 0;
};
```

---

## 六、类清单

### 6.1 会话与协议类

| 类名 | 文件 | 职责 |
|------|------|------|
| `RtspSession` | RtspSession.h | RTSP 会话 |
| `RtspSplitter` | RtspSplitter.h | RTSP 请求/响应解析 |
| `RtspRequest` | RtspSplitter.h | RTSP 请求结构 |
| `RtspResponse` | RtspSplitter.h | RTSP 响应结构 |
| `RtspUrl` | RtspSplitter.h | URL 解析 |
| `RtspTransport` | RtspSplitter.h | 传输配置 |
| `RtspMethod` | RtspSplitter.h | RTSP 方法 |
| `RtspCSeq` | RtspSplitter.h | 序列号管理 |

### 6.2 SDP 类

| 类名 | 文件 | 职责 |
|------|------|------|
| `SdpParser` | Sdp.h | SDP 解析器 |
| `SdpTrack` | Sdp.h | SDP 媒体轨道 |
| `SdpMedia` | Sdp.h | 媒体描述 |
| `SdpOrigin` | Sdp.h | 源信息 |
| `SdpConnection` | Sdp.h | 连接信息 |
| `SdpAttr` | Sdp.h | 属性 |
| `SdpTime` | Sdp.h | 时间描述 |
| `SdpBandwidth` | Sdp.h | 带宽信息 |

### 6.3 媒体源与复用器类

| 类名 | 文件 | 职责 |
|------|------|------|
| `RtspMediaSource` | RtspMediaSource.h | RTSP 媒体源 |
| `RtspMediaSourceImp` | RtspMediaSource.h | 媒体源实现 |
| `RtspMuxer` | RtspMuxer.h | RTSP 复用器 |
| `RtspDemuxer` | RtspDemuxer.h | RTSP 解复用器 |
| `RtspMediaSourceMuxer::RingDelegate` | RtspMuxer.h | Ring 委托 |
| `RtspMediaSource::RingDelegate` | RtspMediaSource.h | Ring 委托 |

### 6.4 播放器/推流器类

| 类名 | 文件 | 职责 |
|------|------|------|
| `RtspPlayer` | RtspPlayer.h | RTSP 播放器 |
| `RtspPlayerImp` | RtspPlayer.h | 播放器实现 |
| `RtspPlayerBase` | RtspPlayer.h | 播放器基类 |
| `RtspPusher` | RtspPusher.h | RTSP 推流器 |
| `RtspPusherImp` | RtspPusher.h | 推流器实现 |
| `RtspPusherBase` | RtspPusher.h | 推流器基类 |

---

## 七、架构设计

### 7.1 RTSP 协议交互流程

```
客户端                                    服务器
   │                                        │
   │────── OPTIONS ────────────────────────▶│
   │◀───── 200 OK ─────────────────────────│
   │                                        │
   │────── DESCRIBE ───────────────────────▶│
   │◀───── 200 OK (SDP) ───────────────────│
   │                                        │
   │────── SETUP (UDP/TCP) ────────────────▶│
   │◀───── 200 OK (Session) ───────────────│
   │                                        │
   │────── PLAY ───────────────────────────▶│
   │◀───── 200 OK ─────────────────────────│
   │                                        │
   │◀───── RTP 数据 ───────────────────────▶│
   │                                        │
   │────── TEARDOWN ───────────────────────▶│
   │◀───── 200 OK ─────────────────────────│
```

### 7.2 推流流程（ANNOUNCE）

```
客户端                                    服务器
   │                                        │
   │────── ANNOUNCE (SDP) ─────────────────▶│
   │◀───── 200 OK ─────────────────────────│
   │                                        │
   │────── SETUP ──────────────────────────▶│
   │◀───── 200 OK ─────────────────────────│
   │                                        │
   │────── RECORD ─────────────────────────▶│
   │◀───── 200 OK ─────────────────────────│
   │                                        │
   │────── RTP 数据 ───────────────────────▶│
```

### 7.3 数据传输模式

```
模式 1: RTP over UDP
┌─────────┐      RTP/UDP       ┌─────────┐
│ Client  │◀──────────────────▶│ Server  │
│         │      RTCP/UDP      │         │
│         │◀──────────────────▶│         │
└─────────┘                    └─────────┘

模式 2: RTP over RTSP (TCP)
┌─────────┐      RTSP/TCP      ┌─────────┐
│ Client  │◀──────────────────▶│ Server  │
│         │ (RTP/RTCP 内嵌)     │         │
└─────────┘                    └─────────┘
```

---

## 八、参考信息

### 8.1 关键源码路径

| 文件 | 说明 |
|------|------|
| `src/Rtsp/RtspSession.cpp` | 会话处理 |
| `src/Rtsp/RtspSplitter.cpp` | 协议解析 |
| `src/Rtsp/Sdp.cpp` | SDP 解析 |
| `src/Rtsp/RtspMuxer.cpp` | 复用器实现 |
| `src/Rtsp/RtspDemuxer.cpp` | 解复用器实现 |

### 8.2 与其他模块关系

```
Rtsp (协议层)
    │
    ├──▶ Rtp (RTP 编解码)
    │       RTP 包封装/解析
    │
    ├──▶ Common (MediaSource)
    │       RtspMediaSource 注册
    │
    ├──▶ Extension (Frame/Track)
    │       RtspDemuxer 输出 Frame
    │       RtspMuxer 输入 Frame
    │
    └──▶ ZLToolKit (网络层)
            RtspSession 继承 Session
            RtspPlayer/RtspPusher 继承 TcpClient
```

---

**文档版本**: v1.0
**更新日期**: 2026-04-22
**覆盖类数**: 30 个

---
tags: ['zlm', 'media', 'streaming', 'server', 'protocol']
---

# ZLMediaKit RTMP 协议实现详解

> 模块：src/Rtmp/
> 类数量：40 个定义
> 重要性：⭐⭐⭐⭐⭐（最经典的流媒体协议）

---

## 一、模块概述

RTMP（Real-Time Messaging Protocol）是 Adobe 开发的实时消息传输协议，是 ZLMediaKit 最早支持的协议之一。该模块完整实现了 RTMP 协议栈，包括握手、消息分块、AMF 编码、FLV 封装等。

### 1.1 核心功能

| 功能 | 说明 |
|------|------|
| **RTMP 服务器** | 监听 1935 端口，接受推流/播放 |
| **RTMP 客户端** | 推流器（RtmpPusher）和播放器（RtmpPlayer） |
| **AMF 编解码** | Action Message Format 数据格式 |
| **FLV 封装** | 音视频数据封装为 FLV 格式 |
| **协议转换** | RTMP 与其他协议互通 |

### 1.2 目录结构

```
src/Rtmp/
├── RtmpProtocol.h/cpp       # RTMP 协议核心（握手、分块）
├── RtmpSession.h/cpp        # RTMP 会话
├── RtmpMediaSource.h/cpp    # RTMP 媒体源
├── RtmpMuxer.h/cpp          # RTMP 复用器
├── RtmpDemuxer.h/cpp        # RTMP 解复用器
├── RtmpPlayer.h/cpp         # RTMP 播放器
├── RtmpPusher.h/cpp         # RTMP 推流器
├── AMF.h/cpp                # AMF 编解码
└── utils.h                  # 工具函数
```

---

## 二、RTMP 协议核心

### 2.1 RtmpProtocol - 协议处理器

**文件**：`src/Rtmp/RtmpProtocol.h`

**职责**：处理 RTMP 握手、消息分块、协议解析。

```cpp
class RtmpProtocol {
public:
    using Ptr = std::shared_ptr<RtmpProtocol>;
    
    // 开始握手
    void startHandshake();
    
    // 输入数据
    void onParse(const Buffer::Ptr &buf);
    
    // 发送消息
    void sendRtmpPacket(const RtmpPacket::Ptr &packet);
    
    // 设置回调
    void setOnRtmpPacket(const std::function<void(const RtmpPacket::Ptr &)> &cb);
    
protected:
    // 握手阶段处理
    void handleHandshake(const Buffer::Ptr &buf);
    
    // 分块解析
    void handleChunk(const Buffer::Ptr &buf);
    
    // 发送握手数据
    void sendHandshakeData(const char *data, size_t len);
    
private:
    RtmpHandshakeState _handshake_state = RtmpHandshakeState::uninitialized;
    std::map<uint32_t, RtmpChunk> _chunk_map;
    std::function<void(const RtmpPacket::Ptr &)> _on_rtmp_packet;
};
```

### 2.2 RtmpHandshake - 握手处理

**文件**：`src/Rtmp/RtmpProtocol.h`

RTMP 握手分为三个阶段：

```cpp
enum class RtmpHandshakeState {
    uninitialized = 0,    // 未开始
    c0c1_sent,            // 发送 C0+C1
    s0s1s2_received,      // 收到 S0+S1+S2
    c2_sent,              // 发送 C2
    handshake_done        // 握手完成
};

// 握手包结构
struct RtmpHandshake {
    // C0/S0: 版本号 (1 byte)
    uint8_t version;
    
    // C1/S1: 时间戳 (4) + 零值 (4) + 随机数据 (1528) = 1536 bytes
    uint32_t timestamp;
    uint8_t zero[4];
    uint8_t random[1528];
    
    // C2/S2: 对端时间戳 (4) + 本端时间戳 (4) + 随机数据 (1528) = 1536 bytes
    uint32_t peer_timestamp;
    uint32_t timestamp;
    uint8_t random[1528];
};
```

**握手流程**：

```
客户端                    服务器
   │                        │
   │────── C0 + C1 ────────▶│
   │                        │
   │◀───── S0 + S1 + S2 ────│
   │                        │
   │────── C2 ─────────────▶│
   │                        │
   │◀───── 应用层数据 ──────▶│
```

### 2.3 RtmpChunk - 消息分块

**文件**：`src/Rtmp/RtmpProtocol.h`

RTMP 将大消息分割为小块传输，每个块包含块头。

```cpp
struct RtmpChunk {
    // 基础头 (1-3 bytes)
    // fmt (2 bits) + csid (6 bits) 或 扩展 csid
    
    // 消息头 (0/3/7/11 bytes，取决于 fmt)
    uint32_t timestamp;         // 时间戳
    uint32_t msg_length;        // 消息长度
    uint8_t msg_type;           // 消息类型
    uint32_t msg_stream_id;     // 消息流 ID
    
    // 扩展时间戳 (4 bytes，当 timestamp == 0xFFFFFF)
    uint32_t ext_timestamp;
    
    // 负载数据
    std::string buffer;
    bool is_completed = false;
};

// 块类型
enum class RtmpChunkType {
    type0 = 0,  // 11 bytes 头（完整头）
    type1 = 1,  // 7 bytes 头（无 msg_stream_id）
    type2 = 2,  // 3 bytes 头（只有时间戳）
    type3 = 3   // 0 bytes 头（与前一块相同）
};
```

### 2.4 RtmpMessage - 消息类型

**文件**：`src/Rtmp/RtmpProtocol.h`

```cpp
enum class RtmpMsgType {
    // 协议控制消息 (1-7)
    SET_CHUNK_SIZE = 1,         // 设置块大小
    ABORT = 2,                  // 终止消息
    ACK = 3,                    // 确认
    USER_CONTROL = 4,           // 用户控制
    WINDOW_ACK_SIZE = 5,        // 窗口确认大小
    SET_PEER_BANDWIDTH = 6,     // 设置对端带宽
    
    // 音频消息 (8)
    AUDIO = 8,
    
    // 视频消息 (9)
    VIDEO = 9,
    
    // 数据消息 (15-18)
    DATA_AMF3 = 15,             // AMF3 数据
    SHARED_OBJ_AMF3 = 16,       // AMF3 共享对象
    CMD_AMF3 = 17,              // AMF3 命令
    DATA_AMF0 = 18,             // AMF0 数据
    SHARED_OBJ_AMF0 = 19,       // AMF0 共享对象
    CMD_AMF0 = 20,              // AMF0 命令
    AGGREGATE = 22              // 聚合消息
};
```

### 2.5 RtmpPacket - 消息包

**文件**：`src/Rtmp/RtmpProtocol.h`

```cpp
struct RtmpPacket {
    using Ptr = std::shared_ptr<RtmpPacket>;
    
    // 消息头信息
    uint32_t timestamp;
    uint32_t msg_length;
    uint8_t msg_type;
    uint32_t msg_stream_id;
    
    // 负载数据
    Buffer::Ptr buffer;
    
    // 是否为音频/视频
    bool isAudio() const { return msg_type == (uint8_t)RtmpMsgType::AUDIO; }
    bool isVideo() const { return msg_type == (uint8_t)RtmpMsgType::VIDEO; }
    bool isMetadata() const { return msg_type == (uint8_t)RtmpMsgType::DATA_AMF0; }
};
```

---

## 三、AMF 编解码

### 3.1 AMF 概述

AMF（Action Message Format）是 Adobe 的二进制数据序列化格式，用于 RTMP 命令和数据传输。

### 3.2 AMFValue - AMF 值

**文件**：`src/Rtmp/AMF.h`

```cpp
class AMFValue {
public:
    // AMF 类型
    enum AMFType {
        AMF_NUMBER = 0,         // 数字（double）
        AMF_BOOLEAN = 1,        // 布尔
        AMF_STRING = 2,         // 字符串
        AMF_OBJECT = 3,         // 对象
        AMF_MOVIECLIP = 4,      // 影片剪辑（保留）
        AMF_NULL = 5,           // null
        AMF_UNDEFINED = 6,      // undefined
        AMF_REFERENCE = 7,      // 引用
        AMF_ECMA_ARRAY = 8,     // ECMA 数组
        AMF_OBJECT_END = 9,     // 对象结束
        AMF_STRICT_ARRAY = 10,  // 严格数组
        AMF_DATE = 11,          // 日期
        AMF_LONG_STRING = 12,   // 长字符串
        AMF_UNSUPPORTED = 13,   // 不支持
        AMF_RECORDSET = 14,     // 记录集（保留）
        AMF_XML_DOC = 15,       // XML 文档
        AMF_TYPED_OBJECT = 16,  // 类型化对象
        AMF_AVMPLUS_OBJECT = 17 // AVM+ 对象
    };
    
    // 构造各种类型
    AMFValue();                              // undefined
    AMFValue(AMFType type);                  // 指定类型
    AMFValue(double num);                    // number
    AMFValue(const char *str);               // string
    AMFValue(const std::string &str);        // string
    AMFValue(bool flag);                     // boolean
    
    // 类型检查
    AMFType type() const;
    bool isNumber() const;
    bool isString() const;
    bool isBoolean() const;
    bool isNull() const;
    bool isObject() const;
    bool isArray() const;
    
    // 类型转换
    double asNumber() const;
    std::string asString() const;
    bool asBoolean() const;
    
    // 对象操作
    void set(const std::string &key, const AMFValue &val);
    AMFValue &operator[](const std::string &key);
    const AMFValue &operator[](const std::string &key) const;
    
    // 数组操作
    void add(const AMFValue &val);
    size_t size() const;
    AMFValue &operator[](size_t idx);
    
    // 编码/解码
    void encode(Buffer &buf) const;
    static AMFValue decode(const Buffer::Ptr &buf);
    
private:
    AMFType _type;
    std::variant<double, std::string, bool, 
                 std::map<std::string, AMFValue>,
                 std::vector<AMFValue>> _value;
};
```

### 3.3 AMFEncoder / AMFDecoder

**文件**：`src/Rtmp/AMF.h`

```cpp
class AMFEncoder {
public:
    // 编码 AMFValue
    static void encode(Buffer &buf, const AMFValue &val);
    
    // 编码各种类型
    static void encodeNumber(Buffer &buf, double num);
    static void encodeString(Buffer &buf, const std::string &str);
    static void encodeBoolean(Buffer &buf, bool flag);
    static void encodeNull(Buffer &buf);
    static void encodeObject(Buffer &buf, const std::map<std::string, AMFValue> &obj);
    static void encodeArray(Buffer &buf, const std::vector<AMFValue> &arr);
};

class AMFDecoder {
public:
    // 解码 AMFValue
    static AMFValue decode(const char *data, size_t len);
    static AMFValue decode(const Buffer::Ptr &buf);
};
```

---

## 四、RTMP 会话

### 4.1 RtmpSession - RTMP 会话

**文件**：`src/Rtmp/RtmpSession.h`

**职责**：处理单个 RTMP 连接，支持推流和播放。

```cpp
class RtmpSession : public Session, public RtmpProtocol {
public:
    using Ptr = std::shared_ptr<RtmpSession>;
    
    RtmpSession(const Socket::Ptr &sock);
    ~RtmpSession();
    
    // Session 接口实现
    void onRecv(const Buffer::Ptr &buf) override;
    void onErr(const SockException &err) override;
    void onManager() override;
    
protected:
    // RTMP 命令处理
    void onCmd_connect(const AMFValue &cmd);
    void onCmd_createStream(const AMFValue &cmd);
    void onCmd_publish(const AMFValue &cmd);
    void onCmd_play(const AMFValue &cmd);
    void onCmd_play2(const AMFValue &cmd);
    void onCmd_deleteStream(const AMFValue &cmd);
    void onCmd_closeStream(const AMFValue &cmd);
    void onCmd_seek(const AMFValue &cmd);
    void onCmd_pause(const AMFValue &cmd);
    
    // 收到 RTMP 包
    void onRtmpPacket(const RtmpPacket::Ptr &packet) override;
    
    // 收到音视频数据
    void onAudio(const RtmpPacket::Ptr &packet);
    void onVideo(const RtmpPacket::Ptr &packet);
    void onMetadata(const RtmpPacket::Ptr &packet);
    
private:
    std::string _tc_url;           // 连接 URL
    std::string _app;              // 应用名
    std::string _stream_id;        // 流 ID
    double _transaction_id = 0;    // 事务 ID
    
    // 推流模式
    RtmpMediaSource::Ptr _media_source;
    RtmpDemuxer::Ptr _demuxer;
    
    // 播放模式
    RingBuffer<Frame::Ptr>::RingReaderDelegate _reader;
    RtmpMuxer::Ptr _muxer;
    
    enum class SessionMode {
        unknown,
        publisher,    // 推流
        player        // 播放
    } _mode = SessionMode::unknown;
};
```

### 4.2 RtmpCookie - 连接 Cookie

**文件**：`src/Rtmp/RtmpProtocol.h`

```cpp
struct RtmpCookie {
    std::string app;
    std::string stream_id;
    std::string tc_url;
    double transaction_id;
    // ... 其他连接信息
};
```

---

## 五、媒体源与复用器

### 5.1 RtmpMediaSource - RTMP 媒体源

**文件**：`src/Rtmp/RtmpMediaSource.h`

```cpp
class RtmpMediaSource : public MediaSource {
public:
    using Ptr = std::shared_ptr<RtmpMediaSource>;
    using RingType = RingBuffer<RtmpPacket::Ptr>;
    
    static Ptr create(const std::string &vhost,
                      const std::string &app,
                      const std::string &stream_id);
    
    std::string getSchema() const override { return "rtmp"; }
    
    // 获取 RingBuffer
    RingType::Ptr getRing() const { return _ring; }
    
    // 输入 RTMP 包
    void onWrite(const RtmpPacket::Ptr &packet);
    
    // 获取元数据
    const AMFValue &getMetadata() const { return _metadata; }
    void setMetadata(const AMFValue &metadata);
    
private:
    RingType::Ptr _ring;
    AMFValue _metadata;
    RtmpDemuxer::Ptr _demuxer;
};
```

### 5.2 RtmpMuxer - RTMP 复用器

**文件**：`src/Rtmp/RtmpMuxer.h`

**职责**：将 Frame 封装为 RTMP 包。

```cpp
class RtmpMuxer : public FrameWriterInterface {
public:
    using Ptr = std::shared_ptr<RtmpMuxer>;
    
    // 创建复用器
    static Ptr create();
    
    // 输入帧
    void inputFrame(const Frame::Ptr &frame) override;
    
    // 添加轨道
    void addTrack(const Track::Ptr &track) override;
    
    // 轨道添加完成
    void addTrackCompleted() override;
    
    // 设置输出回调
    void setOnRtmpPacket(const std::function<void(const RtmpPacket::Ptr &)> &cb);
    
private:
    // 编码视频帧为 RTMP 格式
    void inputVideo(const Frame::Ptr &frame);
    
    // 编码音频帧为 RTMP 格式
    void inputAudio(const Frame::Ptr &frame);
    
    // 发送元数据
    void sendMetadata();
    
    std::map<CodecId, Track::Ptr> _tracks;
    std::function<void(const RtmpPacket::Ptr &)> _on_rtmp_packet;
    bool _track_ready = false;
};
```

### 5.3 RtmpDemuxer - RTMP 解复用器

**文件**：`src/Rtmp/RtmpDemuxer.h`

**职责**：将 RTMP 包解析为 Frame。

```cpp
class RtmpDemuxer : public FrameWriterInterface {
public:
    using Ptr = std::shared_ptr<RtmpDemuxer>;
    
    // 创建解复用器
    static Ptr create();
    
    // 输入 RTMP 包
    void inputRtmpPacket(const RtmpPacket::Ptr &packet);
    
    // 获取轨道
    std::vector<Track::Ptr> getTracks() const;
    
    // 是否准备好
    bool isReady() const;
    
    // 设置输出回调
    void setOnFrame(const std::function<void(const Frame::Ptr &)> &cb);
    void setOnTrack(const std::function<void(const Track::Ptr &)> &cb);
    
private:
    // 解析视频包
    void parseVideo(const RtmpPacket::Ptr &packet);
    
    // 解析音频包
    void parseAudio(const RtmpPacket::Ptr &packet);
    
    // 解析元数据
    void parseMetadata(const RtmpPacket::Ptr &packet);
    
    std::map<TrackType, Track::Ptr> _tracks;
    std::function<void(const Frame::Ptr &)> _on_frame;
    std::function<void(const Track::Ptr &)> _on_track;
    bool _track_ready = false;
};
```

---

## 六、播放器与推流器

### 6.1 RtmpPlayer - RTMP 播放器

**文件**：`src/Rtmp/RtmpPlayer.h`

**职责**：作为客户端播放 RTMP 流。

```cpp
class RtmpPlayer : public PlayerBase, public TcpClient, public RtmpProtocol {
public:
    using Ptr = std::shared_ptr<RtmpPlayer>;
    
    // 创建播放器
    static Ptr create(const EventPoller::Ptr &poller);
    
    // 开始播放
    void play(const std::string &url) override;
    
    // 停止播放
    void teardown() override;
    
protected:
    // TcpClient 回调
    void onConnect(const SockException &err) override;
    void onRecv(const Buffer::Ptr &buf) override;
    void onErr(const SockException &err) override;
    
    // RTMP 命令响应
    void onCmd_result(const AMFValue &val);
    void onCmd_onStatus(const AMFValue &val);
    void onCmd_onMetaData(const AMFValue &val);
    
    // 收到音视频数据
    void onRtmpPacket(const RtmpPacket::Ptr &packet) override;
    
private:
    std::string _url;
    RtmpUrl _rtmp_url;
    RtmpDemuxer::Ptr _demuxer;
    
    enum class PlayState {
        uninitialized,
        connecting,
        connected,
        creating_stream,
        stream_created,
        playing,
        play_done
    } _state = PlayState::uninitialized;
};
```

### 6.2 RtmpPlayerBase - 播放器基类

**文件**：`src/Rtmp/RtmpPlayer.h`

```cpp
class RtmpPlayerBase : public PlayerBase {
public:
    // 播放器基类通用接口
    virtual void play(const std::string &url) = 0;
    virtual void pause(bool pause) = 0;
    virtual void seek(float progress) = 0;
    virtual void setSpeed(float speed) = 0;
};
```

### 6.3 RtmpPusher - RTMP 推流器

**文件**：`src/Rtmp/RtmpPusher.h`

**职责**：作为客户端向 RTMP 服务器推流。

```cpp
class RtmpPusher : public PusherBase, public TcpClient, public RtmpProtocol {
public:
    using Ptr = std::shared_ptr<RtmpPusher>;
    
    // 创建推流器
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
    
    // RTMP 命令响应
    void onCmd_result(const AMFValue &val);
    void onCmd_onStatus(const AMFValue &val);
    
private:
    std::string _url;
    RtmpUrl _rtmp_url;
    RtmpMuxer::Ptr _muxer;
    
    enum class PushState {
        uninitialized,
        connecting,
        connected,
        creating_stream,
        stream_created,
        publishing,
        publish_done
    } _state = PushState::uninitialized;
};
```

### 6.4 RtmpPusherBase - 推流器基类

**文件**：`src/Rtmp/RtmpPusher.h`

```cpp
class RtmpPusherBase : public PusherBase {
public:
    virtual void publish(const std::string &url) = 0;
    virtual void inputFrame(const Frame::Ptr &frame) = 0;
};
```

---

## 七、URL 与请求/响应

### 7.1 RtmpUrl - RTMP URL 解析

**文件**：`src/Rtmp/RtmpProtocol.h`

```cpp
struct RtmpUrl {
    std::string protocol;    // "rtmp" 或 "rtmps"
    std::string host;        // 主机名
    uint16_t port = 1935;    // 端口
    std::string app;         // 应用名
    std::string stream;      // 流 ID
    std::string vhost;       // 虚拟主机
    
    // 从 URL 字符串解析
    bool parse(const std::string &url);
    
    // 生成 URL 字符串
    std::string toString() const;
};
```

### 7.2 RtmpRequest / RtmpResponse

**文件**：`src/Rtmp/RtmpProtocol.h`

```cpp
struct RtmpRequest {
    std::string command;           // 命令名
    double transaction_id;         // 事务 ID
    AMFValue params;               // 参数
    AMFValue info;                 // 额外信息
};

struct RtmpResponse {
    double transaction_id;
    AMFValue result;
    AMFValue status;
};
```

### 7.3 RtmpCallBack - 命令回调

**文件**：`src/Rtmp/RtmpProtocol.h`

```cpp
struct RtmpCallBack {
    double transaction_id;
    std::function<void(const AMFValue &)> callback;
    uint64_t create_time;
};
```

---

## 八、类清单

### 8.1 协议核心类

| 类名 | 文件 | 职责 |
|------|------|------|
| `RtmpProtocol` | RtmpProtocol.h | RTMP 协议处理器 |
| `RtmpChunk` | RtmpProtocol.h | RTMP 分块 |
| `RtmpPacket` | RtmpProtocol.h | RTMP 消息包 |
| `RtmpCookie` | RtmpProtocol.h | 连接 Cookie |
| `RtmpHandshake` | RtmpProtocol.h | 握手处理 |
| `RtmpReceiver` | RtmpProtocol.h | 接收器 |
| `RtmpSender` | RtmpProtocol.h | 发送器 |
| `BufferPartial` | RtmpProtocol.h | 部分缓冲区 |
| `BufferRaw` | RtmpProtocol.h | 原始缓冲区 |

### 8.2 会话与媒体源类

| 类名 | 文件 | 职责 |
|------|------|------|
| `RtmpSession` | RtmpSession.h | RTMP 会话 |
| `RtmpMediaSource` | RtmpMediaSource.h | RTMP 媒体源 |
| `RtmpMediaSourceImp` | RtmpMediaSource.h | 媒体源实现 |
| `RtmpMuxer` | RtmpMuxer.h | RTMP 复用器 |
| `RtmpDemuxer` | RtmpDemuxer.h | RTMP 解复用器 |
| `RtmpMediaSourceMuxer` | RtmpMuxer.h | 媒体源复用器 |
| `RtmpMediaSourceMuxer::RingDelegate` | RtmpMuxer.h | Ring 委托 |
| `RtmpMediaSourceMuxer::RingType` | RtmpMuxer.h | Ring 类型 |
| `RtmpMediaSourceMuxer::TrackListener` | RtmpMuxer.h | 轨道监听器 |

### 8.3 播放器/推流器类

| 类名 | 文件 | 职责 |
|------|------|------|
| `RtmpPlayer` | RtmpPlayer.h | RTMP 播放器 |
| `RtmpPlayerImp` | RtmpPlayer.h | 播放器实现 |
| `RtmpPlayerBase` | RtmpPlayer.h | 播放器基类 |
| `RtmpPusher` | RtmpPusher.h | RTMP 推流器 |
| `RtmpPusherImp` | RtmpPusher.h | 推流器实现 |
| `RtmpPusherBase` | RtmpPusher.h | 推流器基类 |

### 8.4 AMF 类

| 类名 | 文件 | 职责 |
|------|------|------|
| `AMFValue` | AMF.h | AMF 值 |
| `AMFEncoder` | AMF.h | AMF 编码器 |
| `AMFDecoder` | AMF.h | AMF 解码器 |

### 8.5 辅助类

| 类名 | 文件 | 职责 |
|------|------|------|
| `RtmpUrl` | RtmpProtocol.h | URL 解析 |
| `RtmpRequest` | RtmpProtocol.h | 请求结构 |
| `RtmpResponse` | RtmpProtocol.h | 响应结构 |
| `RtmpCallBack` | RtmpProtocol.h | 命令回调 |

### 8.6 结构体

| 名称 | 文件 | 用途 |
|------|------|------|
| `RtmpHeader` | RtmpProtocol.h | RTMP 消息头 |
| `RtmpPacketInfo` | RtmpProtocol.h | 包信息 |
| `RtmpMediaSource::RingDelegate` | RtmpMediaSource.h | Ring 委托 |

### 8.7 枚举

| 名称 | 文件 | 用途 |
|------|------|------|
| `RtmpCodecId` | RtmpProtocol.h | 编解码器 ID |
| `RtmpFrameType` | RtmpProtocol.h | 帧类型 |
| `RtmpPacketType` | RtmpProtocol.h | 包类型 |
| `RtmpMsgType` | RtmpProtocol.h | 消息类型 |
| `RtmpChunkType` | RtmpProtocol.h | 分块类型 |
| `RtmpHandshakeState` | RtmpProtocol.h | 握手状态 |
| `RtmpCommand` | RtmpProtocol.h | RTMP 命令 |

---

## 九、架构设计

### 9.1 RTMP 协议栈层次

```
┌─────────────────────────────────────────┐
│           应用层 (AMF 命令)              │
│   connect/publish/play/pause/seek       │
├─────────────────────────────────────────┤
│           消息层 (RtmpPacket)            │
│   Audio/Video/Metadata/Control          │
├─────────────────────────────────────────┤
│           分块层 (RtmpChunk)             │
│   消息分块与重组                          │
├─────────────────────────────────────────┤
│           传输层 (Socket)                │
│   TCP 连接与握手                          │
└─────────────────────────────────────────┘
```

### 9.2 推流流程

```
OBS/FFmpeg (推流端)
    │
    │ 1. TCP 连接
    ▼
┌─────────────────┐
│  RtmpSession    │
│  (服务器端)      │
└────────┬────────┘
         │
         │ 2. RTMP 握手
         │ 3. connect 命令
         │ 4. createStream
         │ 5. publish 命令
         ▼
┌─────────────────┐
│ RtmpDemuxer     │
│ (解析音视频数据) │
└────────┬────────┘
         │
         │ 6. 输出 Frame
         ▼
┌─────────────────┐
│MultiMediaSource │
│    Muxer        │
│ (多路复用分发)   │
└─────────────────┘
```

### 9.3 播放流程

```
播放器 (VLC/FFplay)
    │
    │ 1. TCP 连接
    ▼
┌─────────────────┐
│  RtmpSession    │
│  (服务器端)      │
└────────┬────────┘
         │
         │ 2. RTMP 握手
         │ 3. connect 命令
         │ 4. createStream
         │ 5. play 命令
         ▼
┌─────────────────┐
│ RtmpMediaSource │
│  (获取媒体源)    │
└────────┬────────┘
         │
         │ 6. 读取 Frame
         ▼
┌─────────────────┐
│  RtmpMuxer      │
│ (封装为 RTMP 包) │
└────────┬────────┘
         │
         │ 7. 发送给播放器
         ▼
```

---

## 十、参考信息

### 10.1 关键源码路径

| 文件 | 说明 |
|------|------|
| `src/Rtmp/RtmpProtocol.cpp` | 协议核心实现 |
| `src/Rtmp/RtmpSession.cpp` | 会话处理 |
| `src/Rtmp/AMF.cpp` | AMF 编解码 |
| `src/Rtmp/RtmpMuxer.cpp` | 复用器实现 |
| `src/Rtmp/RtmpDemuxer.cpp` | 解复用器实现 |

### 10.2 与其他模块关系

```
Rtmp (协议层)
    │
    ├──▶ Common (MediaSource)
    │       RtmpMediaSource 注册到全局管理器
    │
    ├──▶ Extension (Frame/Track)
    │       RtmpDemuxer 输出 Frame
    │       RtmpMuxer 输入 Frame
    │
    └──▶ ZLToolKit (网络层)
            RtmpSession 继承 Session
            RtmpPlayer/RtmpPusher 继承 TcpClient
```

---

**文档版本**: v1.0
**更新日期**: 2026-04-22
**覆盖类数**: 40 个

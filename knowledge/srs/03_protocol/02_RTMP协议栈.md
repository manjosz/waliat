---
tags: ['srs', 'streaming', 'server', 'protocol']
---

# 303 RTMP协议栈

> 对应源码：`src/protocol/srs_protocol_rtmp_stack.hpp`（1641行）

## 1. 模块概述

RTMP Chunk Stream协议核心引擎，包含协议栈消息收发、26个命令/控制Packet类、客户端/服务端角色封装。

## 2. 宏定义

### 2.1 AMF0命令字符串（14个）

| 宏 | 值 | 对应RTMP规范章节 |
|:---|:---|:---|
| `RTMP_AMF0_COMMAND_CONNECT` | `"connect"` | 7.2.1.1 |
| `RTMP_AMF0_COMMAND_CREATE_STREAM` | `"createStream"` | 7.2.1.3 |
| `RTMP_AMF0_COMMAND_CLOSE_STREAM` | `"closeStream"` | 7.2.1.5 |
| `RTMP_AMF0_COMMAND_PLAY` | `"play"` | 7.2.2.1 |
| `RTMP_AMF0_COMMAND_PAUSE` | `"pause"` | 7.2.2.3 |
| `RTMP_AMF0_COMMAND_ON_BW_DONE` | `"onBWDone"` | - |
| `RTMP_AMF0_COMMAND_ON_STATUS` | `"onStatus"` | 7.2.2.6 |
| `RTMP_AMF0_COMMAND_RESULT` | `"_result"` | 响应标记 |
| `RTMP_AMF0_COMMAND_ERROR` | `"_error"` | 错误响应标记 |
| `RTMP_AMF0_COMMAND_RELEASE_STREAM` | `"releaseStream"` | FMLE流程 |
| `RTMP_AMF0_COMMAND_FC_PUBLISH` | `"FCPublish"` | FMLE流程 |
| `RTMP_AMF0_COMMAND_UNPUBLISH` | `"FCUnpublish"` | FMLE流程 |
| `RTMP_AMF0_COMMAND_PUBLISH` | `"publish"` | 7.2.2.4 |
| `RTMP_AMF0_DATA_SAMPLE_ACCESS` | `"|RtmpSampleAccess"` | 安全策略 |

### 2.2 签名常量

| 宏 | 值 | 说明 |
|:---|:---|:---|
| `RTMP_SIG_FMS_VER` | `"3,5,3,888"` | FMS版本号 |
| `RTMP_SIG_AMF0_VER` | `0` | AMF0编码版本 |
| `RTMP_SIG_CLIENT_ID` | `"ASAICiss"` | 客户端标识 |

### 2.3 onStatus常量（10个）

| 宏 | 值 | 用途 |
|:---|:---|:---|
| `StatusLevel` | `"level"` | onStatus对象级别字段 |
| `StatusCode` | `"code"` | onStatus对象码字段 |
| `StatusDescription` | `"description"` | onStatus对象描述字段 |
| `StatusDetails` | `"details"` | onStatus对象详情字段 |
| `StatusClientId` | `"clientid"` | onStatus对象客户端ID字段 |
| `StatusLevelStatus` | `"status"` | 正常状态级别 |
| `StatusLevelError` | `"error"` | 错误状态级别 |
| `StatusCodeConnectSuccess` | `"NetConnection.Connect.Success"` | 连接成功 |
| `StatusCodeConnectRejected` | `"NetConnection.Connect.Rejected"` | 连接被拒绝 |
| `StatusCodeStreamReset` | `"NetStream.Play.Reset"` | 播放重置 |
| `StatusCodeStreamStart` | `"NetStream.Play.Start"` | 播放开始 |
| `StatusCodeStreamPause` | `"NetStream.Pause.Notify"` | 暂停通知 |
| `StatusCodeStreamUnpause` | `"NetStream.Unpause.Notify"` | 恢复通知 |
| `StatusCodePublishStart` | `"NetStream.Publish.Start"` | 发布开始 |
| `StatusCodeDataStart` | `"NetStream.Data.Start"` | 数据流开始 |
| `StatusCodeUnpublishSuccess` | `"NetStream.Unpublish.Success"` | 取消发布成功 |

## 3. 枚举

### 3.1 SrsRtmpConnType（客户端类型，12值）

```cpp
enum SrsRtmpConnType {
    SrsRtmpConnUnknown          = 0x0000,  // 未知
    // 播放器
    SrsRtmpConnPlay             = 0x0100,  // RTMP播放
    SrsHlsPlay                  = 0x0101,  // HLS播放
    SrsFlvPlay                  = 0x0102,  // HTTP-FLV播放
    SrsRtcConnPlay              = 0x0110,  // WebRTC播放
    SrsSrtConnPlay              = 0x0120,  // SRT播放
    // 发布者
    SrsRtmpConnFMLEPublish      = 0x0200,  // FMLE发布
    SrsRtmpConnFlashPublish     = 0x0201,  // Flash发布
    SrsRtmpConnHaivisionPublish = 0x0202,  // Haivision发布
    SrsRtcConnPublish           = 0x0210,  // WebRTC发布
    SrsSrtConnPublish           = 0x0220,  // SRT发布
};
```

> 位掩码设计：高字节区分播放(0x01)/发布(0x02)/未知(0x00)，低字节区分协议类型。`srs_client_type_string()`转字符串，`srs_client_type_is_publish()`判断是否为发布者。

### 3.2 SrsPeerBandwidthType（对端带宽限制类型，3值）

```cpp
enum SrsPeerBandwidthType {
    SrsPeerBandwidthHard   = 0,  // 硬限制：立即生效
    SrsPeerBandwidthSoft   = 1,  // 软限制：建议性
    SrsPeerBandwidthDynamic = 2, // 动态限制
};
```

### 3.3 SrcPCUCEventType（用户控制事件类型，8值）

```cpp
enum SrcPCUCEventType {
    SrcPCUCStreamBegin      = 0x00,  // 4B event-data: stream ID
    SrcPCUCStreamEOF        = 0x01,  // 4B: stream ID
    SrcPCUCStreamDry        = 0x02,  // 4B: stream ID
    SrcPCUCSetBufferLength  = 0x03,  // 8B: stream ID + buffer length
    SrcPCUCStreamIsRecorded = 0x04,  // 4B: stream ID
    // 0x05 保留
    SrcPCUCPingRequest      = 0x06,  // 4B: timestamp
    SrcPCUCPingResponse     = 0x07,  // 4B: timestamp
    SrsPCUCFmsEvent0        = 0x1a,  // 1B event-data (FMS控制事件)
};
```

## 4. 核心协议类

### 4.1 SrsRtmpCommand（Packet基类）

```cpp
class SrsRtmpCommand {
public:
    virtual srs_error_t to_msg(SrsRtmpCommonMessage *msg, int stream_id);
    virtual srs_error_t encode(int &size, char *&payload);
    virtual srs_error_t decode(SrsBuffer *stream);
    virtual int get_message_type();
protected:
    virtual int get_size();
    virtual srs_error_t encode_packet(SrsBuffer *stream);
};
```

> 所有26个Packet类均继承`SrsRtmpCommand`。`encode()`采用模板方法模式：先调用`get_size()`分配内存，再调用`encode_packet()`写入数据。

### 4.2 SrsProtocol（核心协议引擎）

```cpp
class SrsProtocol {
private:
    class AckWindowSize {
    public:
        uint32_t window_;              // 窗口大小
        int64_t nb_recv_bytes_;        // 已接收字节数
        uint32_t sequence_number_;     // 上次响应的序列号
    };

    ISrsProtocolReadWriter *skt_;                          // 底层传输
    std::map<double, std::string> requests_;               // 已发请求(transactionId→command_name)
    std::map<int, SrsChunkStream *> chunk_streams_;        // CID→ChunkStream映射
    SrsChunkStream **cs_cache_;                            // ChunkStream指针缓存
    SrsFastStream *in_buffer_;                             // 输入字节缓存
    int32_t in_chunk_size_;                                // 输入chunk大小（默认128）
    AckWindowSize in_ack_size_;                            // 输入ACK窗口
    AckWindowSize out_ack_size_;                           // 输出ACK窗口
    int32_t in_buffer_length_;                             // 对端设置的buffer长度
    bool auto_response_when_recv_;                         // 自动响应开关（默认true）
    std::vector<SrsRtmpCommand *> manual_response_queue_; // 手动响应队列

    iovec *out_iovs_;                                      // 输出iovec缓存
    int nb_out_iovs_;                                     // 当前iovec数量
    char *out_c0c3_caches_;                                // type0/3 chunk header缓存（堆分配）
    int32_t out_chunk_size_;                               // 输出chunk大小（默认128）

public:
    // 核心API
    virtual srs_error_t recv_message(SrsRtmpCommonMessage **pmsg);
    virtual srs_error_t decode_message(SrsRtmpCommonMessage *msg, SrsRtmpCommand **ppacket);
    virtual srs_error_t send_and_free_message(SrsMediaPacket *msg, int stream_id);
    virtual srs_error_t send_and_free_messages(SrsMediaPacket **msgs, int nb_msgs, int stream_id);
    virtual srs_error_t send_and_free_packet(SrsRtmpCommand *packet, int stream_id);

    // 类型安全的期望消息接收（模板方法）
    template <class T>
    srs_error_t expect_message(SrsRtmpCommonMessage **pmsg, T **ppacket);
};
```

> `SrsProtocol`是RTMP协议栈的核心引擎，负责Chunk Stream的分片/重组、消息收发、ACK自动响应。使用iovec批量发送优化性能。

### 4.3 SrsChunkStream（Chunk流缓存）

```cpp
class SrsChunkStream {
public:
    char fmt_;                       // 基本头fmt字段（0-3）
    int cid_;                        // chunk stream ID
    SrsMessageHeader header_;        // 缓存的消息头
    bool has_extended_timestamp_;    // 是否使用扩展时间戳
    SrsRtmpCommonMessage *msg_;      // 正在组装的消息
    char *writing_pos_;              // 当前写入位置
    int64_t msg_count_;              // 已解码消息计数
    int32_t extended_timestamp_;     // 扩展时间戳（独立存储，见PR #4356）
};
```

> RTMP Chunk Stream通过CID复用同一条TCP连接，每个CID对应一个`SrsChunkStream`实例。

## 5. 请求与响应模型

### 5.1 ISrsRequest（请求抽象接口）

```cpp
class ISrsRequest {
public:
    std::string ip_;              // 客户端IP
    std::string tcUrl_;           // RTMP URL
    std::string pageUrl_;
    std::string swfUrl_;
    double objectEncoding_;
    std::string schema_;          // 协议（rtmp/rtmps）
    std::string vhost_;           // 虚拟主机
    std::string host_;            // 主机地址
    int port_;                    // 端口
    std::string app_;             // 应用名
    std::string param_;           // 应用参数
    std::string stream_;          // 流名称
    std::string ice_ufrag_;       // ICE用户名
    std::string ice_pwd_;         // ICE密码
    srs_utime_t duration_;        // 播放时长限制
    SrsAmf0Object *args_;         // connect请求携带的附加参数
    std::string protocol_;        // 协议标识：rtmp/flv/flvs

    virtual ISrsRequest *copy() = 0;
    virtual void update_auth(ISrsRequest *req) = 0;
    virtual std::string get_stream_url() = 0;
    virtual void strip() = 0;
    virtual ISrsRequest *as_http() = 0;
};
```

### 5.2 SrsResponse（响应）

```cpp
struct SrsResponse {
    int stream_id_;     // createStream返回的stream ID
};
```

## 6. 客户端/服务端角色

### 6.1 SrsRtmpClient（客户端角色）

```cpp
class SrsRtmpClient {
public:
    // Protocol代理方法
    virtual srs_error_t recv_message(SrsRtmpCommonMessage **pmsg);
    virtual srs_error_t decode_message(SrsRtmpCommonMessage *msg, SrsRtmpCommand **ppacket);
    virtual srs_error_t send_and_free_message(SrsMediaPacket *msg, int stream_id);
    virtual srs_error_t send_and_free_packet(SrsRtmpCommand *packet, int stream_id);

    // 握手（自动尝试complex→simple降级）
    virtual srs_error_t handshake();
    virtual srs_error_t simple_handshake();
    virtual srs_error_t complex_handshake();

    // 业务流程
    virtual srs_error_t connect_app(std::string app, std::string tcUrl, ISrsRequest *r, bool dsu, SrsServerInfo *si);
    virtual srs_error_t create_stream(int &stream_id);
    virtual srs_error_t play(std::string stream, int stream_id, int chunk_size);
    virtual srs_error_t publish(std::string stream, int stream_id, int chunk_size);
    virtual srs_error_t fmle_publish(std::string stream, int &stream_id);
};
```

### 6.2 SrsRtmpServer（服务端角色）

```cpp
class SrsRtmpServer {
public:
    virtual srs_error_t handshake();
    virtual srs_error_t connect_app(ISrsRequest *req);
    virtual srs_error_t set_window_ack_size(int ack_size);
    virtual srs_error_t set_peer_bandwidth(int bandwidth, int type);
    virtual srs_error_t response_connect_app(ISrsRequest *req, const char *server_ip = NULL);
    virtual srs_error_t redirect(ISrsRequest *r, std::string url, bool &accepted);
    virtual void response_connect_reject(ISrsRequest *req, const char *desc);
    virtual srs_error_t on_bw_done();

    // 客户端类型识别（核心方法）
    virtual srs_error_t identify_client(int stream_id, SrsRtmpConnType &type, std::string &stream_name, srs_utime_t &duration);
    virtual srs_error_t set_chunk_size(int chunk_size);

    // 播放响应
    virtual srs_error_t start_play(int stream_id);
    virtual srs_error_t on_play_client_pause(int stream_id, bool is_pause);

    // 发布响应（4种编码器工作流）
    virtual srs_error_t start_fmle_publish(int stream_id);
    virtual srs_error_t start_haivision_publish(int stream_id);
    virtual srs_error_t fmle_unpublish(int stream_id, double unpublish_tid);
    virtual srs_error_t start_flash_publish(int stream_id);
    virtual srs_error_t start_publishing(int stream_id);
};
```

> `identify_client()`是服务端的核心方法，通过接收并解析不同命令包来判断客户端类型（FMLE/Flash/Haivision/播放器）。

### 6.3 SrsBasicRtmpClient（便捷客户端封装）

```cpp
class SrsBasicRtmpClient {
public:
    SrsBasicRtmpClient(std::string r, srs_utime_t ctm, srs_utime_t stm);
    virtual srs_error_t connect();   // 握手+连接+createStream一步到位
    virtual void close();
    virtual srs_error_t publish(int chunk_size, bool with_vhost = true, std::string *pstream = NULL);
    virtual srs_error_t play(int chunk_size, bool with_vhost = true, std::string *pstream = NULL);
};
```

> 封装TCP连接创建、握手、connect_app、createStream为一步`connect()`调用，是SRS内部转发和测试场景的高层API。

### 6.4 SrsServerInfo（服务端信息）

```cpp
struct SrsServerInfo {
    std::string ip_;
    std::string sig_;        // FMS签名
    int pid_, cid_, major_, minor_, revision_, build_;
};
```

## 7. Packet类体系（26个）

所有Packet继承`SrsRtmpCommand`，采用模板方法模式：`encode()`→`get_size()`→`encode_packet()`。

### 7.1 连接阶段Packet

| 类 | command_name_ | 关键字段 | 支持decode | 支持encode |
|:---|:---|:---|:---:|:---:|
| `SrsConnectAppPacket` | `"connect"` | `transaction_id_`, `command_object_`, `args_` | Y | Y |
| `SrsConnectAppResPacket` | `"_result"` | `transaction_id_`, `props_`, `info_` | Y | Y |

### 7.2 远程调用Packet

| 类 | command_name_ | 关键字段 | 支持decode | 支持encode |
|:---|:---|:---|:---:|:---:|
| `SrsCallPacket` | 自定义 | `transaction_id_`, `command_object_`, `arguments_` | Y | Y |
| `SrsCallResPacket` | 自定义 | `transaction_id_`, `command_object_`, `response_` | N | Y |

### 7.3 流管理Packet

| 类 | command_name_ | 关键字段 | 支持decode | 支持encode |
|:---|:---|:---|:---:|:---:|
| `SrsCreateStreamPacket` | `"createStream"` | `transaction_id_`, `command_object_` | Y | Y |
| `SrsCreateStreamResPacket` | `"_result"` | `transaction_id_`, `stream_id_` | Y | Y |
| `SrsCloseStreamPacket` | `"closeStream"` | `transaction_id_=0` | Y | N |
| `SrsFMLEStartPacket` | 可变 | `transaction_id_`, `stream_name_` | Y | Y |
| `SrsFMLEStartResPacket` | `"_result"` | `transaction_id_`, `args_` | Y | Y |
| `SrsPublishPacket` | `"publish"` | `stream_name_`, `type_` | Y | Y |
| `SrsPausePacket` | `"pause"` | `is_pause_`, `time_ms_` | Y | N |
| `SrsPlayPacket` | `"play"` | `stream_name_`, `start_`, `duration_`, `reset_` | Y | Y |
| `SrsPlayResPacket` | `"onStatus"` | `desc_`(AMF0 Object) | N | Y |

### 7.4 状态通知Packet

| 类 | command_name_ | 关键字段 | 支持decode | 支持encode |
|:---|:---|:---|:---:|:---:|
| `SrsOnBWDonePacket` | `"onBWDone"` | `transaction_id_=0` | N | Y |
| `SrsOnStatusCallPacket` | `"onStatus"` | `data_`(AMF0 Object) | N | Y |
| `SrsOnStatusDataPacket` | `"onStatus"` | `data_`(AMF0 Object) | N | Y |
| `SrsNaluSampleAccessPacket` | `"|RtmpSampleAccess"` | `video_sample_access_`, `audio_sample_access_` | N | Y |
| `SrsOnMetaDataPacket` | `"onMetaData"` | `name_`, `metadata_` | Y | Y |

### 7.5 协议控制Packet

| 类 | message type | 关键字段 | 支持decode | 支持encode |
|:---|:---|:---|:---:|:---:|
| `SrsSetWindowAckSizePacket` | 5 | `ackowledgement_window_size_` | Y | Y |
| `SrsAcknowledgementPacket` | 3 | `sequence_number_` | Y | Y |
| `SrsSetChunkSizePacket` | 1 | `chunk_size_`（最大65536） | Y | Y |
| `SrsSetPeerBandwidthPacket` | 6 | `bandwidth_`, `type_` | N | Y |
| `SrsUserControlPacket` | 4 | `event_type_`, `event_data_`, `extra_data_` | Y | Y |

## 8. 类关系总览

```
协议引擎层:
  SrsProtocol (Chunk Stream编解码引擎)
    ├── SrsChunkStream ×N (CID缓存)
    ├── AckWindowSize ×2 (in/out)
    └── SrsFastStream (in_buffer_)

角色封装层:
  SrsRtmpClient ◆── SrsProtocol
  │     └── SrsHandshakeBytes
  SrsRtmpServer ◆── SrsProtocol
  │     └── SrsHandshakeBytes
  SrsBasicRtmpClient
        ├── SrsTcpClient (transport_)
        └── SrsRtmpClient (client_)

Packet体系:
  SrsRtmpCommand (基类)
    ├── 连接: SrsConnectAppPacket / SrsConnectAppResPacket
    ├── RPC:  SrsCallPacket / SrsCallResPacket
    ├── 流:   SrsCreateStreamPacket / SrsCreateStreamResPacket / SrsCloseStreamPacket
    │         SrsFMLEStartPacket / SrsFMLEStartResPacket
    │         SrsPublishPacket / SrsPausePacket / SrsPlayPacket / SrsPlayResPacket
    ├── 状态: SrsOnBWDonePacket / SrsOnStatusCallPacket / SrsOnStatusDataPacket
    │         SrsNaluSampleAccessPacket / SrsOnMetaDataPacket
    └── 协议: SrsSetWindowAckSizePacket / SrsAcknowledgementPacket / SrsSetChunkSizePacket
              SrsSetPeerBandwidthPacket / SrsUserControlPacket

请求模型:
  ISrsRequest (抽象接口) → SrsRequest (具体实现)
  SrsResponse
```

## 9. 设计要点

- **模板方法模式**：`SrsRtmpCommand::encode()`→`get_size()`→`encode_packet()`三步编码，视频/音频packet可覆写`encode()`直接设置payload避免拷贝
- **Composite vs Inheritance**：`SrsProtocol`组合`ISrsProtocolReadWriter`而非继承
- **类型安全期望消息**：`expect_message<T>()`模板方法自动丢弃不匹配的packet，避免手动类型转换
- **双角色对称设计**：`SrsRtmpClient`和`SrsRtmpServer`对等封装，共享`SrsProtocol`引擎和`SrsHandshakeBytes`
- **identify_client递归深度**：`identify_create_stream_client()`使用depth参数处理Flash编码器的嵌套createStream场景
- **SrsRtmpConnType位掩码**：高字节区分播放(0x01)/发布(0x02)，便于`is_publish()`快速判断
- **iovec批量发送**：`SrsProtocol`使用`iovec`数组+`out_c0c3_caches_`堆分配优化chunk header缓存

## 10. 工程参考

- **SrsProtocol的Composite设计**比Inheritance更灵活，可直接复用此模式
- **iovec批量发送+chunk header堆缓存**是高并发场景的关键优化，值得深入借鉴
- **类型安全expect_message模板**消除了手动类型转换的风险，建议采用类似设计
- **26个Packet类的模板方法模式**清晰分离了序列化逻辑和协议语义，但类的数量较多，可考虑用更紧凑的方案

---

*关联文档：[302_AMF0编解码](302_AMF0编解码.md)、[304_RTMP握手](304_RTMP握手.md)、[317_RTMP消息数组](317_RTMP消息数组.md)*
*对应源码文件：`src/protocol/srs_protocol_rtmp_stack.hpp`, `src/protocol/srs_protocol_rtmp_conn.hpp`*

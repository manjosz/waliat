---
tags: ['zlm', 'media', 'streaming', 'server']
---

# 22. WebRTC 信令与代理详解

> **覆盖源码**：`webrtc/IceSession.cpp/.hpp`、`webrtc/WebRtcClient.cpp/.h`、`webrtc/WebRtcProxyPlayer.cpp/.h`、`webrtc/WebRtcProxyPlayerImp.h`、`webrtc/WebRtcProxyPusher.cpp/.h`、`webrtc/WebRtcSignalingMsg.cpp/.h`、`webrtc/WebRtcSignalingPeer.cpp/.h`、`webrtc/WebRtcSignalingSession.cpp/.h`、`webrtc/WebRtcTalk.cpp/.h`

---

## 1. 模块概述

ZLMediaKit 的 WebRTC 支持分为两个完整的子系统：

1. **信令子系统**（Signaling）：基于 WebSocket 实现自定义的房间信令协议，负责 SDP 协商和 ICE Candidate 交换。
2. **代理子系统**（Proxy）：将 WebRTC 传输能力封装为标准的 PlayerBase/PusherBase 接口，使上层业务代码无感知地使用 WebRTC 拉流/推流。

还包括：
- **IceSession**：ICE 会话管理，将 ICE 传输层和 HTTP 请求解析组合到一个 Session 中；
- **WebRtcTalk**：双向对讲实现，基于 RtspMediaSource 构建 WebRTC 实时双工通话场景。

---

## 2. 信令消息协议（WebRtcSignalingMsg）

### 2.1 消息常量定义

**文件**：`webrtc/WebRtcSignalingMsg.h/.cpp`

ZLMediaKit 的自定义 WebRTC 信令协议基于 JSON over WebSocket。所有消息均为 JSON 对象，字段名全部由 `namespace mediakit::Rtc` 中的 `const char*` 常量统一定义，避免魔术字符串。

```
消息格式：
{
  "class":          "request" | "accept" | "reject" | "indication",
  "method":         "register" | "unregister" | "call" | "bye" | "candidate",
  "transaction_id": "<唯一消息ID>",
  "room_id":        "<房间ID>",
  "guest_id":       "<独立会话唯一ID>",
  "sender":         "<发送方标识>",
  ...
}
```

**消息分类**：
- `request`：需要对端应答的请求（如 register、call）
- `accept`：对 request 的成功应答
- `reject`：对 request 的拒绝应答
- `indication`：无需应答的通知（如 bye、candidate）

**方法类型**：

| 方法 | 方向 | 说明 |
|------|------|------|
| `register` | Peer→Server | 注册到房间，获取 room_key |
| `unregister` | Peer→Server | 从房间注销 |
| `call` | Peer→Server 或 Server→Peer | 呼叫（请求拉流/推流，携带 SDP offer） |
| `bye` | indication | 挂断 |
| `candidate` | indication | ICE Candidate 交换 |

**媒体流相关字段**：

| 字段 | 说明 |
|------|------|
| `type` | `play`（拉流）或 `push`（推流）|
| `vhost` / `app` / `stream` | 媒体流三元组 |
| `sdp` | SDP 协商内容 |
| `ice_servers` / `url` / `ufrag` / `pwd` | ICE 服务器和凭证信息 |

---

## 3. ICE 会话（IceSession）

### 3.1 类结构

**文件**：`webrtc/IceSession.hpp/.cpp`

```cpp
class IceSession : public toolkit::Session,
                   public RTC::IceTransport::Listener,
                   public HttpRequestSplitter {
public:
    // 静态工厂：根据 Buffer 内容判断该分配给哪个 EventPoller
    static toolkit::EventPoller::Ptr queryPoller(const toolkit::Buffer::Ptr &buffer);

    // Session 回调
    void onRecv(const toolkit::Buffer::Ptr &) override;
    void onError(const toolkit::SockException &err) override;
    void onManager() override;

    // IceTransport::Listener 回调
    void onIceTransportRecvData(...) override;      // ICE 通道收到媒体数据
    void onIceTransportGatheringCandidate(...) override;  // 收集到候选者
    void onIceTransportDisconnected() override;
    void onIceTransportCompleted() override;

    // HttpRequestSplitter 回调（处理 ICE-over-TCP 的 HTTP 封包边界）
    ssize_t onRecvHeader(const char *data, size_t len) override;
    const char *onSearchPacketTail(const char *data, size_t len) override;

protected:
    bool _over_tcp = false;  // 是否使用 TCP 传输
    RTC::IceTransport::Pair::Ptr _session_pair;
    RTC::IceServer::Ptr _ice_transport;
};
```

### 3.2 IceSessionManager

全局单例，管理所有活跃的 `IceSession`，以 ICE ufrag 为 key 进行查找和路由。

```cpp
class IceSessionManager {
public:
    static IceSessionManager &Instance();
    IceSession::Ptr getItem(const std::string& key);
    void addItem(const std::string& key, const IceSession::Ptr &ptr);
    void removeItem(const std::string& key);
};
```

### 3.3 设计要点

- 多重继承融合了 Session（网络 I/O）、IceTransport::Listener（ICE 事件）、HttpRequestSplitter（TCP 封包拆分），实现零额外层次的 UDP/TCP 双栈 ICE 接入。
- `queryPoller` 是 UDP 多播场景下的关键路由函数：在 ZLMediaKit 多线程 I/O 模型中，需要将特定 ICE 会话的所有包路由到同一 poller 线程，避免并发竞争。

---

## 4. 服务端信令会话（WebRtcSignalingSession）

### 4.1 类结构

**文件**：`webrtc/WebRtcSignalingSession.h/.cpp`

```cpp
class WebRtcSignalingSession : public toolkit::Session {
public:
    // 消息处理入口
    void onRecv(const toolkit::Buffer::Ptr &) override;
    void onError(const toolkit::SockException &err) override;
    void onManager() override;

protected:
    // 请求处理（需要应答）
    void handleRegisterRequest(SIGNALING_MSG_ARGS);   // 注册到房间
    void handleUnregisterRequest(SIGNALING_MSG_ARGS); // 从房间注销
    void handleCallRequest(SIGNALING_MSG_ARGS);       // 呼叫（发 SDP offer）
    void handleCallAccept(SIGNALING_MSG_ARGS);        // 呼叫接受

    // 通知处理（无需应答）
    void handleByeIndication(SIGNALING_MSG_ARGS);         // 挂断
    void handleCandidateIndication(SIGNALING_MSG_ARGS);   // ICE Candidate

    // 转发逻辑
    void forwardCallRequest(WeakPtr sender, SIGNALING_MSG_ARGS);
    void forwardCallAccept(SIGNALING_MSG_ARGS);
    void forwardBye(SIGNALING_MSG_ARGS);

    // 应答发送
    void sendRegisterAccept(Json::Value& body, const std::string& transaction_id);
    void sendRejectResponse(...);

private:
    std::string _room_id;
    // 作为主叫: guest_id -> peer_room_id
    std::unordered_map<std::string, std::string> _tours;
    // 作为被叫: peer_guest_id -> Session 弱引用
    std::unordered_map<std::string, WeakPtr> _guests;
};

// WebSocket 封装（明文 + TLS）
using WebRtcWebcosktSignalingSession = WebSocketSession<WebRtcSignalingSession, HttpSession>;
using WebRtcWebcosktSignalSslSession = WebSocketSession<WebRtcSignalingSession, HttpsSession>;
```

### 4.2 会话生命周期

```
Peer A (register)  →  Server  ←  Peer B (register)
         ↓
Peer A 向 Peer B 发 call (SDP offer)
         ↓ forwardCallRequest
Peer B 收到 call → 回复 accept (SDP answer) → forwardCallAccept
         ↓
两端 ICE Candidate 交换 (candidate indication 转发)
         ↓
ICE 连通 → WebRTC 媒体流建立
         ↓
任一方发 bye → Server 转发 → 对端断开
```

### 4.3 设计要点

- 使用 WebSocket 作为信令通道，天然支持全双工推送；
- `_tours` 和 `_guests` 分别记录主叫和被叫关系，支持一个房间内多路呼叫；
- `handleCallReject` 直接宏定义为 `handleCallAccept`，因为拒绝和接受共享相同的转发逻辑，由消息内容区分；
- 全局函数 `listWebrtcRooms`、`getWebrtcRoomKeeper` 暴露给 API 层查询所有活跃信令会话。

---

## 5. 客户端信令对等节点（WebRtcSignalingPeer）

### 5.1 类结构

**文件**：`webrtc/WebRtcSignalingPeer.h/.cpp`

`WebRtcSignalingPeer` 是服务端 `WebRtcSignalingSession` 的客户端镜像，以 WebSocket 客户端身份接入信令服务器，用于跨服务器级联或 SDK 端主动发起 WebRTC 通话。

```cpp
class WebRtcSignalingPeer : public WebSocketClient<toolkit::TcpClient> {
public:
    // 连接生命周期
    void connect();
    void regist(cb);     // 注册到房间，获取 room_key
    void unregist(cb);   // 注销

    // 发起/结束通话
    void checkIn(peer_room_id, tuple, identifier, offer, is_play, cb, timeout_sec);
    void checkOut(peer_room_id);

    // ICE Candidate 交换
    void candidate(transport_identifier, candidate, ice_ufrag, ice_pwd);

    // 服务端 call 请求的应答入口
    void processOffer(SIGNALING_MSG_ARGS, WebRtcInterface &transport);
    void answer(guest_id, tuple, identifier, sdp, is_play, transaction_id);

protected:
    // 请求超时检查
    void checkResponseExpired();

    // 请求/应答分发
    bool responseFilter(SIGNALING_MSG_ARGS, ResponseTrigger& trigger);
    void sendRegisterRequest(ResponseTrigger);
    void handleRegisterAccept(SIGNALING_MSG_ARGS);
    void sendCallRequest(...);
    void sendCallAccept(...);
    void handleCallRequest(SIGNALING_MSG_ARGS);   // 被叫处理
    void handleCallAccept(SIGNALING_MSG_ARGS);    // 主叫收到应答
    void sendByeIndication(...);
    void handleCandidateIndication(SIGNALING_MSG_ARGS);

private:
    toolkit::Timer::Ptr _expire_timer;   // 超时检查定时器
    std::string _room_key;               // 注册成功后服务器返回的唯一 key
    std::string _room_id;

    // 作为被叫: peer_guest_id -> transport_identifier
    std::unordered_map<std::string, std::string> _peer_guests;
    // 作为主叫: peer_room_id -> (guest_id, transport_identifier)
    std::unordered_map<std::string, std::pair<std::string, std::string>> _tours;

    RTC::IceServerInfo::Ptr _ice_server;
    // 待应答请求列表（带超时）
    std::unordered_map<std::string, ResponseTuple> _response_list;
};
```

### 5.2 超时机制

每次 `sendRequest()` 会将 `ResponseTuple`（含 callback + TTL + 发送时刻）插入 `_response_list`。`_expire_timer` 定期调用 `checkResponseExpired()`，对超时的请求触发错误回调并清理。

### 5.3 全局辅助函数

```cpp
// 添加/删除/列举所有 SignalingPeer 连接（供 WebAPI 使用）
void addWebrtcRoomKeeper(host, port, room_id, ssl, cb);
void delWebrtcRoomKeeper(key, cb);
void listWebrtcRoomKeepers(cb);
Json::Value ToJson(const WebRtcSignalingPeer::Ptr& p);
WebRtcSignalingPeer::Ptr getWebrtcRoomKeeper(host, port);
```

---

## 6. WebRTC 统一客户端（WebRtcClient）

### 6.1 类结构

**文件**：`webrtc/WebRtcClient.h/.cpp`

`WebRtcClient` 是 WebRTC 代理播放器和代理推流器的公共基类，封装了 URL 解析、SDP 协商（支持 WHEP/WHIP 和 WebSocket 两种模式）、ICE 候选收集和连通性检测。

```cpp
class WebRTCUrl {
public:
    bool _is_ssl;
    std::string _full_url;
    std::string _negotiate_url;   // WHEP/WHIP 协商端点
    std::string _delete_url;      // WHEP/WHIP 资源释放端点
    std::string _target_secret;
    std::string _host;
    uint16_t _port;
    std::string _vhost, _app, _stream;
    WebRtcTransport::SignalingProtocols _signaling_protocols;
    std::string _peer_room_id;    // WebSocket 信令专用：对端 room_id

    void parse(const std::string &url, bool isPlayer);
};

class WebRtcClient : public std::enable_shared_from_this<WebRtcClient> {
protected:
    // 子类必须实现
    virtual bool isPlayer() = 0;
    virtual void onResult(const toolkit::SockException &ex) = 0;

    // 子类可重写
    virtual void startConnect();
    virtual void onNegotiateFinish();
    virtual float getTimeOutSec();

    // 内部协商流程
    void doNegotiate();           // 分发到 WHEP/WHIP 或 WebSocket
    void doNegotiateWebsocket();  // WebSocket 信令流程
    void doNegotiateWhepOrWhip(); // WHEP/WHIP REST 协商
    void checkIn();               // 通过 SignalingPeer 进入房间
    void doBye();                 // 断开（分模式）
    void gatheringCandidate(IceServerInfo::Ptr);  // 触发 ICE Candidate 收集
    void connectivityCheck();

protected:
    WebRTCUrl _url;
    HttpRequester::Ptr _negotiate;  // WHEP/WHIP HTTP 协商器
    WebRtcSignalingPeer::Ptr _peer; // WebSocket 信令连接
    WebRtcTransport::Ptr _transport;
    bool _is_negotiate_finished = false;
};
```

### 6.2 协商协议选择

根据 URL 格式自动识别：
- `whep://` / `whip://` → WHEP/WHIP HTTP REST 协商
- 含 `room_id` 参数的 `webrtc://` → 自定义 WebSocket 信令协商

---

## 7. WebRTC 代理播放器（WebRtcProxyPlayer）

### 7.1 类层次

**文件**：`webrtc/WebRtcProxyPlayer.h/.cpp`、`webrtc/WebRtcProxyPlayerImp.h`

```
PlayerBase
    └── WebRtcProxyPlayer (+ WebRtcClient)
            └── WebRtcProxyPlayerImp (+ PlayerImp<> + TrackListener)
```

```cpp
class WebRtcProxyPlayer : public PlayerBase, public WebRtcClient {
public:
    // PlayerBase 接口实现
    void play(const std::string &strUrl) override;
    void teardown() override;
    void pause(bool pause) override;
    void speed(float speed) override;
    size_t getRecvSpeed() override;
    size_t getRecvTotalBytes() override;

protected:
    bool isPlayer() override { return true; }
    float getTimeOutSec() override;
    void onNegotiateFinish() override;

private:
    bool _benchmark_mode = false;   // 性能测试模式（不解码，仅统计带宽）
    toolkit::Ticker _recv_ticker;
    std::shared_ptr<toolkit::Timer> _check_timer;
};

class WebRtcProxyPlayerImp
    : public PlayerImp<WebRtcProxyPlayer, PlayerBase>
    , private TrackListener {
private:
    void startConnect() override;  // 绑定 Track 并触发协商
    void onResult(const toolkit::SockException &ex) override;
    std::vector<Track::Ptr> getTracks(bool ready = true) const override;

    bool addTrack(const Track::Ptr &track) override { return true; }
    void addTrackCompleted() override;  // Track 就绪后通知上层
};
```

### 7.2 使用方式

```cpp
auto player = std::make_shared<WebRtcProxyPlayerImp>(poller);
(*player)[Client::kNetAdapter] = "eth0";
player->play("whep://server.example.com/live/stream?secret=xxx");
player->setOnResult([](const SockException &ex) { ... });
```

---

## 8. WebRTC 代理推流器（WebRtcProxyPusher）

### 8.1 类层次

**文件**：`webrtc/WebRtcProxyPusher.h/.cpp`

```
PusherBase
    └── WebRtcProxyPusher (+ WebRtcClient)
```

```cpp
class WebRtcProxyPusher : public PusherBase, public WebRtcClient {
public:
    WebRtcProxyPusher(const EventPoller::Ptr &poller, const RtspMediaSource::Ptr &src);

    // PusherBase 接口实现
    void publish(const std::string &url) override;
    void teardown() override;
    size_t getSendSpeed() override;
    size_t getSendTotalBytes() override;

protected:
    void startConnect() override;   // 将 RtspMediaSource 绑定到 transport
    bool isPlayer() override { return false; }
    void onResult(const SockException &ex) override;
    float getTimeOutSec() override;

private:
    std::weak_ptr<RtspMediaSource> _push_src;  // 待推流的媒体源
};

// 简化别名
using WebRtcProxyPusherImp = PusherImp<WebRtcProxyPusher, PusherBase>;
```

### 8.2 推流数据流

```
RtspMediaSource（本地）
    ↓ (ring buffer reader)
WebRtcTransportImp
    ↓ (RTP 打包 → DTLS 加密)
IceSession → 对端 WebRTC 客户端
```

---

## 9. WebRTC 双向对讲（WebRtcTalk）

### 9.1 类结构

**文件**：`webrtc/WebRtcTalk.h/.cpp`

`WebRtcTalk` 继承自 `WebRtcTransportImp`，专门处理双工对讲场景：一路从 RtspMediaSource 下行发送（播放给对端），同时接收对端上行的音频 RTP，解码后回注系统。

```cpp
class WebRtcTalk : public WebRtcTransportImp {
public:
    // 工厂方法：创建对讲传输实例
    static Ptr create(
        const EventPoller::Ptr &poller,
        const RtspMediaSource::Ptr &src,
        const MediaInfo &info,
        WebRtcTransport::Role role,
        WebRtcTransport::SignalingProtocols signaling_protocols
    );

protected:
    void onStartWebRTC() override;          // ICE 建立后订阅媒体源
    void onDestory() override;              // 清理订阅和解复用器
    void onRtcConfigure(RtcConfigure &) const override;  // SDP 约束配置
    void onRecvRtp(MediaTrack &, const std::string &rid, RtpPacket::Ptr rtp) override;
                                            // 接收对端上行 RTP，送入 demuxer

private:
    MediaInfo _media_info;
    std::weak_ptr<RtspMediaSource> _play_src;  // 下行媒体源（对讲播出内容）
    RtspMediaSource::RingType::RingReader::Ptr _reader;
    RtspDemuxer::Ptr _demuxer;   // 解析上行 RTP → Frame
    RtpSender::Ptr _sender;      // 打包下行 Frame → RTP
};
```

### 9.2 对讲数据流

```
【下行】
RtspMediaSource (本地音频/视频)
    ↓ _reader 订阅
WebRtcTalk::sendRtp()
    ↓ DTLS 加密
对端浏览器/设备（播放）

【上行】
对端浏览器/设备（采集）
    ↓ DTLS 解密
onRecvRtp() → _demuxer → AudioFrame
    ↓
注入本地 MediaSource（可选）
```

---

## 10. 模块间关系总览

```
                ┌─────────────────────────────────────────────────────┐
                │              信令子系统                              │
                │                                                     │
  Server 侧     │  WebRtcSignalingSession (WebSocket Server Session)  │
                │       ↓ 消息协议: WebRtcSignalingMsg                │
  Client 侧     │  WebRtcSignalingPeer   (WebSocket Client)           │
                └───────────────────┬─────────────────────────────────┘
                                    │ SDP / Candidate 交换
                ┌───────────────────▼─────────────────────────────────┐
                │              代理子系统                              │
                │                                                     │
                │  WebRtcClient (基类，封装协商流程)                   │
                │    ├── WebRtcProxyPlayer  (PlayerBase 实现)         │
                │    │      └── WebRtcProxyPlayerImp                  │
                │    ├── WebRtcProxyPusher  (PusherBase 实现)         │
                │    └── WebRtcTalk         (双工对讲)                │
                └───────────────────┬─────────────────────────────────┘
                                    │ ICE + DTLS
                ┌───────────────────▼─────────────────────────────────┐
                │  IceSession (ICE 会话 + HTTP/TCP 封包解析)          │
                │  IceSessionManager (全局会话路由表)                  │
                └─────────────────────────────────────────────────────┘
```

---

## 11. 设计亮点

1. **双模信令支持**：通过 `WebRTCUrl` 解析自动切换 WHEP/WHIP（标准 HTTP REST）和自定义 WebSocket 信令，兼容更多客户端生态。
2. **接口统一**：`WebRtcProxyPlayer` 和 `WebRtcProxyPusher` 分别实现 `PlayerBase`/`PusherBase`，上层业务（如代理服务器）可以像使用 RTSP 播放器一样使用 WebRTC 拉流。
3. **超时保障**：`WebRtcSignalingPeer` 内置 `_response_list` + `_expire_timer` 保证每个请求在 TTL 内必须得到应答，否则自动触发错误回调，防止死等。
4. **多线程路由**：`IceSession::queryPoller` 使实现了同一 ICE 会话的所有包在同一 I/O 线程内处理，避免跨线程竞争。
5. **对讲复用**：`WebRtcTalk` 同时持有 `_reader`（下行订阅）+ `_demuxer`（上行解析）+ `_sender`（下行打包），用最少的对象完成双工对讲逻辑。

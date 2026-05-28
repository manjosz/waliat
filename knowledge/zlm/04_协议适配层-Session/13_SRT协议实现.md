---
tags: ['zlm', 'media', 'streaming', 'server', 'protocol']
---

# 13. SRT 协议实现详解

## 13.1 模块概述

SRT（Secure Reliable Transport）是由 Haivision 开发的开源传输协议，专为低延迟视频流传输设计。ZLMediaKit 通过集成 `srt` 子模块提供 SRT 协议支持，包含 5+ 个核心类。

### SRT 协议特点
- **低延迟**: 支持 20-120ms 的可配置延迟
- **安全可靠**: 基于 AES-128/256 加密
- **抗丢包**: 前向纠错（FEC）和 ARQ 重传机制
- **防火墙穿透**: 支持 NAT 穿越
- **带宽自适应**: 实时调整传输速率

---

## 13.2 核心类详解

### 13.2.1 SrtTransport - SRT 传输层基类

**文件**: `srt/SrtTransport.hpp`

```cpp
class SrtTransport : public toolkit::Session {
public:
    using Ptr = std::shared_ptr<SrtTransport>;
    
    SrtTransport(const toolkit::Socket::Ptr& sock);
    virtual ~SrtTransport();
    
    // 处理输入数据
    void onRecv(const toolkit::Buffer::Ptr& buf) override;
    
    // 发送数据
    void send(const void* data, size_t len);
    void send(const toolkit::Buffer::Ptr& buf);
    
    // 设置事件回调
    void setOnData(std::function<void(const char*, size_t)> cb);
    void setOnError(std::function<void(const toolkit::SockException&)> cb);
    
    // 获取统计信息
    SrtStatistics getStatistics() const;
    
protected:
    // SRT 握手处理
    virtual void handleHandshake(const SrtHandshakePacket& pkt);
    virtual void handleShutdown(const SrtShutdownPacket& pkt);
    
    // 数据包处理
    virtual void handleDataPacket(const SrtDataPacket& pkt);
    virtual void handleControlPacket(const SrtControlPacket& pkt);
    
    // 定时任务
    void onTimer();
    
private:
    // SRT 状态机
    enum class SrtState {
        INIT,           // 初始状态
        HANDSHAKE,      // 握手阶段
        ESTABLISHED,    // 连接建立
        SHUTDOWN        // 关闭中
    };
    
    SrtState _state = SrtState::INIT;
    
    // 拥塞控制
    SrtCongestionControl::Ptr _cc;
    
    // 重传缓冲区
    SrtRetransmitBuffer::Ptr _rtx_buf;
    
    // 接收缓冲区
    SrtReceiveBuffer::Ptr _recv_buf;
};
```

**关键设计**:
- 继承 `Session` 统一网络事件处理
- 状态机管理连接生命周期
- 模块化设计：拥塞控制、重传、接收缓冲区独立

---

### 13.2.2 SrtTransportImp - SRT 传输实现

**文件**: `srt/SrtTransportImp.hpp`

```cpp
class SrtTransportImp : public SrtTransport {
public:
    using Ptr = std::shared_ptr<SrtTransportImp>;
    
    SrtTransportImp(const toolkit::Socket::Ptr& sock);
    
    // 设置流 ID（用于标识不同的媒体流）
    void setStreamId(const std::string& stream_id);
    std::string getStreamId() const;
    
    // 关联媒体源
    void setMediaSource(const MediaSource::Ptr& src);
    MediaSource::Ptr getMediaSource() const;
    
    // 设置播放器
    void setPlayer(const SrtPlayer::Ptr& player);
    
protected:
    // 处理 TS 数据包
    void onTSPacket(const char* data, size_t len);
    
    // 媒体源回调
    void onMediaFrame(const Frame::Ptr& frame);
    
private:
    std::string _stream_id;
    MediaSource::Ptr _media_src;
    SrtPlayer::Ptr _player;
    
    // TS 解复用器
    TSDecoder::Ptr _ts_decoder;
};
```

---

### 13.2.3 SrtSession - SRT 会话管理

**文件**: `srt/SrtSession.hpp`

```cpp
class SrtSession : public toolkit::Session {
public:
    SrtSession(const toolkit::Socket::Ptr& sock);
    ~SrtSession() override;
    
    // 接收数据入口
    void onRecv(const toolkit::Buffer::Ptr& buf) override;
    void onError(const toolkit::SockException& err) override;
    void onManager() override;
    
    // 创建 SRT 传输实例
    static SrtTransport::Ptr createTransport(
        const toolkit::Socket::Ptr& sock,
        const std::string& stream_id
    );
    
private:
    SrtTransport::Ptr _transport;
    
    // 握手包解析
    bool parseHandshake(const char* data, size_t len, 
                        SrtHandshakePacket& pkt);
    
    // 流 ID 提取
    std::string extractStreamId(const SrtHandshakePacket& pkt);
};
```

**会话建立流程**:
```
1. 接收 UDP 数据
        ↓
2. 解析 SRT 握手包（INDUCTION/CONCLUSION）
        ↓
3. 提取 stream_id（如 "#!::r=live/test"）
        ↓
4. 根据 stream_id 查找或创建 MediaSource
        ↓
5. 创建 SrtTransportImp 实例
        ↓
6. 进入数据传输阶段
```

---

### 13.2.4 SrtPlayer - SRT 播放器

**文件**: `srt/SrtPlayer.hpp`

```cpp
class SrtPlayer : public std::enable_shared_from_this<SrtPlayer> {
public:
    using Ptr = std::shared_ptr<SrtPlayer>;
    
    // 创建播放器
    static Ptr create(const toolkit::Socket::Ptr& sock);
    
    // 开始播放
    void play(const std::string& stream_id);
    
    // 停止播放
    void stop();
    
    // 暂停/恢复
    void pause();
    void resume();
    
    // 设置播放速度
    void setSpeed(float speed);
    
    // 定位（支持时移）
    void seek(uint64_t timestamp);
    
    // 获取播放状态
    PlayState getState() const;
    
private:
    // 发送 TS 包
    void sendTSPackets();
    
    // 读取媒体帧
    void readFrame();
    
    // 速率控制
    void adjustSendRate();
    
    toolkit::Socket::Ptr _sock;
    MediaSource::Ptr _src;
    
    // 发送队列
    std::queue<TSPacket> _send_queue;
    
    // 播放状态
    PlayState _state = PlayState::STOPPED;
    float _speed = 1.0;
    bool _paused = false;
};
```

---

### 13.2.5 SrtCaller - SRT 主动连接

**文件**: `srt/SrtCaller.hpp`

```cpp
class SrtCaller : public std::enable_shared_from_this<SrtCaller> {
public:
    using Ptr = std::shared_ptr<SrtCaller>;
    
    // 创建并连接
    static Ptr create();
    
    // 连接到 SRT 服务器
    void connect(const std::string& url, uint16_t port);
    
    // 发送数据
    void sendMedia(const Frame::Ptr& frame);
    
    // 设置接收回调
    void setOnData(std::function<void(const char*, size_t)> cb);
    
    // 断开连接
    void disconnect();
    
private:
    // 握手流程
    void sendInduction();
    void sendConclusion();
    void handleHandshakeResponse(const SrtHandshakePacket& pkt);
    
    // 保活
    void sendKeepAlive();
    
    toolkit::Socket::Ptr _sock;
    SrtTransport::Ptr _transport;
    
    // 连接状态
    bool _connected = false;
    uint32_t _init_seq = 0;
};
```

---

## 13.3 SRT 协议详解

### 13.3.1 数据包格式

```
SRT 数据包头部 (16 bytes):
  0                   1                   2                   3
  0 1 2 3 4 5 6 7 8 9 0 1 2 3 4 5 6 7 8 9 0 1 2 3 4 5 6 7 8 9 0 1
 +-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+
 |F|        Sequence Number (31 bits)                            |
 +-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+
 |P P|O|K K|R|                   Timestamp (27 bits)             |
 +-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+
 |                  Destination Socket ID (32 bits)              |
 +-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+
 |                                                               |
 +                      Payload (variable)                       +
 |                                                               |

控制包格式 (16 bytes 头部 + 控制信息):
  0                   1                   2                   3
  0 1 2 3 4 5 6 7 8 9 0 1 2 3 4 5 6 7 8 9 0 1 2 3 4 5 6 7 8 9 0 1
 +-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+
 |1|         Control Type (15 bits)      |       Subtype         |
 +-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+
 |                     Timestamp (32 bits)                       |
 +-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+
 |                  Destination Socket ID (32 bits)              |
 +-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+
 |                                                               |
 +                  Control Information (variable)               +
 |                                                               |
```

### 13.3.2 握手流程

```
INDUCTION 阶段:
  Caller                          Listener
    | ---- INDUCTION (HSV=4) ---->  |
    | <--- INDUCTION (COOKIE) ----  |
    
CONCLUSION 阶段:
    | ---- CONCLUSION (HSREQ) --->  |
    | <--- CONCLUSION (HSRSP) ----  |
    |                               |
    | ===== 连接建立成功 ======     |

握手包关键字段:
- Version: SRT 版本号
- Encryption: 加密类型（0=无，2=AES-128，3=AES-256）
- Extension Flags: 扩展功能标志
- Initial Sequence Number: 初始序列号
- MTU: 最大传输单元
- Flow Window: 流窗口大小
- Handshake Type: INDUCTION(1), CONCLUSION(-1)
- SRT Socket ID: 目标 Socket ID
- SYN Cookie: 防 SYN Flood 攻击
```

### 13.3.3 拥塞控制

**文件**: `srt/SrtCongestionControl.hpp`

```cpp
class SrtCongestionControl {
public:
    // 更新发送速率
    void updateSendRate(uint64_t sent_bytes, uint64_t interval_us);
    
    // 处理 ACK
    void onACK(uint32_t ack_seq, uint32_t rtt);
    
    // 处理 NAK（丢包通知）
    void onNAK(const std::vector<uint32_t>& lost_seqs);
    
    // 获取当前发送速率
    uint32_t getSendRate() const;
    
    // 获取拥塞窗口大小
    uint32_t getCwnd() const;
    
private:
    // Live 模式（固定带宽）
    void liveMode();
    
    // File 模式（最大化吞吐量）
    void fileMode();
    
    // 带宽估计
    void estimateBandwidth();
    
    // 速率调整
    void adjustRate();
    
    // 状态
    uint32_t _send_rate = 0;      // 发送速率 (bytes/s)
    uint32_t _cwnd = 8192;        // 拥塞窗口
    uint32_t _flight_size = 0;    // 在途数据量
    
    // 统计
    uint32_t _rtt = 100;          // 往返时间 (ms)
    uint32_t _rtt_var = 50;       // RTT 方差
    float _loss_rate = 0.0;       // 丢包率
};
```

**Live 模式算法**:
```cpp
void SrtCongestionControl::liveMode() {
    // Live 模式使用固定输入速率
    // 不主动降速，依赖 FEC 和重传抗丢包
    
    // 仅在高丢包时轻微调整
    if (_loss_rate > 0.05) {  // 丢包率 > 5%
        // 增加延迟容忍度
        _latency_tolerance *= 1.1;
    }
    
    // 保持发送速率 = 编码器输出速率
    _send_rate = _input_rate;
}
```

**File 模式算法**:
```cpp
void SrtCongestionControl::fileMode() {
    // 基于丢包的 TCP-friendly 算法
    
    // 1. 估计带宽
    estimateBandwidth();
    
    // 2. 根据丢包率调整
    if (_loss_rate < 0.01) {
        // 低丢包：增加窗口
        _cwnd = std::min(_cwnd * 2, _max_cwnd);
    } else if (_loss_rate < 0.05) {
        // 中等丢包：线性增加
        _cwnd += _mss;
    } else {
        // 高丢包：乘性减少
        _cwnd = std::max(_cwnd / 2, _min_cwnd);
    }
    
    // 3. 计算发送速率
    _send_rate = (_cwnd * _mss * 1000000) / _rtt;
}
```

---

### 13.3.4 重传机制

**文件**: `srt/SrtRetransmitBuffer.hpp`

```cpp
class SrtRetransmitBuffer {
public:
    // 添加发送的包
    void addPacket(uint32_t seq, const char* data, size_t len);
    
    // 处理 ACK，移除已确认的包
    void onACK(uint32_t ack_seq);
    
    // 处理 NAK，触发重传
    void onNAK(const std::vector<uint32_t>& lost_seqs);
    
    // 定时检查超时重传
    void checkTimeout();
    
    // 获取待重传的包
    std::vector<PacketInfo> getRetransmitPackets();
    
private:
    // 缓冲区（环形）
    struct PacketInfo {
        uint32_t seq;
        std::string data;
        uint64_t send_time;
        int retry_count;
    };
    
    std::map<uint32_t, PacketInfo> _buffer;
    size_t _max_size = 10000;
    
    // 重传超时
    uint32_t _rto = 100;  // 初始 RTO (ms)
    int _max_retry = 3;   // 最大重试次数
};
```

**重传策略**:
```
1. 选择性重传 (NAK-based):
   - 接收方检测到丢包，发送 NAK
   - 发送方收到 NAK，立即重传
   - 适用于 Live 模式

2. 超时重传 (RTO-based):
   - 每个包设置重传定时器
   - 超时未收到 ACK，触发重传
   - RTO = RTT + 4 * RTT_VAR

3. 快速重传:
   - 收到 3 个重复 ACK，立即重传
   - 不等待 RTO 超时
```

---

### 13.3.5 前向纠错 (FEC)

```cpp
class SrtFEC {
public:
    // 配置 FEC 参数
    void configure(uint8_t cols, uint8_t rows);
    
    // 编码：生成冗余包
    std::vector<Packet> encode(const std::vector<Packet>& data_pkts);
    
    // 解码：恢复丢失的包
    std::vector<Packet> decode(const std::vector<Packet>& received);
    
private:
    // 矩阵参数
    uint8_t _cols = 1;  // 列数（水平 FEC）
    uint8_t _rows = 1;  // 行数（垂直 FEC）
    
    // XOR 编码
    Packet xorPackets(const std::vector<Packet>& pkts);
};
```

**FEC 矩阵示例**:
```
水平 FEC (cols=4, rows=1):
  D1  D2  D3  D4  |  H1=XOR(D1,D2,D3,D4)
  
垂直 FEC (cols=1, rows=4):
  D1
  D2
  D3
  D4
  ---
  V1=XOR(D1,D2,D3,D4)

网格 FEC (cols=4, rows=4):
  D1  D2  D3  D4  | H1
  D5  D6  D7  D8  | H2
  D9  D10 D11 D12 | H3
  D13 D14 D15 D16 | H4
  --- --- --- ---
  V1  V2  V3  V4
  
可恢复任意 1 个丢包（水平或垂直校验）
可恢复特定组合的多个丢包
```

---

## 13.4 类关系图

```
SrtTransport (SRT 传输基类)
    ↑
SrtTransportImp (SRT 传输实现)
    ↓
SrtSession (会话管理) ←→ SrtPlayer (播放器)
    ↓
SrtCaller (主动连接)

SrtCongestionControl (拥塞控制)
SrtRetransmitBuffer (重传缓冲区)
SrtReceiveBuffer (接收缓冲区)
SrtFEC (前向纠错)
```

---

## 13.5 关键流程

### 13.5.1 SRT 推流流程

```
1. 编码器输出 H264/AAC
        ↓
2. 封装为 TS 包 (MPEG-TS)
        ↓
3. SrtCaller 建立连接
   - INDUCTION 握手
   - CONCLUSION 握手
        ↓
4. SRT 传输层处理
   - 序列号管理
   - 时间戳添加
   - 可选：FEC 编码
        ↓
5. 拥塞控制
   - 速率调整
   - 窗口管理
        ↓
6. UDP 发送
        ↓
7. 接收 ACK/NAK
   - 移除已确认包
   - 触发重传
```

### 13.5.2 SRT 拉流流程

```
1. 监听 UDP 端口
        ↓
2. 接收握手请求
        ↓
3. 解析 stream_id
   例: "#!::r=live/test,m=publish"
        ↓
4. 查找 MediaSource
        ↓
5. 建立 SrtTransportImp
        ↓
6. 读取媒体帧
        ↓
7. 封装为 TS 包
        ↓
8. SRT 协议封装
        ↓
9. 发送并等待 ACK
        ↓
10. 丢包检测 → 发送 NAK
```

---

## 13.6 配置参数

```ini
[srt]
# SRT 服务器端口
port=9000

# 超时时间（秒）
timeout_sec=30

# 延迟（毫秒）
latency_ms=120

# 丢包容忍度
lossmaxttl=25

# 接收缓冲区大小
recv_buf_size=8192

# 发送缓冲区大小
send_buf_size=8192

# 最大带宽 (0=无限, -1=输入速率)
max_bw=0

# 最小带宽
min_bw=0

# 流 ID 解析模式
streamid_mode=1

# 是否启用 FEC
fec_enable=0
fec_cols=1
fec_rows=1

# 加密设置
passphrase=
pbkeylen=16  # 16=AES-128, 32=AES-256
```

---

## 13.7 性能优化

| 优化点 | 实现方式 | 效果 |
|--------|---------|------|
| 批量发送 | sendmmsg | 减少系统调用 |
| 零拷贝 | Buffer 引用计数 | 减少内存拷贝 |
| 环形缓冲区 | 预分配内存 | 避免动态分配 |
| 自适应 FEC | 根据丢包率调整 | 平衡延迟和可靠性 |
| 快速重传 | NAK 触发 | 降低重传延迟 |

---

## 13.8 调试技巧

```cpp
// 1. 启用 SRT 日志
srt_setloglevel(LOG_DEBUG);
srt_setloghandler(nullptr, [](void* opaque, int level, const char* file, 
                              int line, const char* area, const char* msg) {
    DebugL << "[SRT] " << msg;
});

// 2. 打印统计信息
void dumpSrtStats(const SrtStatistics& stats) {
    InfoL << "SRT Stats:"
          << "\n  Bytes sent: " << stats.byteSent
          << "\n  Bytes received: " << stats.byteRecv
          << "\n  Packets sent: " << stats.pktSent
          << "\n  Packets received: " << stats.pktRecv
          << "\n  Packets lost: " << stats.pktLoss
          << "\n  Retransmits: " << stats.pktRetrans
          << "\n  RTT: " << stats.msRTT << " ms"
          << "\n  Bandwidth: " << stats.mbpsBandwidth << " Mbps"
          << "\n  Send rate: " << stats.mbpsSendRate << " Mbps"
          << "\n  Receive rate: " << stats.mbpsRecvRate << " Mbps";
}

// 3. Wireshark 分析
// 过滤条件: srt
// 可查看握手包、数据包、ACK/NAK 等
```

---

## 13.9 与 FFmpeg 集成

```bash
# SRT 推流
ffmpeg -re -i input.mp4 -c copy -f mpegts 'srt://127.0.0.1:9000?streamid=#!::r=live/test,m=publish'

# SRT 拉流
ffplay 'srt://127.0.0.1:9000?streamid=#!::r=live/test,m=request'

# 带参数
ffmpeg -re -i input.mp4 -c copy -f mpegts \
  'srt://127.0.0.1:9000?streamid=#!::r=live/test,m=publish&latency=200&pkt_size=1316'
```

---

## 13.10 相关文档

- [12. RTP与GB28181协议](./12_RTP与GB28181协议.md) - 其他传输协议
- [09. RTMP协议实现](./09_RTMP协议实现.md) - 对比 RTMP 协议
- [10. RTSP协议实现](./10_RTSP协议实现.md) - 对比 RTSP 协议
- [11. HTTP协议与流媒体](./11_HTTP协议与流媒体.md) - HLS/DASH 协议

---

*最后更新: 2026-04-22*
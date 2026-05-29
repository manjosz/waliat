---
name: rtmp-客户端-推流模式
description: Auto-generated description for RTMP-客户端-推流模式.md
license: Apache-2.0
compatibility: waliat-codex
metadata:
  version: 1.0
  author: waliat-codex Auto-Fixer
---

# RTMP-客户端-详细架构设计

## 1. 文档概述
本文档详细阐述RTMP协议在客户端的架构设计方案，包括推流和拉流两种模式下的实现架构。

## 2. 客户端架构设计 (Client Architecture)
一个健壮的 RTMP 客户端应包含以下核心模块：

1.  **Network Layer**: 管理 TCP Socket 连接，处理 RTMPS 的 SSL 握手。
2.  **Protocol Layer (Chunk Muxer)**:
    *   **Chunker**: 将 Message 切分为 Chunk (默认 128 字节)。
    *   **De-Chunker**: 将接收到的 Chunk 组装回 Message。
3.  **Message Layer (AMF Codec)**:
    *   解析/序列化控制命令 (`connect`, `createStream`, `publish`)。
    *   处理 `onStatus` 回调。
4.  **Media Layer (FLV Tag)**:
    *   **Muxer**: 将 H.264 NALU / AAC Frame 封装为 FLV Tags。
    *   **Timestamp Manager**: 确保 DTS/PTS 单调递增。

## 3. 客户端交互流程详解

### 3.1 完整推流生命周期
```mermaid
sequenceDiagram
    participant App as Application
    participant SDK as RTMP SDK
    participant Server as RTMP Server
    
    Note over App, Server: Phase 1: Handshake (握手)
    App->>SDK: Connect(url)
    SDK->>Server: TCP Connect
    SDK->>Server: C0 + C1 (Version + Time + Random)
    Server-->>SDK: S0 + S1 + S2
    SDK->>Server: C2
    
    Note over App, Server: Phase 2: Application Connect (建立应用连接)
    SDK->>Server: Command: connect("live")
    Server-->>SDK: WindowAckSize / SetPeerBandwidth
    Server-->>SDK: Command: _result (NetConnection.Connect.Success)
    
    Note over App, Server: Phase 3: Create Stream (建立流通道)
    SDK->>Server: Command: createStream
    Server-->>SDK: Command: _result (Stream ID = 1)
    
    Note over App, Server: Phase 4: Publish (开始推流)
    SDK->>Server: Command: publish("stream_key", "live")
    Server-->>SDK: Command: onStatus (NetStream.Publish.Start)
    
    Note over App, Server: Phase 5: Media Transmission (媒体传输)
    App->>SDK: SendMetadata (Width, Height, Codec...)
    SDK->>Server: Data Message (@setDataFrame)
    
    loop Streaming
        App->>SDK: SendVideoFrame (H.264)
        SDK->>Server: Video Message (Type 9)
        App->>SDK: SendAudioFrame (AAC)
        SDK->>Server: Audio Message (Type 8)
    end
    
    Note over App, Server: Phase 6: Teardown (断开)
    App->>SDK: Close()
    SDK->>Server: Command: deleteStream
    SDK->>Server: TCP Close
```

### 3.2 拉流播放流程
客户端拉流播放的流程与推流类似，但命令和数据流向相反：
1. `connect` -> `createStream` -> `play`
2. 服务器向客户端推送音视频数据

## 4. 客户端关键技术要点

### 4.1 技术栈选型建议
| 库名 | 专注度 | 推荐指数 | 优点 | 缺点 | 适用场景 |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **srs-librtmp** | RTMP | ★★★★★ | SRS 官方出品，API 设计现代化，稳定可靠。 | 仅客户端功能 | 推拉流客户端开发 |
| **librtmp (rtmpdump)** | RTMP | ★★★☆☆ | 鼻祖级库，广泛使用。 | 代码古老，维护停滞，API 晦涩。 | 维护旧项目 |
| **FFmpeg (libavformat)** | 全能 | ★★★★★ | 兼容性之王，支持 Enhanced RTMP。 | 库体积大，依赖多。 | 全能播放器/转码器 |

### 4.2 性能优化策略
- **Chunk Size 优化**：默认 128 字节效率极低。握手后立即发送 `SetChunkSize` (如 4096 或 60000)，减少 CPU 拆包开销。
- **TCP_NODELAY**：设置 Socket 选项禁用 Nagle 算法，降低实时流延迟。
- **丢帧策略**：当发送缓冲区满时，优先丢弃 P 帧，保留 I 帧和音频帧。

### 4.3 常见错误与排查指南
- **握手失败 (Handshake Failed)**：检查 C0 版本号是否为 3，以及 C1 时间戳校验。
- **NetConnection.Connect.Rejected**：检查 URL 中的 App 字段，确认推流鉴权参数。
- **视频卡顿/花屏**：确保 DTS/PTS 单调递增，检查带宽是否充足。

## 5. 安全加固措施
- **防盗链**：使用 RTMPS + Token 鉴权，防止推流地址被盗用。
- **SSL 证书验证**：在 RTMPS 模式下验证服务器证书的有效性。

## 6. 接口设计规范
客户端应提供如下核心接口：
- `connect(url)`: 连接到RTMP服务器
- `publish(streamName)`: 开始推流
- `play(streamName)`: 开始拉流
- `sendVideoFrame(frame)`: 发送视频帧
- `sendAudioFrame(frame)`: 发送音频帧
- `disconnect()`: 断开连接
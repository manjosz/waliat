---
tags: ['srs', 'streaming', 'server', 'protocol']
---

# SRS RTSP协议实现

> **版本**: v1.0  
> **更新日期**: 2026-04-20  
> **适用版本**: SRS 最新版  
> **相关源码**: src/protocol/srs_protocol_rtsp.cpp, src/app/srs_app_rtsp.cpp

---

## 1. RTSP 协议简介

### 1.1 什么是 RTSP

**RTSP** (Real-Time Streaming Protocol) 是用于控制流媒体服务器的协议。

**特点**:
- 类似 HTTP 的文本协议
- 用于"控制" (播放/暂停/快进)
- 不负责传输媒体数据
- 媒体数据使用 RTP/RTCP 传输

### 1.2 RTSP 角色

| 角色 | 说明 |
|------|------|
| 客户端 | 播放器或推流端 |
| 服务器 | 流媒体服务器 (SRS) |

---

## 2. RTSP 协议层次

```
┌─────────────────────────────────────┐
│ RTSP (控制)                         │
├─────────────────────────────────────┤
│ RTP (媒体数据) / RTCP (控制信息)    │
├─────────────────────────────────────┤
│ UDP 或 TCP                         │
└─────────────────────────────────────┘
```

---

## 3. RTSP 标准方法

### 3.1 方法列表

| 方法 | 说明 |
|------|------|
| OPTIONS | 查询服务器支持的方法 |
| DESCRIBE | 获取会话描述 (SDP) |
| SETUP | 设置传输参数 |
| PLAY | 开始播放 |
| PAUSE | 暂停 |
| TEARDOWN | 结束会话 |
| ANNOUNCE | 推流时发送 SDP |
| RECORD | 开始推流 |

### 3.2 OPTIONS

```http
OPTIONS rtsp://server:554/live/livestream RTSP/1.0
CSeq: 1

RTSP/1.0 200 OK
CSeq: 1
Public: OPTIONS, DESCRIBE, SETUP, PLAY, PAUSE, TEARDOWN
```

### 3.3 DESCRIBE

```http
DESCRIBE rtsp://server:554/live/livestream RTSP/1.0
CSeq: 2
Accept: application/sdp

RTSP/1.0 200 OK
CSeq: 2
Content-Type: application/sdp

v=0
o=- 0 0 IN IP4 127.0.0.1
s=SRS
t=0 0
m=video 0 RTP/AVP 96
a=rtpmap:96 H264/90000
...
m=audio 0 RTP/AVP 97
a=rtpmap:97 mpeg4-generic/44100/2
...
```

### 3.4 SETUP

```http
SETUP rtsp://server:554/live/livestream/track1 RTSP/1.0
CSeq: 3
Transport: RTP/AVP/TCP;unicast;interleaved=0-1

RTSP/1.0 200 OK
CSeq: 3
Session: 12345678
Transport: RTP/AVP/TCP;unicast;interleaved=0-1
```

**Transport 选项**:
- `RTP/AVP/UDP`: UDP 传输
- `RTP/AVP/TCP`: TCP 传输 (interleaved)

### 3.5 PLAY

```http
PLAY rtsp://server:554/live/livestream RTSP/1.0
CSeq: 4
Session: 12345678

RTSP/1.0 200 OK
CSeq: 4
Session: 12345678
Range: npt=0.000-
```

### 3.6 TEARDOWN

```http
TEARDOWN rtsp://server:554/live/livestream RTSP/1.0
CSeq: 5
Session: 12345678

RTSP/1.0 200 OK
CSeq: 5
```

---

## 4. RTP 协议

### 4.1 RTP 头格式

```
 0                   1                   2                   3
 0 1 2 3 4 5 6 7 8 9 0 1 2 3 4 5 6 7 8 9 0 1 2 3 4 5 6 7 8 9 0 1
+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+
|V=2|P|X|  CC   |M|     PT      |       sequence number         |
+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+
|                           timestamp                           |
+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+
|           synchronization source (SSRC) identifier            |
+=+=+=+=+=+=+=+=+=+=+=+=+=+=+=+=+=+=+=+=+=+=+=+=+=+=+=+=+=+=+=+=+
|            contributing source (CSRC) identifiers             |
|                             ....                              |
+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+
|                       RTP payload                             |
+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+
```

### 4.2 RTP 传输方式

**UDP**: 简单高效，不可靠
**TCP Interleaved**: 可靠，防火墙友好

### 4.3 TCP Interleaved 格式

```
┌─────────────────────────────────────┐
│ $ (1 byte)                         │
│ Channel (1 byte)                   │
│ Length (2 bytes, network order)    │
├─────────────────────────────────────┤
│ RTP/RTCP Data (Length bytes)       │
└─────────────────────────────────────┘
```

**Channel 分配**:
- 0: 视频 RTP
- 1: 视频 RTCP
- 2: 音频 RTP
- 3: 音频 RTCP

---

## 5. SRS RTSP 实现

### 5.1 核心类

| 类 | 作用 |
|----|------|
| `SrsRtspConn` | RTSP 连接处理 |
| `SrsRtspSource` | RTSP 源管理 |
| `SrsRtp` | RTP 处理 |

### 5.2 RTSP 播放流程

```
客户端连接
  ↓
OPTIONS
  ↓
DESCRIBE → SDP
  ↓
SETUP (video) → 确认
  ↓
SETUP (audio) → 确认
  ↓
PLAY → 开始发送 RTP
  ↓
持续发送 RTP (TCP Interleaved 或 UDP)
  ↓
TEARDOWN
```

### 5.3 RTSP 推流流程

```
客户端连接
  ↓
OPTIONS
  ↓
ANNOUNCE → 发送 SDP
  ↓
SETUP (video)
  ↓
SETUP (audio)
  ↓
RECORD → 开始接收 RTP
  ↓
持续接收 RTP
  ↓
TEARDOWN
```

---

## 6. 知识检查清单

学习完本文档后，您应该能够：

- [ ] 理解 RTSP 协议作用
- [ ] 掌握 RTSP 标准方法
- [ ] 理解 SDP 格式
- [ ] 理解 RTP 协议
- [ ] 理解 TCP Interleaved 模式
- [ ] 画出 RTSP 播放流程
- [ ] 画出 RTSP 推流流程

---

## 7. 下一步

- 如果想理解 HTTP 流媒体 → [11_HTTP协议与流媒体.md](./11_HTTP协议与流媒体.md)
- 如果想理解 WebRTC → [12_WebRTC协议实现.md](./12_WebRTC协议实现.md)
- 如果想理解 GB28181 → [13_GB28181协议实现.md](./13_GB28181协议实现.md)

---

**文档版本**: v1.0  
**更新日期**: 2026-04-20  
**维护者**: SRS 学习文档项目组

---

*祝您学习愉快！🚀

---
tags: ['abl', 'media', 'streaming', 'protocol']
---

## 08 RTMP协议详解

### 1. 概述

RTMP（Real-Time Messaging Protocol）是Adobe公司开发的实时消息传输协议，广泛用于流媒体推送和播放。ABLMediaServer实现了完整的RTMP服务端接收功能，支持H264/H265视频和AAC/G711音频。

### 2. 类定义与继承关系

```cpp
class CNetRtmpServerRecv : public CNetRevcBase
{
public:
    CNetRtmpServerRecv(NETHANDLE hServer, NETHANDLE hClient, char* szIP, 
                        unsigned short nPort, char* szShareMediaURL);
    ~CNetRtmpServerRecv();
    
    // 核心成员
    struct rtmp_server_handler_t handler;
    rtmp_server_t*               rtmp;
    flv_demuxer_t*               flvDemuxer;
    flv_muxer_t*                 flvMuxer;
    boost::shared_ptr<CMediaStreamSource> pMediaSource;
};
```

**继承体系**：`CNetRtmpServerRecv` → `CNetRevcBase`（抽象基类）

### 3. 核心接口实现

#### 3.1 网络数据输入

```cpp
virtual int InputNetData(NETHANDLE nServerHandle, NETHANDLE nClientHandle, 
                        uint8_t* pData, uint32_t nDataLength, void* address);
```

接收来自网络层的RTMP数据，通过`rtmp-server`库进行协议解析。

#### 3.2 数据处理

```cpp
virtual int ProcessNetData();
```

处理解复用后的FLV数据，提取音视频帧。

#### 3.3 媒体推送接口

```cpp
virtual int PushVideo(uint8_t* pVideoData, uint32_t nDataLength, char* szVideoCodec);
virtual int PushAudio(uint8_t* pAudioData, uint32_t nDataLength, char* szAudioCodec, 
                        int nChannels, int SampleRate);
```

将音视频数据推送到`CMediaStreamSource`进行分发。

### 4. 协议处理流程

```
客户端推流 → TCP连接 → RTMP握手 → 建立连接 → 创建流 → 推送数据
    ↓
RTMP数据解析 → FLV解复用 → 音视频帧提取 → MediaStreamSource分发
```

### 5. FLV复用/解复用

#### 5.1 解复用（接收端）

使用`flv-demuxer`解析FLV格式，分离视频和音频帧：

```cpp
flv_demuxer_t* flvDemuxer;  // FLV解复用器
```

#### 5.2 复用（发送端）

使用`flv-muxer`封装FLV格式，用于客户端播放：

```cpp
flv_muxer_t* flvMuxer;  // FLV复用器
```

### 6. 支持的编码格式

| 类型 | 支持编码 |
|------|---------|
| 视频 | H264、H265 |
| 音频 | AAC、G711A、G711U |

### 7. 线程安全机制

```cpp
std::mutex NetRtmpServerLock;  // 互斥锁保护共享数据
```

### 8. 关键设计特点

#### 8.1 优点

- 完整的RTMP协议实现，支持推流和播放
- 统一的协议接口设计，与其他协议类保持一致
- 支持H265编码，满足高清视频需求

#### 8.2 局限性

- 使用第三方库（rtmp-server、flv-muxer等），增加依赖复杂度
- 代码中存在多个调试宏定义，生产环境需要清理

### 9. 代码优化建议

#### 9.1 现代C++改进

**问题**：使用裸指针管理资源

```cpp
// 当前实现
rtmp_server_t* rtmp;

// 优化建议：使用智能指针
std::unique_ptr<rtmp_server_t, rtmp_server_deleter> rtmp;
```

#### 9.2 错误处理增强

**问题**：错误计数机制简单

```cpp
volatile int nWriteErrorCount;  // 错误计数
```

**优化建议**：增加错误类型分类和日志记录

### 10. 对应源码文件

| 文件 | 说明 |
|------|------|
| `NetRtmpServerRecv.h` | RTMP服务端接收类定义 |
| `NetRtmpServerRecv.cpp` | RTMP服务端实现 |
| `rtmp-server.h` | 第三方RTMP协议库 |
| `flv-demuxer.h` | FLV解复用库 |
| `flv-muxer.h` | FLV复用库 |
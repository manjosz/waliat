---
tags: ['abl', 'media', 'streaming']
---

## 13 RTMP客户端拉流详解

### 1. 概述

CNetClientRecvRtmp是ABLMediaServer的RTMP客户端拉流类，用于从外部RTMP服务器拉取流媒体数据并转发到内部媒体源。

### 2. 类定义

```cpp
class CNetClientRecvRtmp : public CNetRevcBase
{
public:
    CNetClientRecvRtmp(NETHANDLE hServer, NETHANDLE hClient, char* szIP, 
                        unsigned short nPort, char* szShareMediaURL);
    ~CNetClientRecvRtmp();
    
    // RTMP客户端相关
    struct rtmp_client_handler_t handler;
    rtmp_client_t* rtmp;
    flv_demuxer_t* flvDemuxer;
    
    // DTS时间戳
    uint32_t nVideoDTS;
    uint32_t nAudioDTS;
    
    // 媒体源
    boost::shared_ptr<CMediaStreamSource> pMediaSource;
};
```

### 3. 核心接口

#### 3.1 URL解析

```cpp
bool GetAppStreamByURL(char* app, char* stream);
```

从RTMP URL中解析app和stream名称。

#### 3.2 数据处理

```cpp
virtual int ProcessNetData();
virtual int PushVideo(uint8_t* pVideoData, uint32_t nDataLength, char* szVideoCodec);
virtual int PushAudio(uint8_t* pAudioData, uint32_t nDataLength, char* szAudioCodec, 
                        int nChannels, int SampleRate);
```

处理RTMP数据并推送到媒体源。

### 4. 拉流流程

```
连接RTMP服务器 → 握手 → 建立连接 → 创建流 → 播放 → 接收数据
    ↓
RTMP数据 → FLV解复用 → 音视频帧提取 → MediaStreamSource → 客户端分发
```

### 5. DTS时间戳处理

```cpp
uint32_t nVideoDTS;  // 视频解码时间戳
uint32_t nAudioDTS;  // 音频解码时间戳
```

用于音视频同步。

### 6. 支持的编码格式

| 类型 | 支持编码 |
|------|---------|
| 视频 | H264、H265 |
| 音频 | AAC、G711A、G711U |

### 7. 对应源码文件

| 文件 | 说明 |
|------|------|
| `NetClientRecvRtmp.h` | RTMP客户端拉流类定义 |
| `NetClientRecvRtmp.cpp` | RTMP客户端实现 |
| `rtmp-client.h` | RTMP客户端协议库 |
| `flv-demuxer.h` | FLV解复用库 |

### 8. 设计评估

#### 8.1 优点

- 完整的RTMP客户端实现
- 支持H265编码
- 统一的接口设计

#### 8.2 改进建议

**问题**：缺少重连机制

**优化建议**：增加断线自动重连功能

**问题**：错误处理简单

**优化建议**：增加详细的错误码和重连策略
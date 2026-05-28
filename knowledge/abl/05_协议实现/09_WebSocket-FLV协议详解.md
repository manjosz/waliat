---
tags: ['abl', 'media', 'streaming', 'protocol']
---

## 12 WebSocket-FLV协议详解

### 1. 概述

WebSocket-FLV是基于WebSocket协议传输FLV流的流媒体协议，适用于浏览器端低延迟直播场景。ABLMediaServer实现了WebSocket-FLV服务端，支持H264/H265视频和AAC/G711音频。

### 2. 类定义

```cpp
class CNetServerWS_FLV : public CNetRevcBase
{
public:
    CNetServerWS_FLV(NETHANDLE hServer, NETHANDLE hClient, char* szIP, 
                    unsigned short nPort, char* szShareMediaURL);
    ~CNetServerWS_FLV();
    
    // WebSocket相关
    unsigned char webSocketHead[64];
    unsigned short wsLength16;
    uint64_t wsLenght64;
    
    // FLV相关
    flv_muxer_t* flvMuxer;  // FLV复用器
    void* flvWrite;
    
    // 线程安全
    std::mutex NetServerWS_FLVLock;
};
```

### 3. 核心接口

#### 3.1 FLV复用

```cpp
void MuxerVideoFlV(char* codeName, unsigned char* pVideo, int nLength);
void MuxerAudioFlV(char* codeName, unsigned char* pAudio, int nLength);
```

将音视频帧复用为FLV格式。

#### 3.2 WebSocket数据发送

```cpp
int WSSendFlvData(unsigned char* pData, int nDataLength);
```

发送FLV数据到客户端。

### 4. WebSocket握手流程

```
HTTP Upgrade请求 → 握手验证 → WebSocket连接建立 → FLV流传输
```

### 5. FLV数据流程

```
音视频帧输入 → FLV复用 → WebSocket封装 → 网络发送
    ↓
H264/H265/AAC → flv-muxer → WebSocket帧 → 浏览器播放
```

### 6. 支持的编码格式

| 类型 | 支持编码 |
|------|---------|
| 视频 | H264、H265 |
| 音频 | AAC、G711A、G711U |

### 7. 缓冲区管理

```cpp
#define MaxHttp_WsFlvNetCacheBufferLength 1024*64  // 64KB缓冲区
unsigned char netDataCache[MaxHttp_WsFlvNetCacheBufferLength];
```

### 8. 对应源码文件

| 文件 | 说明 |
|------|------|
| `NetServerWS_FLV.h` | WebSocket-FLV服务端类定义 |
| `NetServerWS_FLV.cpp` | WebSocket-FLV服务端实现 |
| `flv-proto.h` | FLV协议定义 |
| `flv-muxer.h` | FLV复用库 |

### 9. 设计评估

#### 9.1 优点

- 浏览器原生支持FLV播放（通过flv.js）
- 低延迟，适合实时直播
- 完整的协议实现

#### 9.2 改进建议

**问题**：FLV复用器使用裸指针

```cpp
// 当前实现
flv_muxer_t* flvMuxer;

// 优化建议
std::unique_ptr<flv_muxer_t, flv_muxer_deleter> flvMuxer;
```

**问题**：缺少连接状态管理

**优化建议**：增加状态机管理WebSocket连接生命周期
---
tags: ['abl', 'media', 'streaming', 'protocol']
---

## 11 WebSocket-TS协议详解

### 1. 概述

WebSocket-TS是基于WebSocket协议传输MPEG-TS流的流媒体协议，适用于浏览器端低延迟直播场景。ABLMediaServer实现了WebSocket-TS服务端，支持H264/H265视频和AAC音频的TS打包传输。

### 2. 类定义

```cpp
class CNetServerWS_TS : public CNetRevcBase
{
public:
    CNetServerWS_TS(NETHANDLE hServer, NETHANDLE hClient, char* szIP, 
                    unsigned short nPort, char* szShareMediaURL);
    ~CNetServerWS_TS();
    
    // WebSocket相关
    unsigned char webSocketHead[64];  // WebSocket帧头
    unsigned short wsLength16;        // 短帧长度
    uint64_t wsLenght64;              // 长帧长度
    int nWebSocketCommStatus;         // WebSocket连接状态
    
    // TS打包相关
    void* tsPacketHandle;
    struct mpeg_ts_func_t tshandler;
    
    // 编解码上下文
    struct mpeg4_hevc_t hevc;
    struct mpeg4_avc_t avc;
};
```

### 3. WebSocket握手

#### 3.1 握手协议

客户端发送HTTP请求升级为WebSocket连接：

```
GET /app/stream.ts HTTP/1.1
Host: server.example.com
Upgrade: websocket
Connection: Upgrade
Sec-WebSocket-Key: dGhlIHNhbXBsZSBub25jZQ==
Sec-WebSocket-Protocol: chat
Sec-WebSocket-Version: 13
```

服务端返回握手响应：

```cpp
char szSec_WebSocket_Key[256];
char szWebSocketResponse[512];
char szSec_WebSocket_Protocol[256];
```

#### 3.2 握手处理方法

```cpp
bool Create_WS_FLV_Handle();  // 创建WebSocket句柄
```

### 4. 数据发送

```cpp
int WSSendFlvData(unsigned char* pData, int nDataLength);
```

将TS数据封装为WebSocket帧并发送。

### 5. TS打包流程

```
音视频帧 → TS打包 → WebSocket帧封装 → 网络发送
    ↓
H264/H265 → mpeg-ts封装 → 0x82二进制帧 → 客户端
```

### 6. 缓冲区管理

```cpp
#define MaxHttp_WsFlvNetCacheBufferLength 1024*48  // 48KB缓冲区
unsigned char pSendTsCacheBuffer[MaxHttp_WsFlvNetCacheBufferLength];
```

### 7. 线程安全

```cpp
std::mutex NetServerWS_FLVLock;  // 互斥锁
```

### 8. 对应源码文件

| 文件 | 说明 |
|------|------|
| `NetServerWS_TS.h` | WebSocket-TS服务端类定义 |
| `NetServerWS_TS.cpp` | WebSocket-TS服务端实现 |
| `mpeg-ts.h` | MPEG-TS协议封装库 |

### 9. 设计评估

#### 9.1 优点

- 支持浏览器端实时播放
- 低延迟传输
- 完整的WebSocket握手实现

#### 9.2 改进建议

**问题**：WebSocket帧头处理逻辑复杂

**优化建议**：封装WebSocket帧处理类，简化代码

**问题**：缓冲区大小固定

**优化建议**：使用动态缓冲区
---
tags: ['abl', 'media', 'streaming', 'protocol']
---

## 09 HTTP-TS协议详解

### 1. 概述

HTTP-TS是基于HTTP协议传输MPEG-TS流的流媒体协议，广泛应用于低延迟直播场景。ABLMediaServer实现了HTTP-TS的服务端发送功能，支持H264/H265视频和AAC音频的TS打包传输。

### 2. 类定义

```cpp
class CNetServerHTTP_TS : public CNetRevcBase
{
public:
    CNetServerHTTP_TS(NETHANDLE hServer, NETHANDLE hClient, char* szIP, 
                    unsigned short nPort, char* szShareMediaURL);
    ~CNetServerHTTP_TS();
    
    // TS打包相关
    void* tsPacketHandle;
    struct mpeg_ts_func_t tshandler;
    char s_bufferH264TS[188];  // TS包缓冲区（固定188字节）
    
    // 编解码上下文
    struct mpeg4_hevc_t hevc;
    struct mpeg4_avc_t avc;
    
    // 缓存管理
    unsigned char pSendTsCacheBuffer[Send_TSFile_MaxPacketCount];
    int nSendTsCacheBufferLength;
};
```

### 3. 核心接口

#### 3.1 TS打包函数

```cpp
bool H264H265FrameToTSFile(unsigned char* szVideo, int nLength);
int ts_stream(void* ts, int codecid);
```

将H264/H265帧打包为TS流。

#### 3.2 数据发送

```cpp
bool SendTSBufferData(unsigned char* pTSData, int nLength);
```

发送TS数据包到客户端。

### 4. 协议类型枚举

```cpp
enum HttpTSType
{
    HttpTSType_Unknow = 0,     // 未知
    HttpTSType_Play = 1,       // 播放模式
    HttpTSType_Download = 2,   // 下载模式
};
```

### 5. TS打包流程

```
音视频帧输入 → 编码参数提取(SPS/PPS/VPS) → TS打包 → 缓存 → 网络发送
    ↓
H264/H265 → mpeg4_avc/mpeg4_hevc → mpeg-ts封装 → 188字节TS包
```

### 6. 缓冲区管理

```cpp
#define Send_TSFile_MaxPacketCount 1024*128  // 最大发送缓冲区 128KB
unsigned char pSendTsCacheBuffer[Send_TSFile_MaxPacketCount];
```

### 7. 对应源码文件

| 文件 | 说明 |
|------|------|
| `NetServerHTTP_TS.h` | HTTP-TS服务端类定义 |
| `NetServerHTTP_TS.cpp` | HTTP-TS服务端实现 |
| `mpeg-ts.h` | MPEG-TS协议封装库 |
| `mpeg4-hevc.h` | H265封装工具 |
| `mpeg4-aac.h` | AAC封装工具 |

### 8. 设计评估

#### 8.1 优点

- 支持H264和H265双编码
- 独立的缓冲区管理，避免内存碎片
- 支持播放和下载两种模式

#### 8.2 改进建议

**问题**：缓冲区大小固定，无法动态调整

```cpp
// 当前实现
unsigned char pSendTsCacheBuffer[1024*128];

// 优化建议
std::vector<unsigned char> sendTsCacheBuffer;  // 动态缓冲区
```

**问题**：错误处理简单

**优化建议**：增加详细的错误码和日志记录
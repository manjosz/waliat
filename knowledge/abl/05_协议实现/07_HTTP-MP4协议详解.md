---
tags: ['abl', 'media', 'streaming', 'protocol']
---

## 10 HTTP-MP4协议详解

### 1. 概述

HTTP-MP4是基于HTTP协议传输MP4文件的流媒体协议，支持渐进式下载和流式播放。ABLMediaServer实现了HTTP-MP4服务端，支持fMP4（fragmented MP4）格式的实时流输出。

### 2. 类定义

```cpp
class CNetServerHTTP_MP4 : public CNetRevcBase
{
public:
    CNetServerHTTP_MP4(NETHANDLE hServer, NETHANDLE hClient, char* szIP, 
                        unsigned short nPort, char* szShareMediaURL);
    ~CNetServerHTTP_MP4();
    
    // fMP4相关
    hls_fmp4_t* hlsFMP4;
    unsigned char* pMP4Buffer;
    int nMp4BufferLength;
    
    // 轨道信息
    int track_video;
    int track_aac;
    
    // 编解码上下文
    struct mpeg4_hevc_t hevc;
    struct mpeg4_avc_t avc;
    struct mpeg4_aac_t aacHandle;
};
```

### 3. 核心接口

#### 3.1 fMP4打包

```cpp
bool VideoFrameToFMP4File(unsigned char* szVideoData, int nLength);
```

将视频帧打包为fMP4格式。

#### 3.2 初始化段处理

```cpp
volatile bool hls_init_segmentFlag;  // 初始化段标志
unsigned char pFmp4SPSPPSBuffer[Send_DownloadFile_MaxPacketCount];
```

处理fMP4初始化段（包含SPS/PPS/VPS等编解码参数）。

### 4. MP4协议类型

```cpp
enum HttpMP4Type
{
    HttpMp4Type_Unknow = 0,    // 未知
    HttpMp4Type_Play = 1,      // 播放模式
    HttpMp4Type_Download = 2,  // 下载模式
};
```

### 5. fMP4打包流程

```
音视频帧输入 → fMP4初始化段(SPS/PPS) → fMP4媒体段 → HTTP分块传输
    ↓
H264/H265/AAC → hls-fmp4封装 → moof+mdat结构 → 客户端播放
```

### 6. 关键数据结构

#### 6.1 fMP4初始化段

包含编解码参数（SPS/PPS/VPS），只发送一次。

#### 6.2 fMP4媒体段

包含实际的音视频数据，以moof+mdat结构传输。

### 7. 缓冲区管理

```cpp
#define Send_MP4File_MaxPacketCount 1024*256  // 256KB缓冲区
unsigned char s_packet[1024*256];
```

### 8. 对应源码文件

| 文件 | 说明 |
|------|------|
| `NetServerHTTP_MP4.h` | HTTP-MP4服务端类定义 |
| `NetServerHTTP_MP4.cpp` | HTTP-MP4服务端实现 |
| `hls-fmp4.h` | fMP4封装库 |
| `mov-format.h` | MP4格式定义 |
| `fmp4-writer.h` | fMP4写入工具 |

### 9. 设计评估

#### 9.1 优点

- 支持fMP4实时流，延迟低
- 支持H264和H265编码
- 独立的轨道管理

#### 9.2 改进建议

**问题**：使用裸指针管理缓冲区

```cpp
// 当前实现
unsigned char* pMP4Buffer;

// 优化建议
std::unique_ptr<unsigned char[]> pMP4Buffer;
```

**问题**：缺少流量控制机制

**优化建议**：增加发送速率限制，避免网络拥塞
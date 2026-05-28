---
tags: ['abl', 'media', 'streaming']
---

## 15 ABLMediaServer主程序详解

### 1. 概述

ABLMediaServer.cpp是ABL流媒体服务器的主程序入口，包含全局管理器、连接管理、媒体源管理、线程池配置等核心功能。

### 2. 全局管理器

#### 2.1 服务器句柄

```cpp
NETHANDLE srvhandle_8080, srvhandle_554, srvhandle_1935, srvhandle_6088, 
            srvhandle_8088, srvhandle_8089, srvhandle_9088, srvhandle_9298, 
            srvhandle_10000, srvhandle_1078, srvhandle_8192, srvhandle_3088, srvhandle_4088;
```

各端口用途：
- 554: RTSP
- 1935: RTMP
- 8080: HTTP-FLV
- 8088: HTTP-MP4
- 8089: HTTP-TS
- 9088: WebSocket-FLV
- 9298: WebSocket-TS
- 10000: HLS
- 8192: WebRTC

#### 2.2 连接管理映射

```cpp
typedef boost::shared_ptr<CNetRevcBase> CNetRevcBase_ptr;
typedef boost::unordered_map<NETHANDLE, CNetRevcBase_ptr> CNetRevcBase_ptrMap;
CNetRevcBase_ptrMap xh_ABLNetRevcBaseMap;
std::mutex ABL_CNetRevcBase_ptrMapLock;
```

#### 2.3 媒体源管理映射

```cpp
typedef boost::shared_ptr<CMediaStreamSource> CMediaStreamSource_ptr;
typedef boost::unordered_map<string, CMediaStreamSource_ptr> CMediaStreamSource_ptrMap;
CMediaStreamSource_ptrMap xh_ABLMediaStreamSourceMap;
std::mutex ABL_CMediaStreamSourceMapLock;
```

#### 2.4 录制文件源管理映射

```cpp
typedef boost::shared_ptr<CRecordFileSource> CRecordFileSource_ptr;
typedef boost::unordered_map<string, CRecordFileSource_ptr> CRecordFileSource_ptrMap;
CRecordFileSource_ptrMap xh_ABLRecordFileSourceMap;
std::mutex ABL_CRecordFileSourceMapLock;
```

### 3. 线程池配置

```cpp
CNetBaseThreadPool* NetBaseThreadPool;              // 基础线程池
CNetBaseThreadPool* RecordReplayThreadPool;         // 录像回放线程池
CNetBaseThreadPool* MessageSendThreadPool;          // 消息发送线程池
CNetBaseThreadPool* HttpProcessThreadPool;          // HTTP处理线程池
```

### 4. 全局状态变量

```cpp
volatile bool ABL_bMediaServerRunFlag = true;       // 服务器运行标志
volatile bool ABL_bExitMediaServerRunFlag = false;  // 服务器退出标志
char ABL_MediaSeverRunPath[256] = {0};              // 当前运行路径
char ABL_wwwMediaPath[256] = {0};                   // www媒体路径
char ABL_szLocalIP[128] = {0};                      // 本地IP地址
uint64_t ABL_nBaseCookieNumber = 100;               // Cookie计数
```

### 5. CUDA加速支持

#### 5.1 Windows平台

```cpp
HINSTANCE hCudaDecodeInstance;
ABL_cudaDecode_Init cudaEncode_Init = NULL;
ABL_CreateVideoDecode cudaCreateVideoDecode = NULL;
ABL_CudaVideoDecode cudaVideoDecode = NULL;
ABL_DeleteVideoDecode cudaDeleteVideoDecode = NULL;
```

#### 5.2 Linux平台

```cpp
void* pCudaDecodeHandle = NULL;
void* pCudaEncodeHandle = NULL;
ABL_cudaCodec_Init cudaCodec_Init = NULL;
ABL_cudaCodec_CreateVideoDecode cudaCodec_CreateVideoDecode = NULL;
```

### 6. 核心函数

#### 6.1 媒体源操作

```cpp
CMediaStreamSource_ptr CreateMediaStreamSource(char* szURL, uint64_t nClient, 
                                                MediaSourceType nSourceType, 
                                                uint32_t nDuration, 
                                                H265ConvertH264Struct h265ConvertH264Struct);
CMediaStreamSource_ptr GetMediaStreamSource(char* szURL, bool bNoticeStreamNoFound = false);
bool DeleteMediaStreamSource(char* szURL);
```

#### 6.2 录制文件源操作

```cpp
CRecordFileSource_ptr CreateRecordFileSource(char* app, char* stream);
CRecordFileSource_ptr GetRecordFileSource(char* szShareURL);
bool DeleteRecordFileSource(char* szURL);
```

#### 6.3 客户端连接管理

```cpp
CNetRevcBase_ptr GetNetRevcBaseClient(NETHANDLE CltHandle);
CNetRevcBase_ptr CreateNetRevcBaseClient(int netClientType, NETHANDLE serverHandle, 
                                            NETHANDLE CltHandle, char* szIP, 
                                            unsigned short nPort, char* szShareMediaURL, 
                                            bool bLock = true);
```

### 7. 工具函数

#### 7.1 时间转换

```cpp
uint64_t GetCurrentSecond();                      // 获取当前时间戳（秒）
uint64_t GetCurrentSecondByTime(char* szDateTime); // 日期时间转时间戳
char* GetDateTimeBySeconds(uint64_t nSeconds);    // 时间戳转日期时间
```

#### 7.2 编码转换

```cpp
BOOL GBK2UTF8(char* szGbk, char* szUtf8, int Len);    // Windows平台
int GB2312ToUTF8(char* szSrc, size_t iSrcLen,         // Linux平台
                char* szDst, size_t iDstLen);
```

### 8. 对应源码文件

| 文件 | 说明 |
|------|------|
| `ABLMediaServer.cpp` | 主程序入口和全局管理器 |

### 9. 设计评估

#### 9.1 优点

- 完整的流媒体服务器功能
- 支持多种协议
- 跨平台设计（Windows/Linux）

#### 9.2 改进建议

**问题**：全局变量过多，难以维护

```cpp
// 当前：大量全局变量
NETHANDLE srvhandle_8080, srvhandle_554, ...;
CNetRevcBase_ptrMap xh_ABLNetRevcBaseMap;
CMediaStreamSource_ptrMap xh_ABLMediaStreamSourceMap;
// ...

// 优化建议：封装为单例管理器类
class GlobalManager {
public:
    static GlobalManager& instance();
    CNetRevcBase_ptrMap& getConnectionMap();
    CMediaStreamSource_ptrMap& getMediaSourceMap();
private:
    CNetRevcBase_ptrMap connectionMap;
    CMediaStreamSource_ptrMap mediaSourceMap;
};
```

**问题**：平台相关代码混杂

**优化建议**：使用条件编译分离平台相关代码，或封装平台抽象层

**问题**：缺少配置管理

**优化建议**：使用配置文件统一管理端口、线程数等参数
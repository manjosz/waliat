---
tags: ['abl', 'media', 'streaming', 'protocol']
---

# ABLMediaServer HTTP流媒体协议详解

## 概述

ABLMediaServer实现了多种HTTP流媒体协议，包括HTTP-FLV、HTTP-TS、HTTP-MP4等，支持通过HTTP协议传输实时和录像视频流。

---

## 一、HTTP-FLV服务器

### 1.1 CNetServerHTTP_FLV 类

**文件**: `NetServerHTTP_FLV.h`

```cpp
class CNetServerHTTP_FLV : public CNetRevcBase
{
public:
    CNetServerHTTP_FLV(NETHANDLE hServer, NETHANDLE hClient, char* szIP, 
                      unsigned short nPort, char* szShareMediaURL);
    ~CNetServerHTTP_FLV();

    virtual int InputNetData(...);
    virtual int ProcessNetData();
    virtual int PushVideo(...);
    virtual int PushAudio(...);
    virtual int SendVideo();
    virtual int SendAudio();
    virtual int SendFirstRequst();
    virtual bool RequestM3u8File();

    void MuxerVideoFlV(char* codeName, unsigned char* pVideo, int nLength);
    void MuxerAudioFlV(char* codeName, unsigned char* pAudio, int nLength);
    
    std::mutex NetServerHTTP_FLVLock;
    flv_muxer_t* flvMuxer;
    void* flvWrite;
    volatile uint32_t nWriteRet;
    volatile int nWriteErrorCount;
    CABLSipParse flvParse;
    volatile bool bCheckHttpFlvFlag;
    char httpResponseData[512];
    unsigned char netDataCache[MaxHttp_FlvNetCacheBufferLength];
    int netDataCacheLength;
    char szFlvName[2048];
    volatile bool bFindFlvNameFlag;
    int64_t nPrintTime;
};
```

### 1.2 HTTP-FLV请求处理

```
GET /Live/Camera_00001.flv HTTP/1.1
Host: 192.168.1.100:8080
Accept: */*
Referer: http://192.168.1.100/
```

```cpp
void CNetServerHTTP_FLV::MuxerVideoFlV(char* codeName, unsigned char* pVideo, int nLength)
{
    if (flvMuxer) {
        flv_muxer_write_video(flvMuxer, pVideo, nLength, ptsVideo, 1);
    }
}

void CNetServerHTTP_FLV::MuxerAudioFlV(char* codeName, unsigned char* pAudio, int nLength)
{
    if (flvMuxer) {
        flv_muxer_write_audio(flvMuxer, pAudio, nLength, ptsAudio, 1);
    }
}
```

---

## 二、HTTP-TS服务器

### 2.1 CNetServerHTTP_TS 类

**文件**: `NetServerHTTP_TS.h`

```cpp
class CNetServerHTTP_TS : public CNetRevcBase
{
public:
    CNetServerHTTP_TS(NETHANDLE hServer, NETHANDLE hClient, char* szIP, 
                     unsigned short nPort, char* szShareMediaURL);
    ~CNetServerHTTP_TS();

    virtual int InputNetData(...);
    virtual int ProcessNetData();
    virtual int PushVideo(...);
    virtual int PushAudio(...);
    virtual int SendVideo();
    virtual int SendAudio();
    virtual int SendFirstRequst();
    virtual bool RequestM3u8File();

    unsigned char* pTsFileBuffer;
    int nCurrentTsFileBufferSize;
    char szHttpRequestBuffer[4096];
    char szRequestFileName[4096];
};
```

---

## 三、HTTP-MP4服务器

### 3.1 CNetServerHTTP_MP4 类

**文件**: `NetServerHTTP_MP4.h`

```cpp
class CNetServerHTTP_MP4 : public CNetRevcBase
{
public:
    CNetServerHTTP_MP4(NETHANDLE hServer, NETHANDLE hClient, char* szIP, 
                      unsigned short nPort, char* szShareMediaURL);
    ~CNetServerHTTP_MP4();

    virtual int InputNetData(...);
    virtual int ProcessNetData();
    virtual int PushVideo(...);
    virtual int PushAudio(...);
    virtual int SendVideo();
    virtual int SendAudio();
    virtual int SendFirstRequst();
    virtual bool RequestM3u8File();

    void SendSizeBuffer(int nLength);
    void SendPacketEnd();
    volatile bool bWaitIFrameSuccessFlag;
    volatile bool bAddSendThreadToolFlag;
    unsigned char netDataCache[1024*64];
    int netDataCacheLength;
    char szMP4Name[2048];
    volatile bool bFindMP4NameFlag;
    volatile bool bCheckHttpMP4Flag;
    
    // FMP4打包
    hls_fmp4_t* hlsFMP4;
    int track_video;
    struct mpeg4_aac_t aacHandle;
    int track_aac;
    struct mpeg4_hevc_t hevc;
    struct mpeg4_avc_t avc;
    unsigned char pFmp4SPSPPSBuffer[Send_DownloadFile_MaxPacketCount];
    int nFmp4SPSPPSLength;
    
    // 文件读取
    FILE* fFileMp4;
    int nReadLength;
    int nRecordFileSize;
    HttpMP4Type httpMp4Type;
    CABLSipParse mp4Parse;
};
```

### 3.2 HTTP-MP4点播

```cpp
bool CNetServerHTTP_MP4::VideoFrameToFMP4File(unsigned char* szVideoData, int nLength)
{
    if (!hlsFMP4) {
        hlsFMP4 = hls_fmp4_create();
        track_video = hls_fmp4_add_video(hlsFMP4, 0x01, 90000, 1920, 1080);
        track_aac = hls_fmp4_add_audio(hlsFMP4, 0x02, 48000, 2);
    }
    
    bool bIsKey = CheckVideoIsIFrame("H264", szVideoData, nLength);
    hls_fmp4_write_sample(hlsFMP4, track_video, szVideoData, nLength,
                          videoDts, videoDts, bIsKey);
    return true;
}
```

---

## 四、源码文件清单

| 文件 | 说明 |
|------|------|
| `NetServerHTTP_FLV.h/cpp` | HTTP-FLV服务器 |
| `NetServerHTTP_TS.h/cpp` | HTTP-TS服务器 |
| `NetServerHTTP_MP4.h/cpp` | HTTP-MP4/FMP4服务器 |
| `flv-muxer.h` | FLV打包库 |
| `mpeg-ts.h` | MPEG-TS打包库 |
| `hls-fmp4.h` | FMP4打包库 |

---

## 总结

HTTP流媒体协议实现要点：

1. **HTTP-FLV**: 通过HTTP传输FLV容器格式的音视频
2. **HTTP-TS**: 通过HTTP传输MPEG-TS切片
3. **HTTP-MP4**: 支持MP4点播和FMP4实时流
4. **FLV打包**: 使用flv_muxer进行音视频封装
5. **HTTP请求解析**: 解析URL获取媒体名称和参数

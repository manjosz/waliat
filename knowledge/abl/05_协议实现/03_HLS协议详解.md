---
tags: ['abl', 'media', 'streaming', 'protocol']
---

# ABLMediaServer HLS协议详解

## 概述

HLS（HTTP Live Streaming）是Apple提出的基于HTTP的自适应流媒体传输协议。ABLMediaServer实现了完整的HLS服务器功能，支持TS和FMP4切片格式。

---

## 一、CNetServerHLS 类定义

**文件**: `NetServerHLS.h`

```cpp
class CNetServerHLS : public CNetRevcBase
{
public:
    CNetServerHLS(NETHANDLE hServer, NETHANDLE hClient, char* szIP, 
                 unsigned short nPort, char* szShareMediaURL);
    ~CNetServerHLS();

    virtual int InputNetData(...);
    virtual int ProcessNetData();
    virtual int PushVideo(...);
    virtual int PushAudio(...);
    virtual int SendVideo();
    virtual int SendAudio();
    virtual int SendFirstRequst();
    virtual bool RequestM3u8File();

    int SendLiveHLS();
    int SendRecordHLS();
    
    unsigned char* pTsFileBuffer;
    int nCurrentTsFileBufferSize;
    char szHttpRequestBuffer[4096];
    std::mutex netDataLock;
    char szCookieNumber[64];
    int64_t nTsFileNameOrder;
    CABLSipParse httpParse;
    char szM3u8Content[512 * 1024];
    unsigned char netDataCache[MaxHttp_FlvNetCacheBufferLength + 4];
    int netDataCacheLength;
    char szRequestFileName[4096];
    char szReadFileName[4096];
    volatile bool bFindHLSNameFlag;
};
```

---

## 二、TS切片流程

### 2.1 初始化

```cpp
void CMediaStreamSource::InitHlsResoure()
{
    if (bInitHlsResoureFlag) return;
    
    // 1. 创建TS打包器
    tsPacketHandle = mpeg_ts_create(&tshandler, this);
    
    // 2. 添加音视频流
    int video_stream_id = ts_stream(tsPacketHandle, 0x1B);  // H.264
    int audio_stream_id = ts_stream(tsPacketHandle, 0x0F);  // AAC
    
    // 3. 初始化FMP4
    hlsFMP4 = hls_fmp4_create();
    
    bInitHlsResoureFlag = true;
}
```

### 2.2 TS文件写入

```cpp
bool CMediaStreamSource::H264H265FrameToTSFile(unsigned char* szVideo, int nLength)
{
    if (CheckVideoIsIFrame("H264", szVideo, nLength) && fTSFileWrite) {
        fclose(fTSFileWrite);
        fTSFileWrite = NULL;
        nTsFileCount++;
    }
    
    if (!fTSFileWrite) {
        snprintf(szTsName, sizeof(szTsName), "%s/%s_%lld.ts", szHLSPath, szCreateTSDateTime, nTsFileCount);
        fTSFileWrite = fopen(szTsName, "wb");
    }
    
    mpeg_ts_write_pes(tsPacketHandle, streamsTS[0], szVideo, nLength, ptsVideo);
    return true;
}
```

---

## 三、M3U8播放列表

```cpp
void CMediaStreamSource::SaveTsMp4M3u8File()
{
    memset(szM3u8Buffer, 0, sizeof(szM3u8Buffer));
    snprintf(szM3u8Buffer, sizeof(szM3u8Buffer),
        "#EXTM3U\n#EXT-X-VERSION:3\n#EXT-X-TARGETDURATION:10\n#EXT-X-MEDIA-SEQUENCE:%lld\n",
        nTsCutFileCount);
    
    // 添加TS文件
    while (tsFileNameFifo.GetDataLength() > 0) {
        char szTsFile[256];
        tsFileNameFifo.Read(szTsFile, sizeof(szTsFile));
        strcat(szM3u8Buffer, "#EXTINF:10.0,\n");
        strcat(szM3u8Buffer, szTsFile);
        strcat(szM3u8Buffer, "\n");
    }
    
    strcat(szM3u8Buffer, "#EXT-X-ENDLIST\n");
    
    FILE* fM3u8 = fopen(szM3u8Name, "w");
    if (fM3u8) {
        fwrite(szM3u8Buffer, 1, strlen(szM3u8Buffer), fM3u8);
        fclose(fM3u8);
    }
}
```

---

## 四、源码文件清单

| 文件 | 说明 |
|------|------|
| `NetServerHLS.h/cpp` | HLS服务器 |
| `MediaStreamSource.h/cpp` | 媒体源+HLS切片 |
| `mpeg-ts.h` | MPEG-TS打包 |
| `hls-m3u8.h` | M3U8生成 |
| `hls-fmp4.h` | FMP4切片 |

---

## 总结

HLS实现要点：
1. TS切片：H.264/H.265封装为MPEG-TS
2. M3U8播放列表：动态生成
3. FMP4支持：H.265使用Fragmented MP4
4. HTTP传输：基于HTTP/1.1

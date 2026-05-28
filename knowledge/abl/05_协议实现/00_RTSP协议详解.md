---
tags: ['abl', 'media', 'streaming', 'protocol']
---

# ABLMediaServer RTSP协议详解

## 概述

RTSP（Real Time Streaming Protocol）是一种基于文本的应用层协议，用于控制多媒体流的播放、录制和暂停等操作。ABLMediaServer实现了完整的RTSP服务器功能，支持RTP over TCP/UDP传输。

---

## 一、RTSP服务器类定义

### 1.1 CNetRtspServer 类

**文件**: `NetRtspServer.h` (9.44 KB)

```cpp
class CNetRtspServer : public CNetRevcBase
{
public:
    CNetRtspServer(NETHANDLE hServer, NETHANDLE hClient, char* szIP, 
                   unsigned short nPort, char* szShareMediaURL);
    ~CNetRtspServer();

    virtual int InputNetData(NETHANDLE nServerHandle, NETHANDLE nClientHandle, 
                             uint8_t* pData, uint32_t nDataLength, void* address);
    virtual int ProcessNetData();
    virtual int PushVideo(uint8_t* pVideoData, uint32_t nDataLength, char* szVideoCodec);
    virtual int PushAudio(uint8_t* pVideoData, uint32_t nDataLength, char* szAudioCodec, 
                         int nChannels, int SampleRate);
    virtual int SendVideo();
    virtual int SendAudio();
    virtual int SendFirstRequst();
    virtual bool RequestM3u8File();

    // RTSP命令处理
    void InputRtspData(unsigned char* pRecvData, int nDataLength);
    bool SendPlayMessage();
    bool destroy();
    bool responseUdpSetup();
    bool createTcpRtpDecode();
    bool GetSPSPPSFromDescribeSDP();
    bool GetMediaURLFromRtspSDP();
    bool GetMediaInfoFromRtspSDP();

    // RTP处理
    void ProcessRtpVideoData(unsigned char* pRtpVideo, int nDataLength);
    void ProcessRtpAudioData(unsigned char* pRtpAudio, int nDataLength);
    void SumSendRtpMediaBuffer(unsigned char* pRtpMedia, int nRtpLength);
    
    // RTCP处理
    void SendRtcpReportData(unsigned int nSSRC, int nChan);
    void SendRtcpReportDataRR(unsigned int nSSRC, int nChan);
    void ProcessRtcpData(char* szRtpData, int nDataLength, int nChan);

    // SDP信息
    RtspSDPContentStruct rtspSDPContent;
    char szRtspSDPContent[2048];
    char szRtspAudioSDP[2048];

    // RTP会话
    uint32_t hRtpVideo, hRtpAudio;
    uint32_t nVideoSSRC;
    _rtp_packet_sessionopt optionVideo, optionAudio;
    _rtp_packet_input inputVideo, inputAudio;

    // 缓冲和状态
    unsigned char netDataCache[MaxNetDataCacheBufferLength];
    int netDataCacheLength;
    int nNetStart, nNetEnd;
    std::mutex netDataLock;

    // RTSP解析
    RtspProtect RtspProtectArray[MaxRtspProtectCount];
    int RtspProtectArrayOrder;
    int nRtspPlayCount;
    
    // 媒体源
    boost::shared_ptr<CMediaStreamSource> pMediaSource;
    
    // 统计
    int nRecvRtpPacketCount;
    int nSendRtpFailCount;
    
    volatile uint64_t tRtspProcessStartTime;
};
```

---

## 二、RTSP协议数据结构

### 2.1 RTSP请求结构

```cpp
struct RtspProtect
{
    char szRtspCmdString[512];       // 完整RTSP请求行
    char szRtspCommand[64];          // RTSP命令 (OPTIONS/DESCRIBE/SETUP/PLAY/TEARDOWN)
    char szRtspURL[512];            // RTSP URL
    RtspFieldValue rtspField[MaxRtspValueCount];  // RTSP头部字段
    char szRtspContentSDP[1024];     // SDP内容
    int nRtspSDPLength;              // SDP长度
};

struct RtspFieldValue
{
    char szKey[64];                  // 字段名
    char szValue[384];              // 字段值
};
```

### 2.2 RTSP命令类型

```cpp
enum RtspCommandType
{
    RTSP_OPTIONS = 0,
    RTSP_DESCRIBE = 1,
    RTSP_SETUP = 2,
    RTSP_PLAY = 3,
    RTSP_PAUSE = 4,
    RTSP_TEARDOWN = 5,
    RTSP_GET_PARAMETER = 6,
    RTSP_SET_PARAMETER = 7,
};
```

---

## 三、RTSP交互流程

### 3.1 OPTIONS请求处理

```
客户端 → 服务器:
OPTIONS rtsp://192.168.1.100/Media/Camera_00001 RTSP/1.0
CSeq: 1
User-Agent: LibVLC/3.0.18

服务器 → 客户端:
RTSP/1.0 200 OK
CSeq: 1
Public: OPTIONS, DESCRIBE, SETUP, PLAY, PAUSE, TEARDOWN
```

```cpp
void CNetRtspServer::ProcessOPTIONS(RtspProtect* pProtect)
{
    char szResponse[2048];
    snprintf(szResponse, sizeof(szResponse),
        "RTSP/1.0 200 OK\r\n"
        "CSeq: %s\r\n"
        "Public: OPTIONS, DESCRIBE, SETUP, PLAY, PAUSE, TEARDOWN\r\n"
        "\r\n",
        pProtect->rtspField[0].szValue);  // CSeq
    
    XHNetSDKSend(nClient, (uint8_t*)szResponse, strlen(szResponse));
}
```

### 3.2 DESCRIBE请求处理

```
客户端 → 服务器:
DESCRIBE rtsp://192.168.1.100/Media/Camera_00001 RTSP/1.0
CSeq: 2
Accept: application/sdp
User-Agent: LibVLC/3.0.18

服务器 → 客户端:
RTSP/1.0 200 OK
CSeq: 2
Content-Type: application/sdp
Content-Length: 456

v=0
o=- 0 0 IN IP4 127.0.0.1
s=Media Stream
c=IN IP4 0.0.0.0
t=0 0
m=video 0 RTP/AVP 96
a=rtpmap:96 H264/90000
a=fmtp:96 profile-level-id=42e01f;packetization-mode=1;sprop-parameter-sets=Z00AH9oBQBboBQBboQA=,aM48gA==
m=audio 0 RTP/AVP 8
a=rtpmap:8 PCMA/8000
```

```cpp
void CNetRtspServer::ProcessDESCRIBE(RtspProtect* pProtect)
{
    // 1. 解析URL获取媒体信息
    char szMediaURL[512];
    GetMediaURLFromRtspURL(pProtect->szRtspURL, szMediaURL);
    
    // 2. 获取或创建媒体源
    pMediaSource = WaitGetMediaStreamSource(szMediaURL);
    
    // 3. 生成SDP
    memset(szRtspSDPContent, 0, sizeof(szRtspSDPContent));
    int nSDPLength = GenerateSDP(pMediaSource, szRtspSDPContent);
    
    // 4. 发送响应
    char szResponse[4096];
    snprintf(szResponse, sizeof(szResponse),
        "RTSP/1.0 200 OK\r\n"
        "CSeq: %s\r\n"
        "Content-Type: application/sdp\r\n"
        "Content-Length: %d\r\n"
        "\r\n"
        "%s",
        GetCSeq(pProtect), nSDPLength, szRtspSDPContent);
    
    XHNetSDKSend(nClient, (uint8_t*)szResponse, strlen(szResponse));
}
```

### 3.3 SETUP请求处理

```
客户端 → 服务器:
SETUP rtsp://192.168.1.100/Media/Camera_00001/trackID=0 RTSP/1.0
CSeq: 3
Transport: RTP/AVP/TCP;unicast;interleaved=0-1
User-Agent: LibVLC/3.0.18
Session: ABC123

服务器 → 客户端:
RTSP/1.0 200 OK
CSeq: 3
Transport: RTP/AVP/TCP;unicast;interleaved=0-1
Session: ABC123;timeout=60
```

```cpp
void CNetRtspServer::ProcessSETUP(RtspProtect* pProtect)
{
    // 1. 解析Track ID
    int nTrackID = GetTrackID(pProtect->szRtspURL);
    
    // 2. 创建RTP会话
    if (nTrackID == 0) {  // 视频
        inputVideo.pt = pMediaSource->mediaCodecInfo.nVideoPayloadType;
        inputVideo.ssrc = rand();
        hRtpVideo = rtp_packet_create(&optionVideo, &inputVideo);
    } else {  // 音频
        inputAudio.pt = pMediaSource->mediaCodecInfo.nAudioPayloadType;
        inputAudio.ssrc = rand();
        hRtpAudio = rtp_packet_create(&optionAudio, &inputAudio);
    }
    
    // 3. 发送响应
    char szTransport[512];
    ParseTransport(pProtect, szTransport);
    
    snprintf(szResponse, sizeof(szResponse),
        "RTSP/1.0 200 OK\r\n"
        "CSeq: %s\r\n"
        "Transport: %s\r\n"
        "Session: %s\r\n",
        GetCSeq(pProtect), szTransport, szSession);
    
    XHNetSDKSend(nClient, (uint8_t*)szResponse, strlen(szResponse));
}
```

---

## 四、RTP打包与发送

### 4.1 RTP视频打包

```cpp
void CNetRtspServer::ProcessRtpVideoData(unsigned char* pRtpVideo, int nDataLength)
{
    // 1. 检查是否需要等待I帧
    if (m_bSendMediaWaitForIFrame) {
        if (!CheckVideoIsIFrame(pRtpVideo, nDataLength)) {
            return;  // 非I帧，跳过
        }
        m_bSendMediaWaitForIFrame = false;
    }
    
    // 2. 累积RTP数据
    SumSendRtpMediaBuffer(pRtpVideo, nDataLength);
    
    // 3. 打包并发送
    while (nSendRtpVideoMediaBufferLength > 0) {
        int nRtpLength = rtp_packet_打包(...);
        int nSendRet = XHNetSDKSend(nClient, szSendRtpVideoMediaBuffer, nRtpLength);
        if (nSendRet < 0) {
            nSendRtpFailCount++;
        }
    }
}
```

### 4.2 RTP over TCP (Interleaved)

```cpp
void CNetRtspServer::SumSendRtpMediaBuffer(unsigned char* pRtpMedia, int nRtpLength)
{
    // RTP over TCP格式:
    // [Dollar(1)][Channel(1)][Length(2)][RTP Data]
    
    szSendRtpVideoMediaBuffer[0] = 0x24;  // '$'
    szSendRtpVideoMediaBuffer[1] = 0x00;  // Channel 0 (视频)
    szSendRtpVideoMediaBuffer[2] = (nRtpLength >> 8) & 0xFF;
    szSendRtpVideoMediaBuffer[3] = nRtpLength & 0xFF;
    
    memcpy(szSendRtpVideoMediaBuffer + 4, pRtpMedia, nRtpLength);
    nSendRtpVideoMediaBufferLength = nRtpLength + 4;
}
```

---

## 五、PLAY与流发送

### 5.1 PLAY命令处理

```cpp
bool CNetRtspServer::SendPlayMessage()
{
    nRtspPlayCount++;
    
    // 1. 添加到媒体源
    if (pMediaSource) {
        pMediaSource->AddClientToMap(nClient);
    }
    
    // 2. 等待I帧
    m_bSendMediaWaitForIFrame = true;
    
    // 3. 发送RTP-Info
    char szResponse[2048];
    snprintf(szResponse, sizeof(szResponse),
        "RTSP/1.0 200 OK\r\n"
        "CSeq: %d\r\n"
        "Session: %s\r\n"
        "RTP-Info: url=%s;seq=0;rtptime=0\r\n"
        "\r\n",
        nRtspProcessStep, szSession, szRtspURL);
    
    XHNetSDKSend(nClient, (uint8_t*)szResponse, strlen(szResponse));
    
    return true;
}
```

### 5.2 媒体流推送

```cpp
int CNetRtspServer::SendVideo()
{
    if (!pMediaSource) return -1;
    
    // 从媒体源获取视频帧并发送
    while (pMediaSource->pVideoGopFrameBuffer.GetDataLength() > 0) {
        unsigned char szVideoFrame[1024 * 256];
        int nLength = 0;
        
        pMediaSource->pVideoGopFrameBuffer.Read(szVideoFrame, &nLength);
        
        ProcessRtpVideoData(szVideoFrame, nLength);
    }
    
    return 0;
}
```

---

## 六、RTCP报告

### 6.1 RTCP SR (Sender Report)

```cpp
void CNetRtspServer::SendRtcpReportData(unsigned int nSSRC, int nChan)
{
    CRtcpPacketSR rtcpSR;
    
    rtcpSR.nSSRC = nSSRC;
    rtcpSR.nNTPHigh = GetCurrentNTPTimestampHigh();
    rtcpSR.nNTPLow = GetCurrentNTPTimestampLow();
    rtcpSR.nRTPTimestamp = nCurrentVideoTimestamp;
    rtcpSR.nPacketCount = nVdeoFrameNumber;
    rtcpSR.nOctetCount = nVdeoFrameNumber * 1200;  // 估算
    
    int nLength = rtcpSR.Pack(szRtcpSRBuffer);
    
    // 发送RTCP
    if (nChan == 0) {
        XHNetSDKSend(nServerVideoUDP[0], (uint8_t*)szRtcpSRBuffer, nLength);
    }
}
```

### 6.2 RTCP RR (Receiver Report)

```cpp
void CNetRtspServer::SendRtcpReportDataRR(unsigned int nSSRC, int nChan)
{
    CRtcpPacketRR rtcpRR;
    
    rtcpRR.nSSRC = nSSRC;
    rtcpRR.nFraction = 0;
    rtcpRR.nPacketLost = 0;
    rtcpRR.nLastSR = 0;
    rtcpRR.nDelaySinceLastSR = 0;
    
    int nLength = rtcpRR.Pack(szRtcpSRBuffer);
    XHNetSDKSend(nClient, (uint8_t*)szRtcpSRBuffer, nLength);
}
```

---

## 七、源码文件清单

| 文件 | 说明 |
|------|------|
| `NetRtspServer.h/cpp` | RTSP服务器实现 |
| `rtp_packet.h/cpp` | RTP打包解包 |
| `RtcpPacket.h/cpp` | RTCP报告 |
| `ABLSipParse.h/cpp` | RTSP/SDP解析 |
| `MediaStreamSource.h/cpp` | 媒体源管理 |

---

## 总结

RTSP协议实现要点：

1. **完整RTSP状态机**: OPTIONS → DESCRIBE → SETUP(video) → SETUP(audio) → PLAY → TEARDOWN
2. **RTP传输模式**: 支持RTP over TCP (Interleaved) 和 RTP over UDP
3. **SDP生成**: 动态生成包含视频(H.264/H.265)和音频(AAC/PCMA)信息的SDP
4. **RTCP报告**: 发送SR和RR报告进行质量监控
5. **I帧等待**: 播放器SETUP后等待I帧再开始发送
6. **会话管理**: Session ID用于关联同一客户端的请求

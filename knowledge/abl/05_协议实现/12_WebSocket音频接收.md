---
tags: ['abl', 'media', 'streaming']
---

# ABLMediaServer WebSocket音频接收详解

## 概述

ABLMediaServer通过WebSocket协议支持音频数据接收，实现低延迟的实时音频传输功能。

---

## 一、WebSocket FLV服务器

### 1.1 CNetServerWS_FLV 类

**文件**: `NetServerWS_FLV.h`

```cpp
class CNetServerWS_FLV : public CNetRevcBase
{
public:
    CNetServerWS_FLV(NETHANDLE hServer, NETHANDLE hClient, char* szIP, 
                    unsigned short nPort, char* szShareMediaURL);
    ~CNetServerWS_FLV();

    virtual int InputNetData(...);
    virtual int ProcessNetData();
    virtual int PushVideo(...);
    virtual int PushAudio(...);
    virtual int SendVideo();
    virtual int SendAudio();
    virtual int SendFirstRequst();
    virtual bool RequestM3u8File();

    int WSSendFlvData(unsigned char* pData, int nDataLength);
    unsigned char webSocketHead[64];
    unsigned short wsLength16;
    uint64_t wsLenght64;

    CABLSipParse wsParse;
    bool Create_WS_FLV_Handle();
    int nWebSocketCommStatus;
    
    std::mutex NetServerWS_FLVLock;
    flv_muxer_t* flvMuxer;
    void* flvWrite;
    volatile uint32_t nWriteRet;
    volatile int nWriteErrorCount;
    
    volatile bool bCheckHttpFlvFlag;
    char szSec_WebSocket_Key[256];
    char szWebSocketResponse[512];
    char szSec_WebSocket_Protocol[256];
    
    void MuxerVideoFlV(char* codeName, unsigned char* pVideo, int nLength);
    void MuxerAudioFlV(char* codeName, unsigned char* pAudio, int nLength);
    
    char httpResponseData[512];
    unsigned char netDataCache[MaxHttp_WsFlvNetCacheBufferLength];
    int netDataCacheLength;
    char szFlvName[2048];
    volatile bool bFindFlvNameFlag;
};
```

---

## 二、WebSocket握手

### 2.1 握手请求

```
GET /ws/audio HTTP/1.1
Host: 192.168.1.100:8080
Upgrade: websocket
Connection: Upgrade
Sec-WebSocket-Key: dGhlIHNhbXBsZSBub25jZQ==
Sec-WebSocket-Protocol: audio
Sec-WebSocket-Version: 13
```

### 2.2 握手响应

```
HTTP/1.1 101 Switching Protocols
Upgrade: websocket
Connection: Upgrade
Sec-WebSocket-Accept: s3pPLMBiTxaQ9kYGzzhZRbK+xOo=
Sec-WebSocket-Protocol: audio
```

```cpp
bool CNetServerWS_FLV::Create_WS_FLV_Handle()
{
    // 1. 解析Sec-WebSocket-Key
    GetKeyValue("Sec-WebSocket-Key", szSec_WebSocket_Key);
    GetKeyValue("Sec-WebSocket-Protocol", szSec_WebSocket_Protocol);
    
    // 2. 生成握手响应
    char szAccept[256];
    GenerateWebSocketAccept(szSec_WebSocket_Key, szAccept);
    
    snprintf(szWebSocketResponse, sizeof(szWebSocketResponse),
        "HTTP/1.1 101 Switching Protocols\r\n"
        "Upgrade: websocket\r\n"
        "Connection: Upgrade\r\n"
        "Sec-WebSocket-Accept: %s\r\n"
        "Sec-WebSocket-Protocol: %s\r\n"
        "\r\n",
        szAccept, szSec_WebSocket_Protocol);
    
    // 3. 发送握手响应
    XHNetSDKSend(nClient, (uint8_t*)szWebSocketResponse, strlen(szWebSocketResponse));
    
    nWebSocketCommStatus = 1;  // 连接建立
    return true;
}
```

---

## 三、WebSocket帧解析

### 3.1 WebSocket帧格式

```
 0                   1                   2                   3
 0 1 2 3 4 5 6 7 8 9 0 1 2 3 4 5 6 7 8 9 0 1 2 3 4 5 6 7 8 9 0 1
+-+---------------+-+---------------+-+---------------+-------------+
|F|R|R|R| opcode |M|     payload     |    extended       |   data      |
|I|S|S|S|   (4)  |A|     length     |    payload       |   payload   |
|N|V|V|V|         |S|     (7/16/64)  |    length        |             |
| |1|2|3|         |K|               |    (if 16/64)    |             |
+-+---------------+-+---------------+-+---------------+-------------+
```

### 3.2 帧解析处理

```cpp
int CNetServerWS_FLV::ProcessNetData()
{
    // 1. 检查WebSocket帧头
    if (netDataCacheLength < 2) return 0;
    
    unsigned char b0 = netDataCache[0];
    unsigned char b1 = netDataCache[1];
    
    // 获取opcode
    int opcode = b0 & 0x0F;
    
    // 获取payload长度
    int payloadLength = b1 & 0x7F;
    int headerLength = 2;
    
    if (payloadLength == 126) {
        payloadLength = (netDataCache[2] << 8) | netDataCache[3];
        headerLength = 4;
    } else if (payloadLength == 127) {
        payloadLength = 0;
        for (int i = 0; i < 8; i++) {
            payloadLength = (payloadLength << 8) | netDataCache[2 + i];
        }
        headerLength = 10;
    }
    
    // 2. 检查数据是否完整
    if (netDataCacheLength < headerLength + payloadLength) {
        return 0;
    }
    
    // 3. 处理帧
    unsigned char* pPayload = netDataCache + headerLength;
    
    if (opcode == 0x01) {  // Text帧
        ProcessTextFrame(pPayload, payloadLength);
    } else if (opcode == 0x02) {  // Binary帧
        ProcessBinaryFrame(pPayload, payloadLength);
    } else if (opcode == 0x08) {  // Close帧
        nWebSocketCommStatus = 0;
    }
    
    // 4. 移除已处理的帧
    netDataCacheLength -= (headerLength + payloadLength);
    memmove(netDataCache, netDataCache + headerLength + payloadLength, netDataCacheLength);
    
    return 0;
}
```

---

## 四、WebSocket音频数据发送

### 4.1 FLV数据封装发送

```cpp
int CNetServerWS_FLV::WSSendFlvData(unsigned char* pData, int nDataLength)
{
    // 1. 构建WebSocket帧
    webSocketHead[0] = 0x81;  // FIN + Binary帧
    
    if (nDataLength < 126) {
        webSocketHead[1] = nDataLength;
        memcpy(webSocketHead + 2, pData, nDataLength);
        XHNetSDKSend(nClient, webSocketHead, nDataLength + 2);
    } else if (nDataLength < 65536) {
        webSocketHead[1] = 0x7E;  // 16位长度
        webSocketHead[2] = (nDataLength >> 8) & 0xFF;
        webSocketHead[3] = nDataLength & 0xFF;
        memcpy(webSocketHead + 4, pData, nDataLength);
        XHNetSDKSend(nClient, webSocketHead, nDataLength + 4);
    } else {
        webSocketHead[1] = 0x7F;  // 64位长度
        webSocketHead[2] = 0x00;
        webSocketHead[3] = 0x00;
        // ...
        memcpy(webSocketHead + 10, pData, nDataLength);
        XHNetSDKSend(nClient, webSocketHead, nDataLength + 10);
    }
    
    return nDataLength;
}
```

### 4.2 音频帧发送

```cpp
void CNetServerWS_FLV::MuxerAudioFlV(char* codeName, unsigned char* pAudio, int nLength)
{
    if (!flvMuxer) {
        flvMuxer = flv_muxer_create();
    }
    
    // 1. 封包为FLV音频帧
    unsigned char flvAudioFrame[4096];
    int nFlvLength = flv_muxer_encode_audio(flvMuxer, pAudio, nLength, 
                                          flvAudioFrame, sizeof(flvAudioFrame));
    
    if (nFlvLength > 0) {
        // 2. 通过WebSocket发送
        WSSendFlvData(flvAudioFrame, nFlvLength);
    }
}
```

---

## 五、音频编码转换

### 5.1 G.711转AAC

```cpp
class CNetServerWS_FLV
{
public:
    // G.711转AAC支持
    int nG711ConvertAAC;
    CAACEncode aacEnc;
};
```

---

## 六、源码文件清单

| 文件 | 说明 |
|------|------|
| `NetServerWS_FLV.h/cpp` | WebSocket FLV服务器 |
| `NetServerWS_TS.h/cpp` | WebSocket TS服务器 |
| `flv-muxer.h` | FLV打包库 |

---

## 总结

WebSocket音频接收实现要点：

1. **WebSocket握手**: HTTP升级协议完成连接建立
2. **帧解析**: 解析WebSocket二进制帧获取音频数据
3. **FLV封装**: 将音频数据封装为FLV格式
4. **低延迟**: WebSocket提供比HTTP更低的传输延迟
5. **二进制传输**: 直接传输二进制音频数据

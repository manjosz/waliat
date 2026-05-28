---
tags: ['abl', 'media', 'streaming', 'protocol']
---

# ABLMediaServer WebRTC协议详解

## 概述

WebRTC（Web Real-Time Communication）是一种支持浏览器和移动应用进行实时音视频通信的技术。ABLMediaServer实现了WebRTC服务器，支持通过浏览器直接观看实时视频流。

---

## 一、WebRTC服务器类定义

### 1.1 CNetServerSendWebRTC 类

**文件**: `NetServerSendWebRTC.h` (8.19 KB)

```cpp
class CNetServerSendWebRTC : public CNetRevcBase
{
public:
    CNetServerSendWebRTC(NETHANDLE hServer, NETHANDLE hClient, char* szIP, 
                        unsigned short nPort, char* szShareMediaURL);
    ~CNetServerSendWebRTC();

    virtual int InputNetData(...);
    virtual int ProcessNetData();
    virtual int PushVideo(...);
    virtual int PushAudio(...);
    virtual int SendVideo();
    virtual int SendAudio();
    virtual int SendFirstRequst();
    virtual bool RequestM3u8File();

    // WebRTC核心
    bool SrtpInit();
    void cleanSrtp();
    void cleanDtls();
    void cleanICE();
    int DoDtls();
    int32_t DoDtls();
    
    // ICE处理
    static void onCandidateGatheringDone(NiceAgent* agent, guint streamId, gpointer data);
    static void onNewSelectedPair(NiceAgent* agent, guint streamId, guint componentId, 
                                 gchar* lfoundation, gchar* rfoundation, gpointer data);
    static void onComponentStateChanged(NiceAgent* agent, guint streamId, 
                                       guint componentId, guint state, gpointer data);
    static void onNiceRecv(NiceAgent* agent, guint streamId, guint componentId, 
                          guint len, gchar* buf, gpointer data);
    
    void handleCandidateGatheringDone(guint streamId);
    void handleNewSelectedPair(guint streamId, guint componentId, 
                               gchar* lfoundation, gchar* rfoundation);
    void handleComponentStateChanged(guint streamId, guint componentId, guint state);
    void handleNiceRecv(guint streamId, guint componentId, guint len, gchar* buf);

    // SDP处理
    std::string XHServerCreateSdp(std::string localUfrag, std::string localPwd, 
                                  int videoId, std::string levelStrId, std::string ip, 
                                  int port, uint64_t priority, std::string fingerprint,
                                  int ssrc, int nAudioRate, int nAudioChannel);
    
    // Opus编解码
    OpusEncoder* enc;
    bool GetOpusPayload(char* OpusName);

    // RTP/SRTP
    _rtp_packet_sessionopt optionVideo, optionAudio;
    _rtp_packet_input inputVideo, inputAudio;
    uint32_t hRtpVideo, hRtpAudio;
    srtp_t m_srtp;
    unsigned char srtpData[4096];
    int srtLength;
    unsigned char srtpAudioData[2048];
    int srtAudioLength;

    // DTLS
    static SSL_CTX* sm_dtlsCtx;
    SSL* m_ssl;
    BIO* m_inBio;
    BIO* m_outBio;
    unsigned char m_srtpKey[512];
    unsigned char m_srvSrtpKey[512];
    
    // ICE
    NiceAgent* m_iceAgent;
    std::string m_localUfrag;
    std::string m_localPwd;
    uint32_t m_vStreamId;
    uint32_t m_aStreamId;
    
    // 媒体参数
    int nVideoPayload;
    int nAudioPayload;
    int m_nAudioRate, m_nAudioChannel;
    static int m_nVideoSSRC;
    int m_nAudioSSRC;
    
    // 连接状态
    int nWebRTC_Comm_State;
    std::string ip;
    int port;
    uint64_t priority;
    
    // HTTP解析
    RequestKeyValueMap requestKeyValueMap;
    CABLSipParse httpParse;
    char szHttpHead[65536];
    char szHttpBody[65536];
    std::mutex NetClientHTTPLock;
};
```

---

## 二、WebRTC连接状态机

```cpp
enum WebRTC_Comm_State
{
    WebRTC_Comm_State_NoConnecting = 0,      // 尚未连接
    WebRTC_Comm_State_ConnectSuccess = 1,   // 连接成功
    WebRTC_Comm_State_ResponseGet = 2,       // 响应GET请求
    WebRTC_Comm_State_ResponseWebpage = 3,   // 回复网页给浏览器
    WebRTC_Comm_State_ResponseOPTIONS = 4,    // 回复OPTIONS
    WebRTC_Comm_State_ResponsePOST = 5,      // 收到POST命令回复
    WebRTC_Comm_State_SendPATCH = 6,         // 发送完毕PATCH命令
    WebRTC_Comm_State_ResponsePATCH = 7,      // 收到PATCH命令回复
    WebRTC_Comm_State_StartPlay = 9,         // 开始webrtc发送码流播放
    WebRTC_Comm_State_Delete = 10,           // 连接删除
};
```

### 连接流程图

```
[连接建立]
     │
     ▼
[GET请求] ──→ [返回offer SDP]
     │
     ▼
[POST请求(answer)] ──→ [解析answer SDP]
     │
     ▼
[ICE候选交换]
     │
     ▼
[DTLS握手] ──→ [建立SRTP会话]
     │
     ▼
[媒体流传输]
     │
     ▼
[连接关闭]
```

---

## 三、HTTP信令处理

### 3.1 处理HTTP GET请求

```cpp
bool CNetServerSendWebRTC::ResponseGetRqeuset()
{
    // 1. 解析HTTP请求
    DeleteAllHttpKeyValue();
    GetHttpModemHttpURL(szHttpURL);
    SplitterTextParam(szHttpBody);
    
    // 2. 检查是否是WebRTC握手
    if (strstr(szHttpURL, "/webrtc")) {
        // 3. 创建ICE Agent
        m_iceAgent = nice_agent_new(g_main_loop_get_context(g_MainLoop),
                                     NICE_COMPATIBILITY_RFC5245);
        
        // 4. 添加Stream
        m_vStreamId = nice_agent_add_stream(m_iceAgent, 2);  // 2个组件（视频+音频）
        
        // 5. 设置ICE回调
        g_signal_connect(m_iceAgent, "candidate-gathering-done",
                         G_CALLBACK(onCandidateGatheringDone), this);
        g_signal_connect(m_iceAgent, "new-selected-pair-full",
                         G_CALLBACK(onNewSelectedPair), this);
        g_signal_connect(m_iceAgent, "component-state-changed",
                         G_CALLBACK(onComponentStateChanged), this);
        
        // 6. 创建本地凭据
        m_localUfrag = generateUfrag();
        m_localPwd = generatePwd();
        
        // 7. 生成Offer SDP
        std::string sdp = XHServerCreateSdp(
            m_localUfrag, m_localPwd,
            m_vStreamId, VIDEO_LEVEL_ID_H264,
            "0.0.0.0", 0, 10,
            DTLS_FINGER_PRINT,
            m_nVideoSSRC,
            8000, 1
        );
        
        // 8. 返回SDP
        ResponseWebpageWithSDP(sdp);
        
        nWebRTC_Comm_State = WebRTC_Comm_State_ResponseGet;
    }
    
    return true;
}
```

### 3.2 创建Offer SDP

```cpp
std::string CNetServerSendWebRTC::XHServerCreateSdp(
    std::string localUfrag, std::string localPwd,
    int videoId, std::string levelStrId, std::string ip, 
    int port, uint64_t priority, std::string fingerprint,
    int ssrc, int nAudioRate, int nAudioChannel)
{
    char szSDP[4096];
    snprintf(szSDP, sizeof(szSDP),
        "v=0\r\n"
        "o=- 0 0 IN IP4 127.0.0.1\r\n"
        "s=ABL WebRTC\r\n"
        "c=IN IP4 0.0.0.0\r\n"
        "t=0 0\r\n"
        "a=ice-ufrag:%s\r\n"
        "a=ice-pwd:%s\r\n"
        "a=ice-options:trickle\r\n"
        "a=fingerprint:sha-256 %s\r\n"
        "m=video 9 UDP/TLS/RTP/SAVPF %d\r\n"
        "a=rtcp-mux\r\n"
        "a=rtcp-fb:%d nack\r\n"
        "a=rtcp-fb:%d goog-remb\r\n"
        "a=setup:passive\r\n"
        "a=mid:video\r\n"
        "a=recvonly\r\n"
        "a=rtpmap:%d H264/90000\r\n"
        "a=ssrc:%d cname:abl\r\n"
        "m=audio 9 UDP/TLS/RTP/SAVPF %d\r\n"
        "a=rtcp-mux\r\n"
        "a=setup:passive\r\n"
        "a=mid:audio\r\n"
        "a=recvonly\r\n"
        "a=rtpmap:%d OPUS/48000/2\r\n"
        "a=ssrc:%d cname:abl\r\n",
        localUfrag.c_str(), localPwd.c_str(), fingerprint.c_str(),
        VIDEO_PALYLOAD_H264, VIDEO_PALYLOAD_H264, VIDEO_PALYLOAD_H264,
        VIDEO_PALYLOAD_H264, ssrc,
        AUDIO_PALYLOAD_AAC, ssrc + 1);
    
    return std::string(szSDP);
}
```

### 3.3 处理POST请求（Answer）

```cpp
bool CNetServerSendWebRTC::ResponsePost()
{
    // 1. 解析Answer SDP
    ParseRemoteSDP(szHttpBody);
    
    // 2. 提取远程ICE凭据
    ExtractIceCredentials(szHttpBody, &remoteUfrag, &remotePwd);
    
    // 3. 提取远程candidate
    ExtractCandidates(szHttpBody, &remoteCandidates);
    
    // 4. 设置远程凭据
    nice_agent_set_remote_credentials(m_iceAgent, m_vStreamId,
                                       remoteUfrag.c_str(),
                                       remotePwd.c_str());
    
    // 5. 添加远程candidate
    for (auto& candidate : remoteCandidates) {
        nice_agent_add_remote_candidate(m_iceAgent, m_vStreamId, 
                                        candidate.component,
                                        candidate.transport,
                                        candidate.priority,
                                        candidate.addr.c_str(),
                                        candidate.port,
                                        NULL);
    }
    
    nWebRTC_Comm_State = WebRTC_Comm_State_ResponsePOST;
    return true;
}
```

---

## 四、ICE候选处理

### 4.1 候选收集完成

```cpp
void CNetServerSendWebRTC::onCandidateGatheringDone(NiceAgent* agent, 
                                                     guint streamId, 
                                                     gpointer data)
{
    CNetServerSendWebRTC* pThis = (CNetServerSendWebRTC*)data;
    pThis->handleCandidateGatheringDone(streamId);
}

void CNetServerSendWebRTC::handleCandidateGatheringDone(guint streamId)
{
    // 1. 获取所有本地candidate
    GSList* candidates = nice_agent_get_local_candidates(m_iceAgent, 
                                                          streamId, 1);
    
    // 2. 生成candidate字符串
    char szCandidates[4096] = {0};
    for (GSList* item = candidates; item; item = item->next) {
        NiceCandidate* c = (NiceCandidate*)item->data;
        char szCandidate[512];
        snprintf(szCandidate, sizeof(szCandidate),
            "candidate:%s %d %s %d %s %d typ %s\r\n",
            c->foundation, c->component_id,
            c->transport == NICE_CANDIDATE_TRANSPORT_UDP ? "UDP" : "TCP",
            c->priority, c->addr, c->port,
            c->type == NICE_CANDIDATE_TYPE_HOST ? "host" : 
            c->type == NICE_CANDIDATE_TYPE_SERVER_REFLEXIVE ? "srflx" : "relay");
        strcat(szCandidates, szCandidate);
    }
    
    // 3. 发送candidate到客户端
    SendCandidateToClient(szCandidates);
    
    g_slist_free(candidates);
}
```

### 4.2 连接状态变化

```cpp
void CNetServerSendWebRTC::onComponentStateChanged(NiceAgent* agent, 
                                                      guint streamId, 
                                                      guint componentId, 
                                                      guint state, 
                                                      gpointer data)
{
    CNetServerSendWebRTC* pThis = (CNetServerSendWebRTC*)data;
    pThis->handleComponentStateChanged(streamId, componentId, state);
}

void CNetServerSendWebRTC::handleComponentStateChanged(guint streamId, 
                                                         guint componentId, 
                                                         guint state)
{
    switch (state) {
        case NICE_COMPONENT_STATE_CONNECTING:
            printf("ICE connecting...\n");
            break;
        case NICE_COMPONENT_STATE_CONNECTED:
            printf("ICE connected!\n");
            nWebRTC_Comm_State = WebRTC_Comm_State_ConnectSuccess;
            // 初始化SRTP
            SrtpInit();
            break;
        case NICE_COMPONENT_STATE_FAILED:
            printf("ICE failed\n");
            nWebRTC_Comm_State = WebRTC_Comm_State_NoConnecting;
            break;
        case NICE_COMPONENT_STATE_DISCONNECTED:
            printf("ICE disconnected\n");
            break;
    }
}
```

---

## 五、DTLS/SRTP处理

### 5.1 SRTP初始化

```cpp
bool CNetServerSendWebRTC::SrtpInit()
{
    // 1. 创建SRTP会话
    srtp_t srtp;
    srtp_policy_t policy;
    
    // 2. 设置加密参数
    memset(&policy, 0, sizeof(policy));
    srtp_crypto_policy_set_rtp_default(&policy.rtp);
    srtp_crypto_policy_set_rtcp_default(&policy.rtcp);
    
    // 3. 设置SSRC
    policy.ssrc = htonl(m_nVideoSSRC);
    policy.key = m_srtpKey;
    
    // 4. 创建会话
    int ret = srtp_create(&srtp, &policy);
    if (ret != 0) {
        return false;
    }
    
    m_srtp = srtp;
    return true;
}
```

### 5.2 媒体数据加密发送

```cpp
void CNetServerSendWebRTC::SendVideo()
{
    if (!pMediaSource || !m_srtp) return;
    
    // 1. 获取视频帧
    while (pMediaSource->pVideoGopFrameBuffer.GetDataLength() > 0) {
        unsigned char szVideoFrame[1024 * 256];
        int nLength = 0;
        pMediaSource->pVideoGopFrameBuffer.Read(szVideoFrame, &nLength);
        
        // 2. RTP打包
        uint32_t nTimestamp = GetVideoTimestamp();
        int nRtpLength = rtp_packet_encode(hRtpVideo, szVideoFrame, nLength,
                                           nTimestamp, srtpData + 4);
        
        // 3. SRTP加密
        int nSrtpLength = nRtpLength;
        srtp_protect(m_srtp, srtpData + 4, &nSrtpLength);
        
        // 4. 发送
        XHNetSDKSend(nWebRtcUDP[0], srtpData + 4, nSrtpLength);
    }
}
```

---

## 六、Opus音频编码

### 6.1 Opus编码器初始化

```cpp
bool CNetServerSendWebRTC::GetOpusPayload(char* OpusName)
{
    if (strcmp(OpusName, "opus") == 0) {
        opusPayload = 100;
        
        // 初始化Opus编码器
        enc = opus_encoder_create(48000, 2, OPUS_APPLICATION_VOIP, &ret);
        if (ret != OPUS_OK) {
            return false;
        }
        
        opus_encoder_ctl(enc, OPUS_SET_BITRATE(64000));
        opus_encoder_ctl(enc, OPUS_SET_COMPLEXITY(10));
        
        return true;
    }
    return false;
}
```

### 6.2 G.711转Opus

```cpp
void CNetServerSendWebRTC::EncodeAudio()
{
    if (!enc || !pMediaSource) return;
    
    // 1. 从媒体源获取G.711音频
    int nG711Length = pMediaSource->pCacheAudioFifo.Read(g711CacheBuffer, 640);
    if (nG711Length <= 0) return;
    
    // 2. G.711转PCM
    for (int i = 0; i < nG711Length; i++) {
        int pcm = ulaw2linear(g711CacheBuffer[i]);
        *(short*)(szPcmBuffer + i * 2) = pcm;
    }
    
    // 3. PCM转Opus
    int nOpusLength = opus_encode(enc, (short*)szPcmBuffer, 
                                  nG711Length, szEncodecBuffer, 4096);
    
    if (nOpusLength > 0) {
        // 4. RTP打包并SRTP加密发送
        SendOpusFrame(szEncodecBuffer, nOpusLength);
    }
}
```

---

## 七、源码文件清单

| 文件 | 说明 |
|------|------|
| `NetServerSendWebRTC.h/cpp` | WebRTC服务器实现 |
| `rtp_packet.h/cpp` | RTP打包解包 |
| `opus/opus.h` | Opus编解码库 |
| `srtp2/srtp.h` | SRTP加密库 |
| `nice/agent.h` | libnice ICE库 |

---

## 总结

WebRTC协议实现要点：

1. **HTTP信令**: 通过HTTP POST/GET交换SDP和ICE候选
2. **ICE协商**: 使用libnice实现ICE候选收集和交换
3. **DTLS握手**: OpenSSL实现DTLS握手建立SRTP会话
4. **SRTP加密**: 所有媒体数据使用SRTP加密传输
5. **H.264视频**: RTP负载类型96，支持PLI/FIR
6. **Opus音频**: 支持G.711转Opus编码
7. **多流支持**: 同时支持视频和音频流

---
tags: ['abl', 'media', 'streaming', 'api']
---

# ABLMediaServer HTTP API接口系统详解

## 概述

ABLMediaServer提供了完整的HTTP API接口系统，支持媒体源管理、流控制、录像操作、截图等功能的远程调用。

---

## 一、HTTP API服务器类

### 1.1 CNetServerHTTP 类

**文件**: `NetServerHTTP.h` (4.34 KB)

```cpp
class CNetServerHTTP : public CNetRevcBase
{
public:
    CNetServerHTTP(NETHANDLE hServer, NETHANDLE hClient, char* szIP, 
                   unsigned short nPort, char* szShareMediaURL);
    ~CNetServerHTTP();

    virtual int InputNetData(...);
    virtual int ProcessNetData();
    virtual int PushVideo(...);
    virtual int PushAudio(...);
    virtual int SendVideo();
    virtual int SendAudio();
    virtual int SendFirstRequst();
    virtual bool RequestM3u8File();

    // 录像控制API
    bool index_api_startStopRecord(bool bFlag);
    bool index_api_controlRecordPlay();
    bool RequesePauseRtpServer(bool bFlag);
    bool index_api_pauseRtpServer();
    bool index_api_resumeRtpServer();

    // 配置API
    bool index_api_setServerConfig();
    bool index_api_setConfigParamValue();
    bool index_api_listServerPort();
    bool index_api_restartServer();
    bool index_api_shutdownServer();

    // 媒体源API
    bool index_api_getServerConfig();
    bool index_api_getMediaList();
    bool index_api_getOutList();
    bool index_api_close_streams();

    // 代理API
    bool index_api_addStreamProxy(NetRevcBaseClientType nType);
    bool index_api_addPushProxy();
    bool index_api_delRequest();
    bool index_api_controlStreamProxy();

    // GB28181 API
    bool index_api_openRtpServer();
    bool index_api_startSendRtp();

    // JTT1078 API
    bool index_api_sendJtt1078Talk();
    bool index_api_getTranscodingCount();

    // 截图API
    bool index_api_downloadImage(char* szHttpURL);
    bool index_api_queryPictureList();
    bool index_api_getSnap();

    // 录像查询API
    bool index_api_queryRecordList();

    // HTTP处理
    bool ResponseSuccess(char* szSuccessInfo);
    bool GetKeyValue(char* key, char* value);
    void DeleteAllHttpKeyValue();
    bool SplitterTextParam(char* szTextParam);
    bool SplitterJsonParam(char* szJsonParam);
    bool ResponseHttpRequest(char* szModem, char* httpURL, char* requestParam);
    int CheckHttpHeadEnd();

    RequestKeyValueMap requestKeyValueMap;
    CABLSipParse httpParse;
    std::mutex NetServerHTTPLock;
    unsigned char netDataCache[MaxNetServerHttpBuffer];
    int netDataCacheLength;
    int nNetStart, nNetEnd;
    char szHttpHead[1024 * 64];
    char szHttpBody[1024 * 64];
    char szContentLength[128];
    int nContent_Length;
    char szHttpPath[1024 * 64];
    char szConnection[2048];
    char szMediaSourceInfoBuffer[MaxMediaSourceInfoLength];
};
```

---

## 二、API路由分发

### 2.1 API请求处理

```cpp
int CNetServerHTTP::ProcessNetData()
{
    // 1. 检查HTTP头是否完整
    int nHeadEnd = CheckHttpHeadEnd();
    if (nHeadEnd <= 0) {
        return 0;
    }
    
    // 2. 解析HTTP请求
    memset(szHttpPath, 0, sizeof(szHttpPath));
    GetHttpPath(szHttpPath, szHttpHead);
    
    // 3. 解析请求参数
    if (strstr(szHttpPath, ".json")) {
        SplitterJsonParam(szHttpBody);
    } else {
        SplitterTextParam(szHttpBody);
    }
    
    // 4. 分发到具体API
    if (strstr(szHttpPath, "/api/getMediaList")) {
        return index_api_getMediaList() ? 0 : -1;
    }
    else if (strstr(szHttpPath, "/api/addStreamProxy")) {
        return index_api_addStreamProxy(NetRevcBaseClientType_RtspPull) ? 0 : -1;
    }
    else if (strstr(szHttpPath, "/api/delRequest")) {
        return index_api_delRequest() ? 0 : -1;
    }
    // ... 更多API路由
    
    return 0;
}
```

---

## 三、媒体源管理API

### 3.1 获取媒体列表

```cpp
bool CNetServerHTTP::index_api_getMediaList()
{
    // 1. 构造JSON响应
    memset(szMediaSourceInfoBuffer, 0, sizeof(szMediaSourceInfoBuffer));
    
    char* p = szMediaSourceInfoBuffer;
    p += sprintf(p, "{\"code\":0,\"msg\":\"success\",\"data\":{");
    p += sprintf(p, "\"count\":%d,", g_MediaSourceMap.size());
    p += sprintf(p, "\"list\":[");
    
    // 2. 遍历所有媒体源
    bool bFirst = true;
    for (auto& kv : g_MediaSourceMap) {
        auto pSource = kv.second;
        
        if (!bFirst) {
            p += sprintf(p, ",");
        }
        bFirst = false;
        
        p += sprintf(p, "{");
        p += sprintf(p, "\"url\":\"%s\",", pSource->m_szURL);
        p += sprintf(p, "\"app\":\"%s\",", pSource->app);
        p += sprintf(p, "\"stream\":\"%s\",", pSource->stream);
        p += sprintf(p, "\"readerCount\":%d,", pSource->readerCount);
        p += sprintf(p, "\"videoCodec\":\"%s\",", GetVideoCodecName(pSource));
        p += sprintf(p, "\"audioCodec\":\"%s\",", GetAudioCodecName(pSource));
        p += sprintf(p, "\"width\":%d,", pSource->nSrcWidth);
        p += sprintf(p, "\"height\":%d,", pSource->nSrcHeight);
        p += sprintf(p, "\"videoBitrate\":%d,", pSource->nVideoBitrate);
        p += sprintf(p, "\"createTime\":%lld", pSource->nCreateDateTime);
        p += sprintf(p, "}");
    }
    
    p += sprintf(p, "]}}");
    
    // 3. 发送响应
    ResponseSuccess(szMediaSourceInfoBuffer);
    return true;
}
```

### 3.2 获取媒体输出列表

```cpp
bool CNetServerHTTP::index_api_getOutList()
{
    // 获取指定媒体的输出客户端列表
    char szURL[512];
    GetKeyValue("url", szURL);
    
    auto it = g_MediaSourceURLMap.find(szURL);
    if (it == g_MediaSourceURLMap.end()) {
        ResponseError("Media source not found");
        return false;
    }
    
    auto pSource = g_MediaSourceMap[it->second];
    
    memset(szMediaSourceInfoBuffer, 0, sizeof(szMediaSourceInfoBuffer));
    char* p = szMediaSourceInfoBuffer;
    p += sprintf(p, "{\"code\":0,\"list\":[");
    
    bool bFirst = true;
    std::lock_guard<std::mutex> lock(pSource->mediaSendMapLock);
    for (auto& kv : pSource->mediaSendMap) {
        auto pClient = kv.second;
        
        if (!bFirst) p += sprintf(p, ",");
        bFirst = false;
        
        p += sprintf(p, "{");
        p += sprintf(p, "\"client\":%llu,", kv.first);
        p += sprintf(p, "\"type\":\"%s\",", GetClientTypeName(pClient));
        p += sprintf(p, "\"ip\":\"%s\",", pClient->szClientIP);
        p += sprintf(p, "}");
    }
    
    p += sprintf(p, "]}");
    ResponseSuccess(szMediaSourceInfoBuffer);
    return true;
}
```

---

## 四、流代理API

### 4.1 添加拉流代理

```cpp
bool CNetServerHTTP::index_api_addStreamProxy(NetRevcBaseClientType nType)
{
    // 解析参数
    addStreamProxyStruct params;
    GetKeyValue("sourceURL", params.sourceURL);
    GetKeyValue("app", params.app);
    GetKeyValue("stream", params.stream);
    GetKeyValue("timeout", &params.timeout);
    
    // 创建代理客户端
    NETHANDLE hClient = CreatePullClient(nType, params.sourceURL, params.timeout);
    
    if (hClient > 0) {
        char szResponse[512];
        snprintf(szResponse, sizeof(szResponse),
            "{\"code\":0,\"msg\":\"success\",\"client\":%llu}", hClient);
        ResponseSuccess(szResponse);
    } else {
        ResponseError("Failed to create pull proxy");
    }
    
    return true;
}
```

### 4.2 删除代理请求

```cpp
bool CNetServerHTTP::index_api_delRequest()
{
    delRequestStruct params;
    GetKeyValue("client", &params.client);
    
    auto it = g_NetHandleMap.find(params.client);
    if (it != g_NetHandleMap.end()) {
        it->second->initiative = true;  // 标记主动断开
        CloseConnection(params.client);
        ResponseSuccess("OK");
    } else {
        ResponseError("Client not found");
    }
    
    return true;
}
```

---

## 五、录像API

### 5.1 开始/停止录像

```cpp
bool CNetServerHTTP::index_api_startStopRecord(bool bStart)
{
    startStopRecordStruct params;
    GetKeyValue("url", params.url);
    GetKeyValue("filePath", params.filePath);
    
    if (bStart) {
        // 开始录像
        params.enable = true;
        CreateRecordSession(params);
    } else {
        // 停止录像
        params.enable = false;
        StopRecordSession(params);
    }
    
    ResponseSuccess("OK");
    return true;
}
```

### 5.2 查询录像列表

```cpp
bool CNetServerHTTP::index_api_queryRecordList()
{
    queryRecordListStruct params;
    GetKeyValue("url", params.url);
    GetKeyValue("startTime", &params.startTime);
    GetKeyValue("stopTime", &params.stopTime);
    
    // 查询录像文件
    std::vector<RecordFileInfo> files;
    QueryRecordFiles(params.url, params.startTime, params.stopTime, files);
    
    // 构造JSON响应
    char szResponse[64 * 1024];
    char* p = szResponse;
    p += sprintf(p, "{\"code\":0,\"list\":[");
    
    for (size_t i = 0; i < files.size(); i++) {
        if (i > 0) p += sprintf(p, ",");
        p += sprintf(p, "{");
        p += sprintf(p, "\"filename\":\"%s\",", files[i].fileName);
        p += sprintf(p, "\"startTime\":%lld,", files[i].startTime);
        p += sprintf(p, "\"stopTime\":%lld,", files[i].stopTime);
        p += sprintf(p, "\"duration\":%lld,", files[i].duration);
        p += sprintf(p, "\"size\":%lld", files[i].fileSize);
        p += sprintf(p, "}");
    }
    
    p += sprintf(p, "]}");
    ResponseSuccess(szResponse);
    return true;
}
```

---

## 六、截图API

### 6.1 实时截图

```cpp
bool CNetServerHTTP::index_api_getSnap()
{
    getSnapStruct params;
    GetKeyValue("url", params.url);
    GetKeyValue("path", params.filePath);
    GetKeyValue("type", &params.snapType);
    
    // 创建截图客户端
    NETHANDLE hSnap = CreateSnapClient(params.url, params.filePath);
    
    if (hSnap > 0) {
        char szResponse[512];
        snprintf(szResponse, sizeof(szResponse),
            "{\"code\":0,\"snapClient\":%llu}", hSnap);
        ResponseSuccess(szResponse);
    } else {
        ResponseError("Failed to create snap");
    }
    
    return true;
}
```

### 6.2 查询截图列表

```cpp
bool CNetServerHTTP::index_api_queryPictureList()
{
    queryPictureListStruct params;
    GetKeyValue("url", params.url);
    GetKeyValue("startTime", &params.startTime);
    GetKeyValue("stopTime", &params.stopTime);
    
    std::vector<PictureFileInfo> pictures;
    QueryPictureFiles(params.url, params.startTime, params.stopTime, pictures);
    
    // 构造JSON响应...
    ResponseSuccess(szResponse);
    return true;
}
```

---

## 七、API完整列表

| API | 方法 | 功能 |
|-----|------|------|
| `/api/getMediaList` | GET | 获取媒体源列表 |
| `/api/getOutList` | POST | 获取媒体输出列表 |
| `/api/addStreamProxy` | POST | 添加拉流代理 |
| `/api/addPushProxy` | POST | 添加推流代理 |
| `/api/delRequest` | POST | 删除代理请求 |
| `/api/controlStreamProxy` | POST | 控制代理（暂停/恢复） |
| `/api/openRtpServer` | POST | 创建GB28181 RTP服务器 |
| `/api/startSendRtp` | POST | 启动GB28181 RTP发送 |
| `/api/startRecord` | POST | 开始录像 |
| `/api/stopRecord` | POST | 停止录像 |
| `/api/queryRecordList` | POST | 查询录像列表 |
| `/api/getSnap` | POST | 实时截图 |
| `/api/queryPictureList` | POST | 查询截图列表 |
| `/api/setTransFilter` | POST | 设置水印/转码 |
| `/api/getTranscodingCount` | POST | 获取转码状态 |
| `/api/setServerConfig` | POST | 设置服务器配置 |
| `/api/getServerConfig` | GET | 获取服务器配置 |
| `/api/listServerPort` | GET | 获取服务器端口列表 |
| `/api/shutdownServer` | POST | 关闭服务器 |

---

## 八、源码文件清单

| 文件 | 说明 |
|------|------|
| `NetServerHTTP.h/cpp` | HTTP API服务器 |
| `NetClientAddStreamProxy.h` | 拉流代理客户端 |
| `NetClientAddPushProxy.h` | 推流代理客户端 |
| `NetClientSnap.h/cpp` | 截图客户端 |
| `StreamRecordMP4.h/cpp` | MP4录像 |
| `StreamRecordTS.h/cpp` | TS录像 |

---

## 总结

HTTP API系统实现要点：

1. **统一入口**: 所有API通过HTTP POST/GET请求访问
2. **参数解析**: 支持JSON和URL编码格式参数
3. **响应格式**: 统一JSON格式返回
4. **线程安全**: 使用互斥锁保护共享资源
5. **错误处理**: 统一的错误码和错误信息
6. **会话管理**: 通过client ID追踪和管理会话

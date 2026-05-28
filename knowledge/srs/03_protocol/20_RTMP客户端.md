---
tags: ['srs', 'streaming', 'server']
---

# 63 RTMP客户端

> 对应源码：`src/protocol/srs_protocol_rtmp_conn.hpp` / `srs_protocol_rtmp_conn.cpp`

## 1. 模块概述

Protocol层RTMP客户端实现，提供简洁的RTMP连接、播放和推流API。

## 2. 依赖关系

```
srs_protocol_rtmp_conn.hpp
  ├── srs_core.hpp
  ├── srs_protocol_rtmp.hpp (SrsRtmpClient)
  ├── srs_protocol_io.hpp    (SrsTcpClient)
  └── <string>
```

## 3. SrsBasicRtmpClient（基础RTMP客户端）

```cpp
class SrsBasicRtmpClient {
private:
    std::string url_;              // RTMP URL
    srs_utime_t connect_timeout_;  // 连接超时时间
    srs_utime_t stream_timeout_;   // 流超时时间
    ISrsRequest *req_;             // 请求对象
    SrsTcpClient *transport_;      // TCP传输层
    SrsRtmpClient *client_;        // RTMP协议层
    SrsNetworkKbps *kbps_;         // 码率统计
    int stream_id_;                // 流ID

public:
    /**
     * 构造函数
     * @param r RTMP URL，如 rtmp://ip:port/app/stream?domain=vhost
     * @param ctm 连接超时时间
     * @param stm 流传输超时时间
     */
    SrsBasicRtmpClient(std::string r, srs_utime_t ctm, srs_utime_t stm);
    
    /**
     * 获取额外参数
     */
    SrsAmf0Object *extra_args();
    
    /**
     * 连接到RTMP服务器（握手 + connect app）
     */
    virtual srs_error_t connect();
    
    /**
     * 关闭连接
     */
    virtual void close();
    
    /**
     * 发布流（推流）
     * @param chunk_size RTMP chunk大小
     * @param with_vhost 是否携带vhost
     * @param pstream 输出流名称
     */
    virtual srs_error_t publish(int chunk_size, bool with_vhost = true, std::string *pstream = NULL);
    
    /**
     * 播放流
     * @param chunk_size RTMP chunk大小
     * @param with_vhost 是否携带vhost
     * @param pstream 输出流名称
     */
    virtual srs_error_t play(int chunk_size, bool with_vhost = true, std::string *pstream = NULL);
    
    /**
     * 码率采样
     */
    virtual void kbps_sample(const char *label, srs_utime_t age);
    virtual void kbps_sample(const char *label, srs_utime_t age, int msgs);
    
    /**
     * 获取流ID
     */
    virtual int sid();
    
    /**
     * 接收消息
     */
    virtual srs_error_t recv_message(SrsRtmpCommonMessage **pmsg);
    
    /**
     * 解码消息
     */
    virtual srs_error_t decode_message(SrsRtmpCommonMessage *msg, SrsRtpCommand **ppacket);
    
    /**
     * 发送并释放媒体数据包
     */
    virtual srs_error_t send_and_free_messages(SrsMediaPacket **msgs, int nb_msgs);
    virtual srs_error_t send_and_free_message(SrsMediaPacket *msg);
    
    /**
     * 设置接收超时
     */
    virtual void set_recv_timeout(srs_utime_t timeout);
};
```

## 4. 使用示例

```cpp
// 创建客户端
SrsBasicRtmpClient client("rtmp://127.0.0.1:1935/live/livestream", 3000, 9000);

// 连接
client.connect();

// 播放或推流
client.play(128);
// 或
client.publish(128);

// 处理消息...

// 关闭
client.close();
```

## 5. 设计要点

- **分层设计**：TCP传输层 + RTMP协议层分离
- **简洁API**：封装复杂的RTMP协议细节
- **资源管理**：自动管理底层资源生命周期

## 6. 工程参考

- RTMP客户端是拉流和推流的基础组件
- 简洁API设计值得借鉴

---

*关联文档：[02_RTMP协议栈.md](02_RTMP协议栈.md)*
*对应源码文件：`src/protocol/srs_protocol_rtmp_conn.hpp`, `src/protocol/srs_protocol_rtmp_conn.cpp`*
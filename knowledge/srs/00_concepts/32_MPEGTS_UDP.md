---
tags: ['srs', 'streaming', 'server']
---

# 34 MPEG-TS over UDP

> 对应源码：`src/app/srs_app_mpegts_udp.hpp`

## 1. 模块概述

MPEG-TS over UDP 模块支持通过 UDP 协议接收和发送 MPEG-TS 流。

## 2. 核心类

### SrsMpegtsOverUDP

UDP 接收 MPEG-TS：

```cpp
class SrsMpegtsOverUDP {
private:
    SrsUdpListener *listener_;    // UDP 监听器
    SrsMpegtsQueue *queue_;      // TS 队列
    
public:
    // 初始化
    srs_error_t initialize(SrsConfDirective *c);
    
    // 开始接收
    srs_error_t start();
    
    // 停止接收
    void stop();
    
    // 获取队列
    SrsMpegtsQueue* queue();
};
```

### SrsUdpCasterListener

UDP 监听器：

```cpp
class SrsUdpCasterListener : public ISrsUdpHandler {
private:
    SrsMpegtsOverUDP *caster_;
    srs_netfd_t fd_;
    
public:
    srs_error_t on_udp_packet(srs_netfd_t fd, 
                               sockaddr_in *from, 
                               char *buf, 
                               int nb_buf);
};
```

### SrsMpegtsQueue

MPEG-TS 队列：

```cpp
class SrsMpegtsQueue {
private:
    std::deque<SrsMpegtsPacket*> queue_;  // 包队列
    size_t max_size_;                      // 最大队列数
    
public:
    // 入队
    srs_error_t enqueue(SrsMpegtsPacket *pkt);
    
    // 出队
    SrsMpegtsPacket* dequeue();
    
    // 队列大小
    size_t size();
    
    // 清空队列
    void clear();
};
```

## 3. 使用场景

- 卫星接收卡输出
- 摄像机 UDP 输出
- 电视信号接收

## 4. 配置示例

```nginx
# conf/full.conf
mpegts {
    # UDP 接收
    udp {
        # 是否启用
        enabled on;
        # 监听地址
        listen 0.0.0.0:10000;
        # 队列大小
        queue_size 1024;
    }
}
```

---

*对应源码文件：srs_app_mpegts_udp.hpp*

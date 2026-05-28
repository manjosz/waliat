---
tags: ['srs', 'streaming', 'server']
---

# 64 RTP打包器

> 对应源码：`src/protocol/srs_protocol_rtp.hpp` / `srs_protocol_rtp.cpp`

## 1. 模块概述

Protocol层RTP视频打包器，负责将视频NALU打包成RTP数据包，支持STAP-A和FU-A两种打包模式。

## 2. 依赖关系

```
srs_protocol_rtp.hpp
  ├── srs_core.hpp
  ├── srs_kernel_codec.hpp
  ├── srs_kernel_flv.hpp
  ├── srs_kernel_rtc_rtp.hpp
  └── <vector>
```

## 3. SrsRtpVideoBuilder（RTP视频打包器）

```cpp
class SrsRtpVideoBuilder {
private:
    uint16_t video_sequence_;      // RTP序列号
    uint32_t video_ssrc_;          // SSRC
    uint8_t video_payload_type_;   // payload类型
    SrsFormat *format_;            // 格式接口

public:
    /**
     * 初始化打包器
     * @param format 格式接口
     * @param ssrc 同步源标识符
     * @param payload_type payload类型
     */
    srs_error_t initialize(SrsFormat *format, uint32_t ssrc, uint8_t payload_type);
    
    /**
     * 打包STAP-A（聚合包）
     * @param msg 媒体包
     * @param pkt 输出RTP包
     */
    srs_error_t package_stap_a(SrsMediaPacket *msg, SrsRtpPacket *pkt);
    
    /**
     * 打包多个NALU
     * @param msg 媒体包
     * @param samples NALU样本列表
     * @param pkts 输出RTP包列表
     */
    srs_error_t package_nalus(SrsMediaPacket *msg, const std::vector<SrsNaluSample *> &samples, 
                              std::vector<SrsRtpPacket *> &pkts);
    
    /**
     * 打包单个NALU
     * @param msg 媒体包
     * @param sample NALU样本
     * @param pkts 输出RTP包列表
     */
    srs_error_t package_single_nalu(SrsMediaPacket *msg, SrsNaluSample *sample, 
                                    std::vector<SrsRtpPacket *> &pkts);
    
    /**
     * 打包FU-A（分片包）
     * @param msg 媒体包
     * @param sample NALU样本
     * @param fu_payload_size FU payload大小
     * @param pkts 输出RTP包列表
     */
    srs_error_t package_fu_a(SrsMediaPacket *msg, SrsNaluSample *sample, 
                             int fu_payload_size, std::vector<SrsRtpPacket *> &pkts);
};
```

## 4. RTP打包模式

| 模式 | 适用场景 | 说明 |
|------|---------|------|
| STAP-A | 多个小NALU合并 | 将多个小NALU打包成一个RTP包 |
| Single NALU | 单个NALU | NALU长度小于MTU，直接封装 |
| FU-A | 大NALU分片 | NALU长度超过MTU，分片传输 |

## 5. 设计要点

- **灵活打包**：支持多种RTP打包模式
- **WebRTC兼容**：符合WebRTC视频RTP规范
- **序列号管理**：自动递增RTP序列号

## 6. 工程参考

- RTP打包是WebRTC视频传输的核心组件
- 多种打包模式支持适应不同网络条件

---

*关联文档：[13_RTP_RTC队列与TS.md](../02_kernel/13_RTP_RTC队列与TS.md)*
*对应源码文件：`src/protocol/srs_protocol_rtp.hpp`, `src/protocol/srs_protocol_rtp.cpp`*
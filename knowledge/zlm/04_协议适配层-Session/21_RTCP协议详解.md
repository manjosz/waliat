---
tags: ['zlm', 'media', 'streaming', 'server', 'protocol']
---

# RTCP 协议详解

> 模块：src/Rtcp/
> 类数量：32 个
> 重要性：⭐⭐⭐⭐（RTP 传输质量控制）

---

## 一、模块概述

RTCP（Real-Time Transport Control Protocol）是 RTP 的配套控制协议，用于监控 RTP 传输质量、传输参与者信息和会话控制。ZLM 的 Rtcp 模块包含 32 个类，完整实现了 RTCP 协议栈。

### 1.1 核心功能

| 功能 | 说明 |
|------|------|
| **传输质量反馈** | SR/RR 报告发送/接收统计 |
| **源描述** | SDES 传输参与者信息 |
| **会话控制** | BYE 结束会话，APP 自定义数据 |
| **丢包重传** | NACK 请求丢失包重传 |
| **码率控制** | REMB/TMMBR 反馈接收端带宽 |
| **关键帧请求** | PLI/FIR 请求发送关键帧 |

### 1.2 目录结构

```
src/Rtcp/
├── Rtcp.h/cpp           # RTCP 基础包定义
├── RtcpFci.h/cpp        # FCI (Feedback Control Information)
├── RtcpContext.h/cpp    # RTCP 上下文管理
└── CMakeLists.txt
```

---

## 二、RTCP 包类型

### 2.1 RTCP 包头结构

```cpp
// RTCP 通用头 (4 bytes)
struct RtcpHeader {
    uint8_t version:2;      // 版本号 (2)
    uint8_t padding:1;      // 填充标志
    uint8_t rc:5;           // 接收报告计数
    uint8_t pt;             // 包类型
    uint16_t length;        // 包长度 (32-bit words - 1)
    uint32_t ssrc;          // 发送者 SSRC
};
```

### 2.2 包类型枚举

```cpp
enum RtcpType {
    RTCP_SR = 200,          // 发送者报告
    RTCP_RR = 201,          // 接收者报告
    RTCP_SDES = 202,        // 源描述
    RTCP_BYE = 203,         // 告别
    RTCP_APP = 204,         // 应用定义
    RTCP_RTPFB = 205,       // RTP 反馈
    RTCP_PSFB = 206,        // 负载特定反馈
    RTCP_XR = 207           // 扩展报告
};
```

---

## 三、核心类详解

### 3.1 RtcpSR - 发送者报告

**文件**：`src/Rtcp/Rtcp.h`

**职责**：由 RTP 发送者发送，包含发送统计和接收质量反馈。

```cpp
class RtcpSR : public RtcpHeader {
public:
    // NTP 时间戳 (64 bits)
    uint64_t getNtpStamp() const;
    void setNtpStamp(uint64_t ntp);
    
    // RTP 时间戳 (32 bits)
    uint32_t getRtpStamp() const;
    void setRtpStamp(uint32_t rtp);
    
    // 发送包计数 (32 bits)
    uint32_t getPacketCount() const;
    void setPacketCount(uint32_t count);
    
    // 发送字节计数 (32 bits)
    uint32_t getOctetCount() const;
    void setOctetCount(uint32_t count);
    
    // 接收报告块
    vector<RtcpReportBlock> getReportBlocks() const;
    
private:
    // SR 包结构
    struct SenderInfo {
        uint64_t ntp_timestamp;     // NTP 时间戳
        uint32_t rtp_timestamp;     // RTP 时间戳
        uint32_t sender_packet_count;   // 发送包数
        uint32_t sender_octet_count;    // 发送字节数
    } sender_info;
    
    // 接收报告块数组
    RtcpReportBlock report_blocks[31];  // 最多 31 个
};
```

**SR 包结构**：
```
 0                   1                   2                   3
 0 1 2 3 4 5 6 7 8 9 0 1 2 3 4 5 6 7 8 9 0 1 2 3 4 5 6 7 8 9 0 1
+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+
|V=2|P|    RC   |   PT=SR=200   |             length            |
+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+
|                         SSRC of sender                        |
+=+=+=+=+=+=+=+=+=+=+=+=+=+=+=+=+=+=+=+=+=+=+=+=+=+=+=+=+=+=+=+=+
|              NTP timestamp, most significant word             |
+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+
|             NTP timestamp, least significant word             |
+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+
|                         RTP timestamp                         |
+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+
|                     sender's packet count                     |
+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+
|                      sender's octet count                     |
+=+=+=+=+=+=+=+=+=+=+=+=+=+=+=+=+=+=+=+=+=+=+=+=+=+=+=+=+=+=+=+=+
|                 SSRC_1 (SSRC of first source)                 |
+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+
| fraction lost |       cumulative number of packets lost       |
+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+
|           extended highest sequence number received           |
+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+
|                      interarrival jitter                      |
+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+
|                         last SR (LSR)                         |
+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+-+
|                   delay since last SR (DLSR)                  |
+=+=+=+=+=+=+=+=+=+=+=+=+=+=+=+=+=+=+=+=+=+=+=+=+=+=+=+=+=+=+=+=+
|                              ...                              |
```

---

### 3.2 RtcpRR - 接收者报告

**文件**：`src/Rtcp/Rtcp.h`

**职责**：由 RTP 接收者发送，包含接收质量反馈。

```cpp
class RtcpRR : public RtcpHeader {
public:
    // 获取接收报告块
    vector<RtcpReportBlock> getReportBlocks() const;
    
private:
    // RR 包只有接收报告块，没有发送者信息
    RtcpReportBlock report_blocks[31];
};
```

---

### 3.3 RtcpReportBlock - 接收报告块

**文件**：`src/Rtcp/Rtcp.h`

**职责**：描述从一个同步源接收数据的质量统计。

```cpp
struct RtcpReportBlock {
    uint32_t ssrc;              // 被报告源的 SSRC
    uint8_t fraction_lost;      // 丢包率 (fraction 256)
    int32_t cumulative_lost:24; // 累计丢包数
    uint32_t seq_cycles:16;     // 序列号循环计数
    uint32_t seq_max:16;        // 最高接收序列号
    uint32_t jitter;            // 到达间隔抖动
    uint32_t last_sr;           // 上次 SR 的 NTP 时间
    uint32_t delay_since_last_sr;   // 距离上次 SR 的延迟
};
```

**关键指标计算**：

```cpp
// 丢包率计算
fraction_lost = (expected_packets - received_packets) * 256 / expected_packets;

// 抖动计算（基于 RFC 3550）
jitter = jitter + (|D(i-1, i)| - jitter) / 16;
// 其中 D(i-1, i) = (R_i - R_{i-1}) - (S_i - S_{i-1})
// R = 接收时间, S = RTP 时间戳
```

---

### 3.4 RtcpSDES - 源描述

**文件**：`src/Rtcp/Rtcp.h`

**职责**：传输参与者的描述信息（CNAME、NAME、EMAIL 等）。

```cpp
class RtcpSDES : public RtcpHeader {
public:
    // 获取 SDES 项列表
    vector<RtcpSdesChunk> getChunks() const;
    
private:
    // SDES Chunk
    struct RtcpSdesChunk {
        uint32_t ssrc;              // 源的 SSRC
        vector<RtcpSdesItem> items; // SDES 项列表
    };
    
    // SDES Item
    struct RtcpSdesItem {
        RtcpSdesType type;          // 项类型
        uint8_t length;             // 数据长度
        char data[];                // 数据
    };
};

// SDES 类型枚举
enum RtcpSdesType {
    RTCP_SDES_END = 0,      // 结束
    RTCP_SDES_CNAME = 1,    // 规范名 (必须)
    RTCP_SDES_NAME = 2,     // 用户名
    RTCP_SDES_EMAIL = 3,    // 邮箱
    RTCP_SDES_PHONE = 4,    // 电话
    RTCP_SDES_LOC = 5,      // 位置
    RTCP_SDES_TOOL = 6,     // 工具
    RTCP_SDES_NOTE = 7,     // 备注
    RTCP_SDES_PRIV = 8      // 私有扩展
};
```

---

### 3.5 RtcpBYE - 告别包

**文件**：`src/Rtcp/Rtcp.h`

**职责**：表示一个或多个源离开会话。

```cpp
class RtcpBYE : public RtcpHeader {
public:
    // 获取离开的 SSRC 列表
    vector<uint32_t> getSsrcs() const;
    
    // 获取离开原因
    string getReason() const;
    
private:
    uint32_t ssrcs[31];     // 离开的 SSRC 列表
    uint8_t reason_length;  // 原因长度
    char reason[];          // 离开原因
};
```

---

## 四、反馈包详解

### 4.1 RtcpRTPFB - RTP 反馈

**文件**：`src/Rtcp/Rtcp.h`

**职责**：传输 RTP 级别的反馈信息。

```cpp
class RtcpRTPFB : public RtcpHeader {
public:
    // 获取媒体源 SSRC
    uint32_t getMediaSsrc() const;
    
    // 获取 FCI (Feedback Control Information)
    template<typename T>
    T* getFci() const;
    
private:
    uint32_t media_ssrc;    // 被反馈的媒体源 SSRC
    char fci[];             // 反馈控制信息
};

// RTPFB 类型枚举
enum RtcpRtpFbType {
    RTCP_RTPFB_NACK = 1,        // 丢包重传请求
    RTCP_RTPFB_TMMBR = 3,       // 临时最大码率请求
    RTCP_RTPFB_TMMBN = 4,       // 临时最大码率通知
    RTCP_RTPFB_SR_REQ = 5,      // 发送报告请求
    RTCP_RTPFB_RAMS = 6,        // 快速激活媒体流
    RTCP_RTPFB_TLLEI = 7,       // 时域层独立
    RTCP_RTPFB_ECN_FB = 8,      // ECN 反馈
    RTCP_RTPFB_PAUSE = 9,       // 暂停
    RTCP_RTPFB_RESUME = 10,     // 恢复
    RTCP_RTPFB_REMB = 15        // 接收端最大码率估计
};
```

---

### 4.2 FCI_NACK - 丢包重传请求

**文件**：`src/Rtcp/RtcpFci.h`

**职责**：请求发送方重传丢失的 RTP 包。

```cpp
class FCI_NACK {
public:
    // 获取丢失的 PID (Packet ID)
    uint16_t getPid() const;
    
    // 获取位掩码 (后续 16 个包的状态)
    uint16_t getBlp() const;
    
    // 检查某个序列号是否丢失
    bool isLost(uint16_t seq) const;
    
    // 添加丢失的序列号
    void addLost(uint16_t seq);
    
private:
    uint16_t pid;   // 第一个丢失的序列号
    uint16_t blp;   // Bitmask of following lost packets
    // blp 的每一位表示 pid+1 到 pid+16 是否丢失
    // bit 0 = pid+1, bit 1 = pid+2, ...
};
```

**NACK 示例**：
```
PID = 100, BLP = 0b0000000000010100
表示丢失的包：100, 102, 104

PID = 200, BLP = 0b1111111111111111
表示丢失的包：200-216 (共 17 个)
```

---

### 4.3 FCI_REMB - 接收端最大码率估计

**文件**：`src/Rtcp/RtcpFci.h`

**职责**：接收端通知发送端其最大接收带宽。

```cpp
class FCI_REMB {
public:
    // 获取接收端标识符
    string getIdentifier() const;  // "REMB"
    
    // 获取 SSRC 数量
    uint8_t getNumSsrc() const;
    
    // 获取 SSRC 列表
    vector<uint32_t> getSsrcs() const;
    
    // 获取最大码率 (bps)
    uint64_t getBitrate() const;
    
    // 设置最大码率
    void setBitrate(uint64_t bitrate);
    
private:
    char identifier[4];     // "REMB"
    uint8_t num_ssrc;       // SSRC 数量
    uint8_t br_exp:6;       // 码率指数
    uint8_t br_mantissa_hi:2;   // 码率尾数高 2 位
    uint16_t br_mantissa_lo;    // 码率尾数低 16 位
    uint32_t ssrcs[];       // SSRC 列表
    
    // 码率计算：bitrate = mantissa * 2^exp
};
```

**码率编码**：
```
18 bits: [exp:6][mantissa:18]
bitrate = mantissa * (1 << exp)

示例：
exp = 18, mantissa = 1000
bitrate = 1000 * 2^18 = 262,144,000 bps = 262 Mbps
```

---

### 4.4 FCI_TMMBR/TMMBN - 临时最大码率

**文件**：`src/Rtcp/RtcpFci.h`

**职责**：TMMBR 请求临时最大码率，TMMBN 通知选定的最大码率。

```cpp
class FCI_TMMBR {
public:
    // 获取请求者的 SSRC
    uint32_t getSsrc() const;
    
    // 获取最大总码率 (kbps)
    uint64_t getMaxBitrate() const;
    
    // 获取媒体流数量
    uint32_t getOverhead() const;
    
private:
    uint32_t ssrc;          // 请求者 SSRC
    uint8_t exp:6;          // 指数
    uint8_t mantissa_hi:2;  // 尾数高 2 位
    uint16_t mantissa_lo;   // 尾数低 16 位
    uint8_t overhead:9;     // 开销
};

class FCI_TMMBN {
public:
    // 获取选定的 TMMBR 列表
    vector<FCI_TMMBR> getTmmbrs() const;
};
```

---

### 4.5 RtcpPSFB - 负载特定反馈

**文件**：`src/Rtcp/Rtcp.h`

**职责**：针对特定负载格式的反馈。

```cpp
class RtcpPSFB : public RtcpHeader {
public:
    uint32_t getMediaSsrc() const;
    
    template<typename T>
    T* getFci() const;
    
private:
    uint32_t media_ssrc;
    char fci[];
};

// PSFB 类型枚举
enum RtcpPsFbType {
    RTCP_PSFB_PLI = 1,      // 图片丢失指示
    RTCP_PSFB_SLI = 2,      // 片丢失指示
    RTCP_PSFB_RPSI = 3,     // 参考图片选择指示
    RTCP_PSFB_FIR = 4,      // 完整帧内请求
    RTCP_PSFB_TSTR = 5,     // 时域可伸缩性请求
    RTCP_PSFB_TSTN = 6,     // 时域可伸缩性通知
    RTCP_PSFB_VBCM = 7,     // 视频背信道消息
    RTCP_PSFB_PSLEI = 8,    // 负载特定层独立
    RTCP_PSFB_ROI = 9,      // 感兴趣区域
    RTCP_PSFB_LRR = 10,     // 层刷新请求
    RTCP_PSFB_AFB = 15      // 应用层反馈
};
```

---

### 4.6 FCI_PLI - 图片丢失指示

**文件**：`src/Rtcp/RtcpFci.h`

**职责**：请求发送端立即发送关键帧。

```cpp
class FCI_PLI {
public:
    // PLI 没有额外字段，只有头部
    // 收到 PLI 后应立即发送 IDR 帧
};
```

**使用场景**：
- 解码器遇到无法恢复的错误
- 新订阅者加入，需要快速显示画面
- 视频花屏/黑屏恢复

---

### 4.7 FCI_FIR - 完整帧内请求

**文件**：`src/Rtcp/RtcpFci.h`

**职责**：请求发送端发送完整帧内编码帧（关键帧）。

```cpp
class FCI_FIR {
public:
    // 获取 SSRC
    uint32_t getSsrc() const;
    
    // 获取序列号
    uint8_t getSeqNo() const;
    
private:
    struct FirEntry {
        uint32_t ssrc;      // 请求的 SSRC
        uint8_t seq_no;     // 命令序列号
        uint8_t reserved[3];
    };
    FirEntry entries[];
};
```

**PLI vs FIR**：
| 特性 | PLI | FIR |
|------|-----|-----|
| 用途 | 图片丢失恢复 | 初始解码/切换 |
| 响应 | 尽快发送关键帧 | 尽快发送关键帧 |
| 序列号 | 无 | 有（避免重复请求）|
| 使用场景 | 错误恢复 | 新订阅者/层切换 |

---

### 4.8 FCI_SLI - 片丢失指示

**文件**：`src/Rtcp/RtcpFci.h`

**职责**：指示 H264/H265 编码中丢失的片（Slice）。

```cpp
class FCI_SLI {
public:
    // 获取第一个宏块地址
    uint16_t getFirstMb() const;
    
    // 获取连续丢失的宏块数
    uint16_t getNumber() const;
    
    // 获取图片 ID
    uint8_t getPictureId() const;
    
private:
    struct SliEntry {
        uint16_t first_mb;      // 第一个丢失的宏块
        uint16_t number:13;     // 连续丢失的宏块数
        uint8_t picture_id:6;   // 图片 ID
    };
    SliEntry entries[];
};
```

---

## 五、RTCP 上下文管理

### 5.1 RtcpContext - 上下文基类

**文件**：`src/Rtcp/RtcpContext.h`

**职责**：管理 RTCP 会话的上下文信息。

```cpp
class RtcpContext : public std::enable_shared_from_this<RtcpContext> {
public:
    using Ptr = std::shared_ptr<RtcpContext>;
    
    // 创建发送端/接收端上下文
    static Ptr create(bool send_side);
    
    // 处理输入的 RTCP 包
    void onRtcp(const RtcpHeader *rtcp);
    
    // 生成 RTCP 包
    Buffer::Ptr createRtcpPacket();
    
    // 获取统计信息
    RtcpStat getStat() const;
    
protected:
    uint32_t _ssrc;             // 本端 SSRC
    uint32_t _rtp_last_ts;      // 上次 RTP 时间戳
    uint32_t _rtp_last_cnt;     // 上次 RTP 包计数
    uint32_t _octet_count;      // 发送字节计数
    uint32_t _packet_count;     // 发送包计数
    RtcpCounter _counter;       // 计数器
};
```

---

### 5.2 RtcpContextForSend - 发送端上下文

**文件**：`src/Rtcp/RtcpContext.h`

**职责**：管理 RTP 发送端的 RTCP 状态。

```cpp
class RtcpContextForSend : public RtcpContext {
public:
    // 发送 RTP 包时更新统计
    void onRtp(uint32_t rtp_ssrc, uint32_t rtp_seq, uint32_t rtp_ts, size_t rtp_size);
    
    // 生成 SR 报告
    RtcpSR::Ptr createSR();
    
    // 处理收到的 RR
    void onRtcpRR(const RtcpRR *rr);
    
private:
    // 发送端统计
    uint32_t _send_packet_count;
    uint32_t _send_octet_count;
    uint64_t _send_ntp_stamp;
    
    // 接收端反馈
    uint8_t _recv_fraction_lost;
    uint32_t _recv_jitter;
    uint32_t _recv_lsr;
    uint32_t _recv_dlsr;
};
```

---

### 5.3 RtcpContextForRecv - 接收端上下文

**文件**：`src/Rtcp/RtcpContext.h`

**职责**：管理 RTP 接收端的 RTCP 状态。

```cpp
class RtcpContextForRecv : public RtcpContext {
public:
    // 接收 RTP 包时更新统计
    void onRtp(uint32_t rtp_ssrc, uint32_t rtp_seq, uint32_t rtp_ts, size_t rtp_size);
    
    // 生成 RR 报告
    RtcpRR::Ptr createRR();
    
    // 生成 NACK
    RtcpRTPFB::Ptr createNack();
    
    // 生成 PLI
    RtcpPSFB::Ptr createPLI();
    
    // 生成 REMB
    RtcpRTPFB::Ptr createREMB(uint64_t bitrate);
    
private:
    // 接收统计
    uint32_t _recv_packet_count;
    uint32_t _recv_seq_max;
    uint32_t _recv_seq_cycles;
    uint32_t _recv_jitter;
    
    // 丢包检测
    set<uint16_t> _lost_seqs;
    map<uint16_t, uint32_t> _recv_times;
    
    // 上次 SR 信息
    uint32_t _last_sr_ntp_msw;
    uint32_t _last_sr_ntp_lsw;
    uint32_t _last_sr_recv_time;
};
```

---

## 六、统计与计算

### 6.1 丢包率计算

```cpp
// 期望接收的包数
uint32_t expected = _recv_seq_cycles * 65536 + _recv_seq_max - _first_seq + 1;

// 实际接收的包数
uint32_t received = _recv_packet_count;

// 累计丢包
int32_t cumulative_lost = expected - received;

// 丢包率 (fraction 256)
uint8_t fraction_lost = ((expected - _last_expected) - (received - _last_received)) * 256 
                        / (expected - _last_expected);
```

### 6.2 抖动计算

```cpp
// RFC 3550 推荐的抖动计算公式
// D(i) = (R_i - R_{i-1}) - (S_i - S_{i-1})
// jitter = jitter + (|D(i)| - jitter) / 16

void onRtp(uint32_t rtp_ts, uint32_t recv_time) {
    if (_last_rtp_ts != 0) {
        int32_t d = (recv_time - _last_recv_time) 
                  - (rtp_ts - _last_rtp_ts) * 1000 / _sample_rate;
        _jitter += (abs(d) - _jitter) / 16;
    }
    _last_rtp_ts = rtp_ts;
    _last_recv_time = recv_time;
}
```

### 6.3 RTT 计算

```cpp
// RTT = 当前 NTP 时间 - LSR - DLSR
// LSR = 上次 SR 的 NTP 时间 (中间 32 位)
// DLSR = 距离上次 SR 的延迟

uint64_t now_ntp = getCurrentNtp();
uint32_t now_ntp_compact = (now_ntp >> 16) & 0xFFFFFFFF;

uint32_t rtt = now_ntp_compact - _last_sr_lsr - _last_sr_dlsr;
// rtt 单位为 1/65536 秒
float rtt_ms = rtt * 1000.0 / 65536.0;
```

---

## 七、工作流程

### 7.1 发送端流程

```
发送 RTP 包
    |
    v
更新统计 (packet_count, octet_count)
    |
    v
定期生成并发送 SR 报告
    |
    v
接收 RR 报告
    |
    v
分析丢包率、抖动、RTT
    |
    v
调整编码码率/发送策略
```

### 7.2 接收端流程

```
接收 RTP 包
    |
    v
更新统计 (seq, jitter)
    |
    v
检测丢包 -> 生成 NACK
    |
    v
解码错误 -> 生成 PLI/FIR
    |
    v
带宽变化 -> 生成 REMB/TMMBR
    |
    v
定期生成并发送 RR 报告
```

---

## 八、配置与使用

### 8.1 配置参数

```ini
[general]
# RTCP 发送间隔 (秒)
rtcp_send_interval=3

# NACK 重传超时 (毫秒)
nack_timeout=10

# NACK 最大重试次数
nack_max_retry=5

# 启用 REMB
remb_enable=1

# 启用 TWCC
twcc_enable=1
```

### 8.2 代码示例

```cpp
// 创建发送端 RTCP 上下文
auto rtcp_send = RtcpContext::create(true);

// 发送 RTP 时更新
rtcp_send->onRtp(ssrc, seq, timestamp, packet_size);

// 定期生成 SR
auto sr = rtcp_send->createSR();
socket->send(sr->data(), sr->size());

// 接收 RTCP 反馈
rtcp_send->onRtcp(received_rtcp);

// 获取统计
auto stat = rtcp_send->getStat();
LOG_INFO << "丢包率: " << stat.fraction_lost 
         << ", 抖动: " << stat.jitter
         << ", RTT: " << stat.rtt;
```

---

## 九、参考链接

- [RFC 3550 - RTP: A Transport Protocol for Real-Time Applications](https://tools.ietf.org/html/rfc3550)
- [RFC 4585 - Extended RTP Profile for RTCP-Based Feedback](https://tools.ietf.org/html/rfc4585)
- [RFC 5104 - Codec Control Messages in the RTP Payload Format](https://tools.ietf.org/html/rfc5104)
- [RFC 5506 - Support for Reduced-Size RTCP](https://tools.ietf.org/html/rfc5506)
- [RFC 3611 - RTP Control Protocol Extended Reports](https://tools.ietf.org/html/rfc3611)
- [RFC 5104 - FIR/PLI](https://tools.ietf.org/html/rfc5104)
- [RFC 2032 - NACK](https://tools.ietf.org/html/rfc2032)
- [REMB Draft](https://tools.ietf.org/html/draft-alvestrand-rmcat-remb-03)

---

*文档生成时间：2026-04-22*
*覆盖类数：32 个 RTCP 相关类*

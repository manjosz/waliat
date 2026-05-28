---
tags: ['srs', 'streaming', 'server']
---

﻿# 213 RTP_RTC队列与TS

> 对应源码：src/kernel/srs_kernel_rtc_rtp.hpp, src/kernel/srs_kernel_rtc_rtcp.hpp, src/kernel/srs_kernel_rtc_queue.hpp, src/kernel/srs_kernel_ts.hpp`n
---

# 62 RTP/RTCP

> 对应源码：`src/kernel/srs_kernel_rtc_rtp.hpp` / `src/kernel/srs_kernel_rtc_rtcp.hpp`

## 1. 模块概述

WebRTC RTP/RTCP协议实现模块。RTP模块（`srs_kernel_rtc_rtp.hpp`）实现了RTP头部解析、RTP扩展（TWCC等）和多种Payload封装格式（H.264/H.265 FU-A分片）；RTCP模块（`srs_kernel_rtc_rtcp.hpp`）实现了SR/RR/NACK/PLI/TWCC/XR等RTCP报文。

## 2. RTP体系（srs_kernel_rtc_rtp.hpp）

### SrsRtpExtensionTypes（RTP扩展类型注册表）

- **文件位置**: `srs_kernel_rtc_rtp.hpp:126`
- **职责**: 管理RTP扩展ID到类型的映射
- **关键成员**: `std::map<uint8_t, std::string> types_`

### SrsRtpExtensionTwcc（TWCC扩展）

- **文件位置**: `srs_kernel_rtc_rtp.hpp:148`
- **职责**: Transport-Wide Congestion Control扩展解析

### SrsRtpExtensionOneByte（单字节RTP扩展）

- **文件位置**: `srs_kernel_rtc_rtp.hpp:173`

### SrsRtpExtensions（RTP扩展集合）

- **文件位置**: `srs_kernel_rtc_rtp.hpp:198
- **职责**: 管理RTP包的所有扩展

### SrsRtpHeader（RTP头部）

- **文件位置**: `srs_kernel_rtc_rtp.hpp:239`
- **职责**: RTP固定头部解析（12字节+CSRC+扩展）
- **关键成员**: 包含V/P/X/CC/M/PT/SequenceNumber/Timestamp/SSRC/CSRC列表等标准RTP头部字段

### ISrsRtpPayloader（RTP Payload封装接口）

- **文件位置**: `srs_kernel_rtc_rtp.hpp:288
- **继承**: `ISrsCodec`
- **职责**: 将NALU数据封装为RTP Payload的抽象接口

### SrsRtpPacket（RTP包）

- **文件位置**: `srs_kernel_rtc_rtp.hpp:323
- **关键成员**: `SrsRtpHeader header_`、`ISrsRtpPayloader *payload_`、`SrsRtpExtensions *extensions_`

### Payload实现类

| 类名 | 文件位置 | 职责 |
|:---|:---|:---|
| `SrsRtpRawPayload` | 行405 | 原始数据（不分片） |
| `SrsRtpRawNALUs` | 行429 | 原始NALU列表 |
| `SrsRtpSTAPPayload` | 行457 | H.264 STAP-A聚合包 |
| `SrsRtpFUAPayload` | 行483 | H.264 FU-A分片（旧版） |
| `SrsRtpFUAPayload2` | 行509 | H.264 FU-A分片（新版） |
| `SrsRtpSTAPPayloadHevc` | 行533 | H.265 STAP-A聚合包 |
| `SrsRtpFUAPayloadHevc` | 行558 | H.265 FU-A分片 |
| `SrsRtpFUAPayloadHevc2` | 行582 | H.265 FU-A分片（新版） |

## 3. RTCP体系（srs_kernel_rtc_rtcp.hpp）

### SrsRtcpCommon（RTCP基础类）

- **文件位置**: `srs_kernel_rtc_rtcp.hpp:64`
- **继承**: `ISrsCodec`
- **职责**: 所有RTCP报文的公共基类

### 具体RTCP报文类

| 类名 | 继承 | 文件位置 | 职责 |
|:---|:---|:---|:---|
| `SrsRtcpApp` | SrsRtcpCommon | 行97 | APP报文 |
| `SrsRtcpSR` | SrsRtcpCommon | 行145 | Sender Report（发送端报告） |
| `SrsRtcpRR` | SrsRtcpCommon | 行176 | Receiver Report（接收端报告） |
| `SrsRtcpFbCommon` | SrsRtcpCommon | 行214 | Feedback公共基类 |
| `SrsRtcpTWCC` | SrsRtcpFbCommon | 行274 | Transport-Wide CC反馈 |
| `SrsRtcpNack` | SrsRtcpFbCommon | 行339 | NACK重传请求 |
| `SrsRtcpPli` | SrsRtcpFbCommon | 行365 | Picture Loss Indication |
| `SrsRtcpSli` | SrsRtcpFbCommon | 行378 | Slice Loss Indication |
| `SrsRtcpRpsi` | SrsRtcpFbCommon | 行396 | Reference Picture Selection Indication |
| `SrsRtcpXr` | SrsRtcpFbCommon | 行415 | Extended Report |
| `SrsRtcpCompound` | ISrsCodec | 行428 | RTCP复合包（包含多个RTCP报文） |

### 继承关系

```
ISrsCodec
  └── SrsRtcpCommon
        ├── SrsRtcpApp
        ├── SrsRtcpSR
        ├── SrsRtcpRR
        └── SrsRtcpFbCommon
              ├── SrsRtcpTWCC
              ├── SrsRtcpNack
              ├── SrsRtcpPli
              ├── SrsRtcpSli
              ├── SrsRtcpRpsi
              └── SrsRtcpXr

ISrsCodec
  └── SrsRtcpCompound（复合包容器）
```

## 4. 设计要点

- **Payload策略模式**：`ISrsRtpPayloader`接口支持多种分片策略（FU-A/STAP-A/RAW），根据NALU大小动态选择
- **H.264/H.265双协议栈**：每种Payload模式都有H.264和H.265两个版本（如`SrsRtpFUAPayload`/`SrsRtpFUAPayloadHevc`）
- **新旧版本共存**：FU-A存在`SrsRtpFUAPayload`和`SrsRtpFUAPayload2`两个版本，体现了渐进式重构
- **RTCP复合包**：`SrsRtcpCompound`支持将多个RTCP报文打包发送（标准要求）
- **TWCC内置支持**：RTP扩展和RTCP Feedback都包含TWCC实现，支持基于发送端的拥塞控制

## 5. 工程参考

- **Payload策略模式**值得借鉴，可设计统一的Payload接口支持多种分片策略
- **H.264/H.265双栈**的代码结构可作为参考，但建议用模板减少重复代码
- 新旧版本共存的问题说明应尽早规划好接口，避免后期兼容性负担

---

*关联文档：[59_码率统计.md](59_码率统计.md)、[63_RTC_TS.md](63_RTC_TS.md)*
*对应源码文件：`src/kernel/srs_kernel_rtc_rtp.hpp`, `src/kernel/srs_kernel_rtc_rtcp.hpp`*


---

# 63 RTC队列与TS

> 对应源码：`src/kernel/srs_kernel_rtc_queue.hpp` / `src/kernel/srs_kernel_ts.hpp`

## 1. 模块概述

RTC接收队列与MPEG-TS解析模块。`srs_kernel_rtc_queue.hpp`实现了基于Ring Buffer的RTP包接收队列和NACK重传管理；`srs_kernel_ts.hpp`实现了完整的MPEG-TS流解析体系，包括PAT/PMT/PSI/PES解析和TS转封装器。

## 2. RTP接收队列（srs_kernel_rtc_queue.hpp）

### SrsRtpRingBuffer（RTP环形缓冲区）

- **文件位置**: `srs_kernel_rtc_queue.hpp:31`
- **职责**: 存储已接收的RTP包，检测丢包并生成NACK范围
- **关键成员**:
  - `uint16_t capacity_` — 环形缓冲区容量
  - `SrsRtpPacket **queue_` — RTP包指针数组
  - `uint64_t nn_seq_flip_backs_` — uint16翻转计数（用于扩展最高序列号）
  - `bool initialized_` — 是否已初始化
  - `uint16_t begin_` / `end_` — 起始/结束迭代器
- **关键方法**:
  - `bool empty()` / `int size()` — 判空/大小
  - `void advance_to(uint16_t seq)` — 移动低水位到指定seq
  - `void set(uint16_t at, SrsRtpPacket *pkt)` / `void remove(uint16_t at)` — 设置/移除包
  - `uint32_t get_extended_highest_sequence()` — 获取扩展最高序列号（处理uint16翻转）
  - `bool update(uint16_t seq, uint16_t &nack_first, uint16_t &nack_last)` — 更新序列号，返回NACK范围
  - `SrsRtpPacket *at(uint16_t seq)` — 按seq获取包
  - `void clear_histroy(uint16_t seq)` / `clear_all_histroy()` — 清理历史数据

**工作原理**：使用uint16_t作为索引存储RTP包，当收到新包时调用`update()`，如果序列号不连续则计算NACK范围。`nn_seq_flip_backs_`记录uint16翻转次数以支持扩展序列号。

### SrsNackOption（NACK配置选项）

- **文件位置**: `srs_kernel_rtc_queue.hpp:83`
- **职责**: NACK重传策略的参数配置
- **关键成员**:
  - `int max_count_` — 最大NACK请求次数
  - `srs_utime_t max_alive_time_` — NACK最大存活时间
  - `srs_utime_t first_nack_interval_` — 首次NACK间隔
  - `srs_utime_t nack_interval_` — 常规NACK间隔
  - `srs_utime_t max_nack_interval_` / `min_nack_interval_` — NACK间隔上下限
  - `srs_utime_t nack_check_interval_` — NACK检查间隔

### SrsRtpNackInfo（NACK信息）

- **文件位置**: `srs_kernel_rtc_queue.hpp:96`
- **职责**: 单个seq的NACK状态跟踪
- **关键成员**:
  - `srs_utime_t generate_time_` — NACK生成时间
  - `srs_utime_t pre_req_nack_time_` — 上次请求NACK时间
  - `int req_nack_count_` — 已请求NACK次数

### SrsRtpNackForReceiver（接收端NACK管理器）

- **文件位置**: `srs_kernel_rtc_queue.hpp:107`
- **职责**: 管理接收端的NACK队列，控制重传频率和超时
- **关键成员**:
  - `std::map<uint16_t, SrsRtpNackInfo, SrsSeqCompareLess> queue_` — NACK队列（seq有序）
  - `size_t max_queue_size_` — 队列最大大小
  - `SrsRingBuffer *rtp_` — 关联的RTP环形缓冲区
  - `SrsNackOption opts_` — NACK配置选项
  - `int rtt_` — 往返时间
- **关键方法**:
  - `void insert(uint16_t first, uint16_t last)` — 插入NACK范围
  - `void remove(uint16_t seq)` — 收到包后移除NACK
  - `SrsRtpNackInfo *find(uint16_t seq)` — 查找NACK信息
  - `void get_nack_seqs(SrsRtcpNack &seqs, uint32_t &timeout_nacks)` — 获取需要重传的seq列表
  - `void update_rtt(int rtt)` — 更新RTT

## 3. MPEG-TS体系（srs_kernel_ts.hpp）

### 枚举定义

**SrsTsPid**（TS PID）：`PAT_PID=0x0000`, `CAT_PID=0x0001`, `TSDT_PID=0x0002`, `NIT_PID=0x0010`, `SDT_PID=0x0011`, `EIT_PID=0x0012`等。

**SrsTsScrambled**（加扰方式）：`Disabled`, `Even`, `Odd`, `Reserved`。

**SrsTsAdaptationFieldType**：`Reserved`, `OnlyAdaptation`, `OnlyPayload`, `AdaptationAndPayload`。

**SrsTsStream**（流类型）：涵盖H.264/H.265/AAC/MP3/Opus/MPEG-2/MPEG-4等约40种流类型。

**SrsTsPESStreamId**（PES流ID）：定义音频/视频/私有流1/私有流2等PES流标识。

**SrsTsPsiId**（PSI表ID）：`PAT_TID=0x00`, `PMT_TID=0x02`等。

### 核心类

| 类名 | 文件位置 | 职责 |
|:---|:---|:---|
| `SrsTsChannel` | 行140 | TS通道信息（PID→流类型/PCR/流关联的映射） |
| `SrsTsMessage` | 行212 | TS消息（一个完整的PES包） |
| `ISrsTsHandler` | 行281 | TS消息处理回调接口 |
| `SrsTsContext` | 行295 | TS解析上下文（PAT/PMT表管理、通道映射） |
| `SrsTsPacket` | 行358 | TS包解析（188字节固定包结构） |
| `SrsTsAdaptationField` | 行462 | 适配字段解析 |
| `SrsMpegPES` | 行763 | MPEG PES包解析 |
| `SrsTsPayload` | 行745 | TS Payload基类 |
| `SrsTsPayloadPES` | 行1037 | PES Payload（音视频数据） |
| `SrsTsPayloadPSI` | 行1056 | PSI Payload基类 |
| `SrsTsPayloadPAT` | 行1145 | PAT表解析 |
| `SrsTsPayloadPMTESInfo` | 行1194 | PMT中的ES信息 |
| `SrsTsPayloadPMT` | 行1233 | PMT表解析 |
| `SrsTsContextWriter` | 行1299 | TS写入上下文 |
| `SrsTsTransmuxer` | 行1382 | TS转封装器（RTMP→TS） |
| `SrsTsMessageCache` | 行1357 | TS消息缓存 |
| `SrsEncFileWriter` | 行1333 | 加密文件写入器 |

### 继承关系

```
ISrsCodec
  ├── SrsTsPayload
  │     ├── SrsTsPayloadPES（PES音视频数据）
  │     └── SrsTsPayloadPSI（PSI表基类）
  │           └── SrsTsPayloadPAT / SrsTsPayloadPMT

ISrsTsHandler
  ├── ISrsPsMessageHandler（PS消息处理）

SrsTsContext（管理PAT/PMT表和通道映射）
```

## 4. 设计要点

- **Ring Buffer高效丢包检测**：`SrsRtpRingBuffer`使用固定大小数组+uint16索引，O(1)的包存取和O(n)的丢包检测
- **NACK策略可配置**：`SrsNackOption`暴露了所有关键参数（间隔、最大次数、超时），允许运行时调优
- **自适应NACK间隔**：根据RTT动态调整NACK请求频率，避免拥塞网络
- **完整的TS协议栈**：PAT→PMT→PES的三层解析，支持HLS和MPEG-TS UDP推流
- **PS与TS复用**：PS模块（`srs_kernel_ps.hpp`）复用TS模块的类型定义，统一了流类型体系

## 5. 工程参考

- **Ring Buffer + NACK**是WebRTC接收端的经典实现，可直接参考
- **NACK策略参数化**设计使得线上调优更加灵活
- **TS转封装**是HLS录制和MPEG-TS输出的核心，应实现类似功能

---

*关联文档：[52_编解码器.md](52_编解码器.md)、[59_码率统计.md](59_码率统计.md)、[60_MP4_PS封装.md](60_MP4_PS封装.md)、[62_RTP_RTCP.md](62_RTP_RTCP.md)*
*对应源码文件：`src/kernel/srs_kernel_rtc_queue.hpp`, `src/kernel/srs_kernel_ts.hpp`*

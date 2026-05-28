---
tags: ['srs', 'streaming', 'server']
---

# 56 FLV封装

> 对应源码：`src/kernel/srs_kernel_flv.hpp`

## 1. 模块概述

FLV封装与RTMP消息定义模块，定义了FLV格式的读写编解码器（Transmuxer/Decoder）、RTMP消息头（SrsMessageHeader）、RTMP通用消息（SrsRtmpCommonMessage），以及RTMP协议层的全套常量宏（消息类型、Chunk Stream ID、扩展时间戳）和全局辅助函数。

## 2. 常量与宏

### FLV格式常量

```cpp
#define SRS_FLV_TAG_HEADER_SIZE 11     // FLV Tag头固定大小（11字节）
#define SRS_FLV_PREVIOUS_TAG_SIZE 4    // PreviousTagSize字段大小（4字节）
```

### RTMP消息类型（Message Type）

协议控制消息（ID 1-7，RTMP Chunk Stream协议使用）：

| 宏名 | 值 | 说明 |
|:---|:---|:---|
| `RTMP_MSG_SetChunkSize` | 0x01 | 设置块大小 |
| `RTMP_MSG_AbortMessage` | 0x02 | 中止消息 |
| `RTMP_MSG_Acknowledgement` | 0x03 | 确认应答 |
| `RTMP_MSG_UserControlMessage` | 0x04 | 用户控制消息 |
| `RTMP_MSG_WindowAcknowledgementSize` | 0x05 | 窗口确认大小 |
| `RTMP_MSG_SetPeerBandwidth` | 0x06 | 设置对端带宽 |
| `RTMP_MSG_EdgeAndOriginServerCommand` | 0x07 | 边缘/源站命令 |

用户层消息：

| 宏名 | 值 | 说明 |
|:---|:---|:---|
| `RTMP_MSG_AudioMessage` | 0x08 | 音频消息 |
| `RTMP_MSG_VideoMessage` | 0x09 | 视频消息 |
| `RTMP_MSG_AMF3DataMessage` | 0x0F | AMF3数据消息 |
| `RTMP_MSG_AMF3SharedObject` | 0x10 | AMF3共享对象 |
| `RTMP_MSG_AMF3CommandMessage` | 0x11 | AMF3命令消息 |
| `RTMP_MSG_AMF0DataMessage` | 0x12 | AMF0数据消息 |
| `RTMP_MSG_AMF0SharedObject` | 0x13 | AMF0共享对象 |
| `RTMP_MSG_AMF0CommandMessage` | 0x14 | AMF0命令消息 |
| `RTMP_MSG_AggregateMessage` | 0x16 | 聚合消息 |

### RTMP Chunk Stream ID

| 宏名 | 值 | 用途 |
|:---|:---|:---|
| `RTMP_CID_ProtocolControl` | 0x02 | 协议控制消息 |
| `RTMP_CID_OverConnection` | 0x03 | 连接级别AMF命令（NetConnection） |
| `RTMP_CID_OverConnection2` | 0x04 | 连接级别中间态（如onStatus） |
| `RTMP_CID_OverStream` | 0x05 | 流级别AMF命令（NetStream） |
| `RTMP_CID_OverStream2` | 0x08 | 流级别中间态（如play mp4） |
| `RTMP_CID_Video` | 0x06 | 视频流 |
| `RTMP_CID_Audio` | 0x07 | 音频流 |

### 扩展时间戳

```cpp
#define RTMP_EXTENDED_TIMESTAMP 0xFFFFFF  // 超过此值必须使用扩展时间戳
```

## 3. 类与接口清单

### SrsMessageHeader

- **文件位置**: `srs_kernel_flv.hpp:134`
- **职责**: RTMP 4.1 消息头，表示消息的元数据
- **关键成员**:
  - `int32_t timestamp_delta_` — 时间戳增量（3字节，仅解码时使用）
  - `int32_t payload_length_` — 负载长度（3字节，大端）
  - `int8_t message_type_` — 消息类型（1字节）
  - `int32_t stream_id_` — 流ID（4字节，小端）
  - `int64_t timestamp_` — 绝对时间戳（4字节，大端，用64位防止抖动和HLS场景溢出）
- **关键方法**:
  - `bool is_audio()` / `is_video()` — 判断音视频类型
  - `bool is_amf0_command()` / `is_amf0_data()` / `is_amf3_command()` / `is_amf3_data()` — 判断AMF消息类型
  - `bool is_window_ackledgement_size()` / `is_ackledgement()` / `is_set_chunk_size()` / `is_user_control_message()` / `is_set_peer_bandwidth()` / `is_aggregate()` — 判断协议控制消息类型
  - `void initialize_amf0_script(int size, int stream)` — 初始化AMF0脚本头
  - `void initialize_audio(int size, uint32_t time, int stream)` — 初始化音频消息头
  - `void initialize_video(int size, uint32_t time, int stream)` — 初始化视频消息头

### SrsRtmpCommonMessage

- **文件位置**: `srs_kernel_flv.hpp:192`
- **职责**: 原始RTMP消息对象，面向字节流，与上层`SrsMediaPacket`通过`to_msg()`转换
- **关键成员**:
  - `SrsMessageHeader header_` — 消息头
  - `SrsSharedPtr<SrsMemoryBlock> payload_` — 消息负载（共享指针管理的内存块）
- **关键方法**:
  - `char* payload()` — 向后兼容的payload访问器（内联，返回`payload_->payload()`或NULL）
  - `int size()` — 向后兼容的大小访问器（内联，返回`payload_->size()`或0）
  - `void create_payload(int size)` — 分配指定大小的payload
  - `srs_error_t create(SrsMessageHeader *pheader, char *body, int size)` — 从header和body创建消息
  - `void to_msg(SrsMediaPacket *msg)` — 转换为共享指针消息

### SrsFlvTransmuxer

- **文件位置**: `srs_kernel_flv.hpp:227`
- **职责**: RTMP包转封装为FLV流，支持批量写入优化
- **关键成员**:
  - `bool has_audio_` / `has_video_` — 是否包含音频/视频
  - `bool drop_if_not_match_` — FLV头不匹配时是否丢弃
  - `ISrsWriter *writer_` — 底层写入器
  - `char tag_header_[11]` — Tag头缓存
  - `int nb_tag_headers_; char *tag_headers_` — 缓存的Tag头（批量写入用）
  - `int nb_ppts_; char *ppts_` — 缓存的PreviousTagSize（批量写入用）
  - `int nb_iovss_cache_; iovec *iovss_cache_` — 缓存的iovec数组（批量写入用）
- **关键方法**:
  - `srs_error_t initialize(ISrsWriter *fw)` — 初始化底层写入器
  - `void set_drop_if_not_match(bool v)` / `bool drop_if_not_match()` — 丢弃策略
  - `srs_error_t write_header(bool, bool)` / `srs_error_t write_header(char[9])` — 写FLV头（9+4=13字节）
  - `srs_error_t write_metadata(char type, char *data, int size)` — 写元数据
  - `srs_error_t write_audio(int64_t timestamp, char *data, int size)` — 写音频包
  - `srs_error_t write_video(int64_t timestamp, char *data, int size)` — 写视频包
  - `static int size_tag(int data_size)` — 计算Tag总大小（含头+体+PreviousTagSize）
  - `srs_error_t write_tags(SrsMediaPacket **msgs, int count)` — 批量写Tags（使用iovec优化）
  - `void cache_metadata/audio/video/pts(...)` — 缓存方法（批量写入的内部辅助）
  - `srs_error_t write_tag(...)` — 写入单个Tag

### SrsFlvDecoder

- **文件位置**: `srs_kernel_flv.hpp:302`
- **职责**: FLV文件解码器，顺序读取FLV流
- **关键成员**:
  - `ISrsReader *reader_` — 底层读取器
- **关键方法**:
  - `srs_error_t initialize(ISrsReader *fr)` — 初始化底层读取器
  - `srs_error_t read_header(char header[9])` — 读取FLV头
  - `srs_error_t read_tag_header(char *ptype, int32_t *pdata_size, uint32_t *ptime)` — 读取Tag头信息
  - `srs_error_t read_tag_data(char *data, int32_t size)` — 读取Tag数据
  - `srs_error_t read_previous_tag_size(char previous_tag_size[4])` — 读取PreviousTagSize

### SrsFlvVodStreamDecoder

- **文件位置**: `srs_kernel_flv.hpp:335`
- **职责**: FLV快速解码器（VOD场景），仅解码头和序列头后支持Seek定位
- **关键成员**:
  - `SrsFileReader *reader_` — 底层文件读取器（注意：用`SrsFileReader*`而非`ISrsReader*`，因为需要Seek能力）
- **关键方法**:
  - `srs_error_t initialize(ISrsReader *fr)` — 初始化底层读取器
  - `srs_error_t read_header_ext(char header[13])` — 读取扩展FLV头（9字节头+4字节PreviousTagSize=13字节）
  - `srs_error_t read_sequence_header_summary(int64_t *pstart, int *psize)` — 读取序列头汇总（首个音视频Tag的位置和大小）
  - `srs_error_t seek2(int64_t offset)` — Seek到指定偏移量

### 全局辅助函数

| 函数 | 说明 |
|:---|:---|
| `int srs_rtmp_prefer_cid(SrsFrameType message_type)` | 获取消息类型对应的优先Chunk Stream ID |
| `int srs_rtmp_write_chunk_header(SrsMediaPacket *msg, char *cache, int nb_cache, bool c0)` | 生成RTMP Chunk头 |
| `int srs_chunk_header_c0(...)` | 生成c0格式Chunk头（新Chunk） |
| `int srs_chunk_header_c3(...)` | 生成c3格式Chunk头（续传Chunk） |

## 4. 设计要点

- **Transmuxer而非Encoder**：`SrsFlvTransmuxer`只做协议转换（RTMP→FLV），不做编解码，命名为"Transmuxer"准确反映其职责
- **批量写入优化**：`write_tags()`方法使用iovec数组批量写入多个Tag，减少系统调用次数，提升HTTP-FLV等场景的性能
- **SrsSharedPtr\<SrsMemoryBlock\>**：`SrsRtmpCommonMessage`的payload使用共享指针管理，支持零拷贝的消息转发
- **VOD专用解码器**：`SrsFlvVodStreamDecoder`使用`SrsFileReader*`（支持Seek）而非通用`ISrsReader*`，专门为点播场景优化，可快速跳到指定偏移量

## 5. 工程参考

- **iovec批量写入**模式值得借鉴，在HTTP-FLV/HLS等高吞吐场景下可显著减少系统调用
- **Transmuxer职责分离**的设计清晰：协议转换器不应关心编解码
- **Chunk头缓存**：`tag_header_`固定大小缓存避免每次分配，减少内存碎片

---

*关联文档：[49_AAC编解码.md](49_AAC编解码.md)、[51_缓冲区.md](51_缓冲区.md)、[52_编解码器.md](52_编解码器.md)、[55_文件IO.md](55_文件IO.md)、[61_数据包与资源.md](61_数据包与资源.md)*
*对应源码文件：`src/kernel/srs_kernel_flv.hpp`*

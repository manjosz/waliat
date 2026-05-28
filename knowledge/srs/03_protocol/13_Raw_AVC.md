---
tags: ['srs', 'streaming', 'server']
---

# 314 Raw AVC/HEVC/AAC

> 对应源码：`src/protocol/srs_protocol_raw_avc.hpp`

## 1. 模块概述

H.264/H.265/AAC Annex-B格式的解析与封装工具，支持SPS/PPS/VPS解析、NALU拆分、FLV封装和ADTS封装。

## 2. SrsRawH264Stream

```cpp
class SrsRawH264Stream {
public:
    virtual srs_error_t annexb_demux(SrsBuffer *stream, char **pframe, int *pnb_frame);
    virtual bool is_sps(char *frame, int nb_frame);
    virtual bool is_pps(char *frame, int nb_frame);
    virtual srs_error_t sps_demux(char *frame, int nb_frame, std::string &sps);
    virtual srs_error_t pps_demux(char *frame, int nb_frame, std::string &pps);
    virtual srs_error_t mux_sequence_header(std::string sps, std::string pps, std::string &sh);
    virtual srs_error_t mux_ipb_frame(char *frame, int nb_frame, std::string &ibp);
    virtual srs_error_t mux_avc2flv(std::string video, int8_t frame_type, int8_t avc_packet_type, uint32_t dts, uint32_t pts, char **flv, int *nb_flv);
};
```

## 3. SrsRawHEVCStream

与H264类似，额外支持：
- `is_vps()` / `vps_demux()` — VPS解析
- `mux_sequence_header(vps, sps, pps_vector, sh)` — 多PPS
- `mux_avc2flv_enhanced()` — enhanced FLV格式（Multi-Timeline）

## 4. SrsRawAacStream

```cpp
class SrsRawAacStream {
public:
    virtual srs_error_t adts_demux(SrsBuffer *stream, char **pframe, int *pnb_frame, SrsRawAacStreamCodec &codec);
    virtual srs_error_t mux_sequence_header(SrsRawAacStreamCodec *codec, std::string &sh);
    virtual srs_error_t mux_aac2flv(char *frame, int nb_frame, SrsRawAacStreamCodec *codec, uint32_t dts, char **flv, int *nb_flv);
};
```

## 5. SrsRawAacStreamCodec

```cpp
struct SrsRawAacStreamCodec {
    int8_t protection_absent_;
    SrsAacObjectType aac_object_;
    int8_t sampling_frequency_index_;
    int8_t channel_configuration_;
    int16_t frame_length_;
    char sound_format_, sound_rate_, sound_size_, sound_type_;
    int8_t aac_packet_type_;
};
```

> 自由函数：`extern bool srs_aac_startswith_adts(SrsBuffer *stream);`

---

*关联文档：[303_RTMP协议栈](303_RTMP协议栈.md)、[207_FLV封装](207_FLV封装.md)*
*对应源码文件：`src/protocol/srs_protocol_raw_avc.hpp`*

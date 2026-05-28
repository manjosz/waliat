---
tags: ['srs', 'streaming', 'server']
---

# 90 RTC编解码

> 对应源码：`src/app/srs_app_rtc_codec.hpp`（87行）

## 1. 模块概述

本模块实现RTC音频转码器，使用FFmpeg（libavcodec/libswresample）将任意音频编解码格式（如AAC/MP3）转码为Opus，用于WebRTC播放场景。包含完整的解码→重采样→编码→FIFO流水线。

## 2. 类定义

### 2.1 SrsAudioTranscoder（无继承）

音频转码器，实现从一种音频编解码格式到另一种的完整转码流水线。

#### 成员变量

| 访问级别 | 类型 | 名称 | 说明 |
|----------|------|------|------|
| private | AVCodecContext * | dec_ | 解码器上下文 |
| private | AVFrame * | dec_frame_ | 解码帧 |
| private | AVPacket * | dec_packet_ | 解码包 |
| private | AVCodecContext * | enc_ | 编码器上下文 |
| private | AVFrame * | enc_frame_ | 编码帧 |
| private | AVPacket * | enc_packet_ | 编码包 |
| private | SwrContext * | swr_ | 重采样上下文 |
| private | uint8_t ** | swr_data_ | 重采样输出缓冲区 |
| private | AVAudioFifo * | fifo_ | 音频FIFO队列 |
| private | int64_t | new_pkt_pts_ | 新包PTS |
| private | int64_t | next_out_pts_ | 下一个输出PTS |

#### 方法签名

| 访问级别 | 返回值 | 方法名 | 参数 |
|----------|--------|--------|------|
| public | | SrsAudioTranscoder | () |
| public | | ~SrsAudioTranscoder | () |
| public | srs_error_t | initialize | (SrsAudioCodecId from, SrsAudioCodecId to, int channels, int sample_rate, int bit_rate) |
| public | virtual srs_error_t | transcode | (SrsParsedAudioPacket *in, std::vector\<SrsParsedAudioPacket *\> &outs) |
| public | void | free_frames | (std::vector\<SrsParsedAudioPacket *\> &frames) |
| public | void | aac_codec_header | (uint8_t **data, int *len) |
| private | srs_error_t | init_dec | (SrsAudioCodecId from) |
| private | srs_error_t | init_enc | (SrsAudioCodecId to, int channels, int samplerate, int bit_rate) |
| private | srs_error_t | init_swr | (AVCodecContext *decoder) |
| private | srs_error_t | init_fifo | () |
| private | srs_error_t | decode_and_resample | (SrsParsedAudioPacket *pkt) |
| private | srs_error_t | encode | (std::vector\<SrsParsedAudioPacket *\> &pkts) |
| private | srs_error_t | add_samples_to_fifo | (uint8_t **samples, int frame_size) |
| private | void | free_swr_samples | () |

## 3. 转码流水线

```
输入音频帧 (AAC/MP3/...)
    → decode_and_resample()
        → dec_ (FFmpeg解码)
        → swr_ (重采样到目标采样率)
        → fifo_ (FIFO队列累积样本)
    → encode()
        → enc_ (FFmpeg编码为Opus)
    → 输出Opus音频帧列表
```

---

*对应源码文件：srs_app_rtc_codec.hpp/cpp*

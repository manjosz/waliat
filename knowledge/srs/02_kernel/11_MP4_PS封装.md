---
tags: ['srs', 'streaming', 'server']
---

# 60 MP4/PS封装

> 对应源码：`src/kernel/srs_kernel_mp4.hpp` / `src/kernel/srs_kernel_ps.hpp`

## 1. 模块概述

MP4/ISOBMFF容器格式解析与MPEG-PS流解析模块。`srs_kernel_mp4.hpp`实现了完整的ISO 14496-12（ISOBMFF）Box解析体系，支持fMP4（Fragmented MP4）用于HLS/DASH录制；`srs_kernel_ps.hpp`实现了ISO 13818-1（MPEG-PS）流解析，用于GB28181等场景。

## 2. MP4 Box体系（srs_kernel_mp4.hpp）

### 枚举定义

**SrsMp4BoxType**（Box类型，约50个值）：`ftyp`, `mdat`, `free`, `moov`, `mvhd`, `trak`, `tkhd`, `edts`, `elst`, `mdia`, `mdhd`, `hdlr`, `minf`, `vmhd`, `smhd`, `dinf`, `dref`, `stbl`, `stsd`, `stts`, `ctts`, `stss`, `stsc`, `stco`, `co64`, `stsz`, `stz2`, `avc1`, `avcC`, `mp4a`, `esds`, `mvex`, `trex`, `pasp`, `styp`, `moof`, `mfhd`, `traf`, `tfhd`, `tfdt`, `trun`, `sidx`, `hev1`, `hvcC`, `senc`, `saiz`, `saio`, `encv`, `enca`, `sinf`, `schi`, `tenc`, `frma`, `schm`等。

**SrsMp4CENSchemeType**（通用加密方案类型）：`cenc`, `cbc1`, `cens`, `cbcs`, `sve1`。

**SrsMp4HandlerType**（媒体类型）：`VIDE`(视频), `SOUN`(音频)。

**SrsMp4BoxBrand**（文件格式品牌）：`isom`, `iso2`, `avc1`, `mp41`, `iso5`, `iso6`, `mp42`, `dash`, `msdh`, `msix`, `hevc1`等。

### 核心类继承体系

```
ISrsCodec
  └── SrsMp4Box（基础Box类）
        ├── SrsMp4FullBox（带version+flags的Box）
        │     ├── SrsMp4MovieHeaderBox (mvhd)
        │     ├── SrsMp4TrackHeaderBox (tkhd)
        │     ├── SrsMp4MediaHeaderBox (mdhd)
        │     ├── SrsMp4HandlerReferenceBox (hdlr)
        │     ├── SrsMp4VideoMeidaHeaderBox (vmhd)
        │     ├── SrsMp4SoundMeidaHeaderBox (smhd)
        │     ├── SrsMp4EditListBox (elst)
        │     ├── SrsMp4DataReferenceBox (dref)
        │     ├── SrsMp4TrackExtendsBox (trex)
        │     ├── SrsMp4MovieFragmentHeaderBox (mfhd)
        │     ├── SrsMp4TrackFragmentHeaderBox (tfhd)
        │     ├── SrsMp4TrackFragmentDecodeTimeBox (tfdt)
        │     ├── SrsMp4TrackFragmentRunBox (trun)
        │     └── SrsMp4DataEntryBox → DataEntryUrlBox / DataEntryUrnBox
        ├── SrsMp4FileTypeBox (ftyp)
        │     └── SrsMp4SegmentTypeBox (styp)
        ├── SrsMp4MovieBox (moov)
        ├── SrsMp4TrackBox (trak)
        ├── SrsMp4MediaBox (mdia)
        ├── SrsMp4MediaInformationBox (minf)
        ├── SrsMp4DataInformationBox (dinf)
        ├── SrsMp4SampleTableBox (stbl)
        ├── SrsMp4EditBox (edts)
        ├── SrsMp4MovieExtendsBox (mvex)
        ├── SrsMp4MovieFragmentBox (moof)
        ├── SrsMp4TrackFragmentBox (traf)
        ├── SrsMp4MediaDataBox (mdat)
        ├── SrsMp4FreeSpaceBox (free)
        └── SrsMp4SampleEntry
              ├── SrsMp4VisualSampleEntry (avc1/hev1)
              │     ├── SrsMp4AvccBox (avcC)
              │     └── SrsMp4HvcCBox (hvcC)
              └── SrsMp4AudioSampleEntry (mp4a)

ISrsCodec
  └── SrsMp4BaseDescriptor
        ├── SrsMp4DecoderSpecificInfo
        ├── SrsMp4DecoderConfigDescriptor
        ├── SrsMp4SLConfigDescriptor
        └── SrsMp4ES_Descriptor
```

### 关键类

| 类名 | 文件位置 | 职责 |
|:---|:---|:---|
| `SrsMp4Box` | 行178 | 基础Box类，包含smallsize_/largesize_/type_/usertype_/子Box列表 |
| `SrsMp4FullBox` | 行267 | 扩展Box类，增加version和flags字段 |
| `SrsMp4DumpContext` | 行164 | 控制Box dump输出的缩进层级和摘要模式 |
| `SrsMp4FileTypeBox` | 行294 | 文件类型声明（ftyp） |
| `SrsMp4MovieBox` | 行664 | Movie容器（moov） |
| `SrsMp4MovieFragmentBox` | 行342 | Movie Fragment容器（moof），fMP4核心 |
| `SrsMp4TrackFragmentRunBox` | 行537 | Track Fragment Run（trun），描述数据包排列 |
| `SrsMp4SampleEntry` | 行1326 | Sample描述基类 |
| `SrsMp4BaseDescriptor` | 行1485 | ES Descriptor基类 |

## 3. MPEG-PS体系（srs_kernel_ps.hpp）

### SrsPsDecodeHelper（PS解码辅助结构）

- **文件位置**: `srs_kernel_ps.hpp:18`
- **职责**: PS包解码过程中的临时上下文，包含调试信息（RTP序列号、时间戳等）和解码状态
- **关键成员**: `uint16_t rtp_seq_`、`uint32_t rtp_ts_`、`uint8_t rtp_pt_`、`uint32_t pack_id_`、`SrsPsContext *ctx_`、`SrsPsPacket *ps_`

### ISrsPsMessageHandler（PS消息处理接口）

- **文件位置**: `srs_kernel_ps.hpp:48`
- **继承**: `ISrsTsHandler`
- **关键方法**: `virtual void on_recover_mode(int nn_recover) = 0` — 进入恢复模式时回调

### SrsPsContext（PS上下文）

- **文件位置**: `srs_kernel_ps.hpp:61`
- **职责**: PS流解析上下文，管理解码状态
- **关键成员**: `SrsPsDecodeHelper helper_`、`SrsTsStream video_stream_type_`、`SrsTsStream audio_stream_type_`
- **关键方法**: `srs_error_t decode(SrsBuffer *stream, ISrsPsMessageHandler *handler)` — 解码PS流

### SrsPsPacket（PS包）

- **文件位置**: `srs_kernel_ps.hpp:105`
- **职责**: PS Pack层解析，包含完整的Pack Header和System Header结构
- **关键成员**: `uint32_t pack_start_code_`(0x000001BA)、`uint64_t system_clock_reference_base_`、`uint32_t program_mux_rate_`、`uint32_t system_header_start_code_`(0x000001BB)、`uint16_t header_length_`、`uint32_t rate_bound_`、音视频stream_id/buffer_bound等
- **关键方法**: `srs_error_t decode(SrsBuffer *stream)` — 解码PS包

### SrsPsPsmPacket（PSM包）

- **文件位置**: `srs_kernel_ps.hpp:269`
- **职责**: Program Stream Map解析，描述PS中各基本流及其关系
- **关键成员**: `uint8_t current_next_indicator_`、`uint8_t program_stream_map_version_`、`uint16_t elementary_stream_map_length_`、音视频stream_type/elementary_stream_id等、`uint32_t CRC_32_`

## 4. 设计要点

- **完整的ISOBMFF支持**：MP4模块实现了90+个Box类，覆盖常规MP4和fMP4全部必需Box
- **fMP4录制**：`moof`/`traf`/`trun`/`mfhd`等Fragment Box支持HLS/DASH的实时切片录制
- **DRM基础**：`SrsMp4CENSchemeType`枚举和加密相关Box（`senc`/`saiz`/`saio`/`sinf`）为DRM提供了基础
- **PS与TS复用**：PS模块依赖TS模块的类型定义（`SrsTsStream`/`SrsTsMessage`），体现了协议层间的复用关系

## 5. 工程参考

- **Box继承体系**的`SrsMp4Box→SrsMp4FullBox→具体Box`三级继承是ISOBMFF解析的标准模式，可直接参考
- **fMP4的moof/traf/trun**结构是低延迟HLS录制的关键，应支持
- PS解析是GB28181国标场景的必需功能

---

*关联文档：[51_缓冲区.md](51_缓冲区.md)、[52_编解码器.md](52_编解码器.md)、[63_RTC_TS.md](63_RTC_TS.md)*
*对应源码文件：`src/kernel/srs_kernel_mp4.hpp`, `src/kernel/srs_kernel_ps.hpp`*

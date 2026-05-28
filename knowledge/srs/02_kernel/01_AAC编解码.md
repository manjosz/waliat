---
tags: ['srs', 'streaming', 'server']
---

# 49 AAC编解码

> 对应源码：`src/kernel/srs_kernel_aac.hpp` / `srs_kernel_aac.cpp`

## 1. 模块概述

AAC音频转复用器模块，将RTMP音频数据包（含AAC序列头和音频帧）转换为ADTS格式的AAC裸流并写出。不做编解码运算，只做封装格式转换。

## 2. 依赖关系

```
srs_kernel_aac.hpp
  ├── srs_core.hpp
  ├── srs_kernel_codec.hpp   （SrsAacObjectType 等枚举）
  └── 前向声明：SrsBuffer, ISrsStreamWriter
```

## 3. 核心类

### SrsAacTransmuxer

将RTMP AAC包转换为AAC裸流的转复用器。

```cpp
class SrsAacTransmuxer {
private:
    ISrsStreamWriter* writer_;        // 输出流写入器（外部传入，不负责释放）

    SrsAacObjectType aac_object_;     // AAC对象类型（由序列头解析得到）
    int8_t aac_sample_rate_;          // 采样率索引
    int8_t aac_channels_;             // 声道数
    bool got_sequence_header_;        // 是否已收到序列头

public:
    SrsAacTransmuxer();
    virtual ~SrsAacTransmuxer();

public:
    // 初始化底层文件流，可多次调用以编码多个AAC文件
    // @remark User必须自行释放fs，本类不会关闭/释放它
    virtual srs_error_t initialize(ISrsStreamWriter* fs);

public:
    // 写入音频/视频包
    // @remark 断言data不为NULL
    virtual srs_error_t write_audio(int64_t timestamp, char* data, int size);
};
```

**工作流程：**
1. 首次收到 `write_audio` 时，检测是否为AAC序列头（`data[1] == 0x00`）
2. 解析序列头中的 `SrsAacObjectType`、采样率索引、声道数，设置 `got_sequence_header_ = true`
3. 后续收到音频帧时，为每帧前置7字节ADTS头，然后写出原始AAC帧数据

## 4. 关键依赖说明

| 依赖 | 用途 |
|------|------|
| `ISrsStreamWriter` | 抽象写入接口，来自 `srs_kernel_io.hpp` |
| `SrsAacObjectType` | AAC对象类型枚举，来自 `srs_kernel_codec.hpp` |
| `SrsBuffer` | 解析序列头二进制数据 |

## 5. 设计要点

- **无状态编解码**：不调用任何AAC编解码库，只做字节层面的RTMP→ADTS格式转换
- **序列头驱动**：必须先收到AAC序列头才能正确添加ADTS头，否则跳过音频帧
- **可重用**：通过多次调用 `initialize()` 支持编码多个独立AAC文件
- **接口解耦**：通过 `ISrsStreamWriter` 抽象写入，支持写到文件或网络流

## 6. 工程参考

- 类似的"先序列头后裸帧"模式在处理AAC/H.264封装时通用，可复用此思路
- 转复用类保持单一职责：只负责格式转换，不管IO细节，符合Clean Architecture原则

---

*关联文档：[52_编解码器.md](52_编解码器.md) | [56_FLV封装.md](56_FLV封装.md)*
*对应源码文件：`src/kernel/srs_kernel_aac.hpp`, `src/kernel/srs_kernel_aac.cpp`*

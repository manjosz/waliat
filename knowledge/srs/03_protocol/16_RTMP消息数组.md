---
tags: ['srs', 'streaming', 'server']
---

# 317 RTMP消息数组

> 对应源码：`src/protocol/srs_protocol_rtmp_msg_array.hpp`

## 1. 模块概述

RTMP消息批量管理工具，支持预分配消息数组、批量释放和RAII自动清理。

## 2. SrsMessageArray

```cpp
class SrsMessageArray {
private:
    SrsMediaPacket **msgs_;
    int max_;
public:
    SrsMessageArray(int max_msgs);  // 初始化为NULL指针数组
    virtual ~SrsMessageArray();     // 析构释放非NULL消息
    virtual void free(int count);   // 释放指定数量消息
};
```

## 3. 设计要点

- **预分配NULL数组**：构造时将所有元素初始化为NULL，避免野指针
- **RAII自动清理**：析构时释放所有非NULL消息，防止内存泄漏
- **手动partial释放**：`free(count)`允许部分释放已使用的消息

## 4. 工程参考

- 预分配+RAII的模式适合批量消息处理场景

---

*关联文档：[303_RTMP协议栈](303_RTMP协议栈.md)*
*对应源码文件：`src/protocol/srs_protocol_rtmp_msg_array.hpp`*

---
tags: ['srs', 'streaming', 'server']
---

# SRS Core层基础设施

> **版本**: v1.0  
> **更新日期**: 2026-04-20  
> **适用版本**: SRS 最新版  
> **相关源码**: src/core/srs_core_autofree.hpp, src/core/srs_core_time.hpp, src/core/srs_core_performance.hpp, src/core/srs_core_platform.hpp

---

## 1. Core层概述

### 1.1 Core层职责

Core层是SRS的最底层，提供：
- **智能指针**: SrsUniquePtr/SrsSharedPtr
- **时间体系**: srs_utime_t时间类型和工具
- **性能配置**: 编译期性能优化选项
- **平台兼容**: 跨平台宏定义

### 1.2 Core层特点

- **不依赖其他层**: Core层是最底层，不依赖src/kernel、src/protocol、src/app
- **头文件为主**: 大部分功能在.hpp中实现（模板/内联）
- **编译期配置**: 性能选项通过宏定义在编译期确定

---

## 2. 智能指针

### 2.1 SrsUniquePtr - 独占智能指针

**类定义** (srs_core_autofree.hpp):

```cpp
// 独占智能指针模板类
template <class T>
class SrsUniquePtr
{
private:
    T *ptr_;                           // 原始指针
    void (*deleter_)(T *);            // 自定义删除器

public:
    // 构造函数
    SrsUniquePtr(T *ptr = NULL, void (*deleter)(T *) = NULL)
    {
        ptr_ = ptr;
        deleter_ = deleter;
    }
    
    // 析构函数 - 自动释放资源
    virtual ~SrsUniquePtr()
    {
        if (!deleter_) {
            delete ptr_;              // 使用delete释放
        } else {
            deleter_(ptr_);           // 使用自定义删除器
        }
    }

public:
    // 获取原始指针
    T *get()
    {
        return ptr_;
    }
    
    // 重载->运算符
    T *operator->()
    {
        return ptr_;
    }

private:
    // 禁止拷贝
    SrsUniquePtr(const SrsUniquePtr<T> &);
    SrsUniquePtr<T> &operator=(const SrsUniquePtr<T> &);
};
```

**使用示例**:

```cpp
// 基本用法
SrsUniquePtr<MyClass> ptr(new MyClass());
ptr->do_something();

// 使用自定义删除器
SrsUniquePtr<addrinfo> ptr(r, freeaddrinfo);

// 数组版本
SrsUniquePtr<MyClass[]> arr(new MyClass[10]);
arr[0].do_something();
```

### 2.2 SrsSharedPtr - 共享智能指针

**类定义**:

```cpp
// 共享智能指针模板类
template <class T>
class SrsSharedPtr
{
private:
    T *ptr_;                           // 原始指针
    uint32_t *ref_count_;             // 引用计数

public:
    // 构造函数
    SrsSharedPtr(T *ptr = NULL)
    {
        ptr_ = ptr;
        ref_count_ = new uint32_t(1);  // 初始引用计数为1
    }
    
    // 拷贝构造函数
    SrsSharedPtr(const SrsSharedPtr<T> &cp)
    {
        copy(cp);
    }
    
    // 析构函数
    virtual ~SrsSharedPtr()
    {
        reset();
    }

private:
    // 重置指针
    void reset()
    {
        if (!ref_count_)
            return;

        (*ref_count_)--;               // 引用计数减1
        if (*ref_count_ == 0) {
            delete ptr_;               // 引用计数为0时释放资源
            delete ref_count_;
        }

        ptr_ = NULL;
        ref_count_ = NULL;
    }
    
    // 拷贝其他shared ptr
    void copy(const SrsSharedPtr<T> &cp)
    {
        ptr_ = cp.ptr_;
        ref_count_ = cp.ref_count_;
        if (ref_count_)
            (*ref_count_)++;           // 引用计数加1
    }

public:
    // 获取原始指针
    T *get()
    {
        return ptr_;
    }
    
    // 重载->运算符
    T *operator->()
    {
        return ptr_;
    }
    
    // 赋值运算符
    SrsSharedPtr<T> &operator=(const SrsSharedPtr<T> &cp)
    {
        if (this != &cp) {
            reset();
            copy(cp);
        }
        return *this;
    }
};
```

**使用示例**:

```cpp
// 创建共享指针
SrsSharedPtr<MyClass> ptr(new MyClass());
ptr->do_something();

// 拷贝共享指针
SrsSharedPtr<MyClass> cp = ptr;  // 引用计数+1
cp->do_something();

// 函数参数传递
void process(SrsSharedPtr<MyClass> obj) {
    obj->process();
}
```

### 2.3 智能指针对比

| 特性 | SrsUniquePtr | SrsSharedPtr |
|------|--------------|--------------|
| **所有权** | 独占 | 共享 |
| **拷贝** | 禁止 | 允许（引用计数+1）|
| **性能** | 高（无引用计数开销）| 中（引用计数开销）|
| **线程安全** | 是 | 否（SRS单线程）|
| **适用场景** | 明确所有权 | 多对象共享 |

---

## 3. 时间体系

### 3.1 srs_utime_t - 微秒时间类型

**定义** (srs_core_time.hpp):

```cpp
// 微秒时间类型
typedef int64_t srs_utime_t;

// 时间单位常量
#define SRS_UTIME_MILLISECONDS 1000              // 1毫秒 = 1000微秒
#define SRS_UTIME_SECONDS 1000000LL              // 1秒 = 1000000微秒
#define SRS_UTIME_MINUTES 60000000LL             // 1分钟 = 60000000微秒
#define SRS_UTIME_HOURS 3600000000LL             // 1小时 = 3600000000微秒

// 永不超时
#define SRS_UTIME_NO_TIMEOUT ((srs_utime_t) - 1LL)
```

**时间转换宏**:

```cpp
// 微秒转毫秒
#define srsu2ms(us) ((us) / SRS_UTIME_MILLISECONDS)
#define srsu2msi(us) int((us) / SRS_UTIME_MILLISECONDS)

// 微秒转秒
#define srsu2s(us) ((us) / SRS_UTIME_SECONDS)
#define srsu2si(us) int((us) / SRS_UTIME_SECONDS)
```

### 3.2 时间函数

```cpp
// 获取当前时间（带缓存）
extern srs_utime_t srs_time_now_cached();

// 获取系统启动以来的时间
extern srs_utime_t srs_time_since_startup();

// 获取实时时间（不带缓存）
extern srs_utime_t srs_time_now_realtime();

// 计算时间差
srs_utime_t srs_time_since(srs_utime_t start, srs_utime_t end);
```

### 3.3 ISrsTime - 时间接口

```cpp
// 时间接口类
class ISrsTime
{
public:
    ISrsTime();
    virtual ~ISrsTime();

public:
    // 睡眠指定时间
    virtual void usleep(srs_utime_t duration) = 0;
};
```

### 3.4 使用示例

```cpp
// 时间计算
srs_utime_t start = srs_time_now_cached();
// ... 执行操作 ...
srs_utime_t end = srs_time_now_cached();
srs_utime_t elapsed = end - start;

srs_trace("Operation took %lld ms", srsu2ms(elapsed));

// 超时检查
srs_utime_t timeout = 5 * SRS_UTIME_SECONDS;  // 5秒超时
srs_utime_t deadline = srs_time_now_cached() + timeout;

while (true) {
    if (srs_time_now_cached() > deadline) {
        srs_error("Timeout!");
        break;
    }
    // ... 处理 ...
}

// 时间单位转换
srs_utime_t t = 5000000;  // 5秒（微秒）
int ms = srsu2msi(t);     // 转换为毫秒: 5000
int s = srsu2si(t);       // 转换为秒: 5
```

---

## 4. 性能配置

### 4.1 合并读取 (Merged Read)

**配置** (srs_core_performance.hpp):

```cpp
// 启用合并读取
#define SRS_PERF_MERGED_READ

// 默认配置
#define SRS_PERF_MR_ENABLED false
#define SRS_PERF_MR_SLEEP (350 * SRS_UTIME_MILLISECONDS)
```

**作用**: 合并小数据包读取，减少系统调用次数，提高吞吐量。

**工作原理**:
```
传统读取:
  收到1KB数据 → read() → 处理
  收到1KB数据 → read() → 处理
  ...

合并读取:
  收到1KB数据 → 等待
  收到1KB数据 → 等待
  收到1KB数据 → read()一次性读取3KB → 处理
```

### 4.2 合并写入 (Merged Write)

```cpp
// 合并写入缓存时间
#define SRS_PERF_MW_SLEEP (350 * SRS_UTIME_MILLISECONDS)

// 单次发送最大消息数
#define SRS_PERF_MW_MSGS 128

// 启用socket发送缓冲区设置
#define SRS_PERF_MW_SO_SNDBUF
```

**作用**: 缓存多个消息然后一次性发送，使用writev减少系统调用。

**性能数据**:
| mw_sleep | msgs | iovs |
|----------|------|------|
| 350ms | 43 | 86 |
| 500ms | 46 | 92 |
| 1000ms | 88 | 176 |
| 2000ms | 150 | 300 |

### 4.3 快速向量

```cpp
// 启用快速向量（消息队列优化）
#define SRS_PERF_QUEUE_FAST_VECTOR

// 启用条件变量等待
#define SRS_PERF_QUEUE_COND_WAIT

// 最小等待消息数
#define SRS_PERF_MW_MIN_MSGS 8
#define SRS_PERF_MW_MIN_MSGS_FOR_RTC 1
#define SRS_PERF_MW_MIN_MSGS_REALTIME 0
```

### 4.4 其他性能选项

```cpp
// Chunk流缓存大小
#define SRS_PERF_CHUNK_STREAM_CACHE 16

// GOP缓存
#define SRS_PERF_GOP_CACHE true

// 播放队列长度
#define SRS_PERF_PLAY_QUEUE (30 * SRS_UTIME_SECONDS)

// 复杂发送算法
#define SRS_PERF_COMPLEX_SEND

// TCP_NODELAY
#define SRS_PERF_TCP_NODELAY

// 最小延迟模式
#define SRS_PERF_MIN_LATENCY_ENABLED false
```

### 4.5 性能配置对比

| 配置 | 吞吐量 | 延迟 | 适用场景 |
|------|--------|------|----------|
| MR关闭, MW关闭 | 低 | 低 | 实时性要求极高 |
| MR开启, MW关闭 | 中 | 低 | 推流优化 |
| MR关闭, MW开启 | 中 | 中 | 播放优化 |
| MR开启, MW开启 | 高 | 高 | 通用场景 |
| 最小延迟模式 | 低 | 极低 | 实时互动 |

---

## 5. 平台兼容

### 5.1 平台宏定义

**定义** (srs_core_platform.hpp):

```cpp
// 64位文件偏移（支持大文件）
#ifndef _FILE_OFFSET_BITS
#define _FILE_OFFSET_BITS 64
#endif

// 标准格式宏（用于int64_t打印）
#ifndef __STDC_FORMAT_MACROS
#define __STDC_FORMAT_MACROS
#endif

// 标准常量宏（用于FFmpeg）
#if !defined(__STDC_CONSTANT_MACROS)
#define __STDC_CONSTANT_MACROS
#endif

// 标准整数类型
#include <inttypes.h>
#include <stddef.h>
#include <sys/types.h>

// UINT32_MAX（兼容CentOS 6/C++98）
#ifndef UINT32_MAX
#define UINT32_MAX (4294967295U)
#endif
```

### 5.2 平台适配说明

| 宏 | 作用 | 适用平台 |
|----|------|----------|
| `_FILE_OFFSET_BITS=64` | 支持2GB+大文件 | 32位Linux |
| `__STDC_FORMAT_MACROS` | PRId64等格式宏 | 所有平台 |
| `__STDC_CONSTANT_MACROS` | INT64_C等常量宏 | 所有平台 |

---

## 6. 版本信息

### 6.1 版本宏

```cpp
// 主版本号
#define SRS_VERSION_MAJOR 4

// 次版本号
#define SRS_VERSION_MINOR 0

// 修订版本号
#define SRS_VERSION_REVISION 133

// 完整版本字符串
#define SRS_VERSION "4.0.133"
```

### 6.2 版本特性检查

```cpp
// 检查版本特性
#if SRS_VERSION_MAJOR >= 4
    // SRS 4.x 特性
#endif

#if SRS_VERSION_MAJOR >= 5
    // SRS 5.x 特性
#endif
```

---

## 7. 使用示例

### 7.1 智能指针使用

```cpp
// 资源管理类
class SrsResource {
public:
    void process() { }
};

void example() {
    // 独占指针
    SrsUniquePtr<SrsResource> resource(new SrsResource());
    resource->process();
    // 函数结束时自动释放
    
    // 共享指针
    SrsSharedPtr<SrsResource> shared(new SrsResource());
    {
        SrsSharedPtr<SrsResource> copy = shared;  // 引用计数+1
        copy->process();
    }  // 引用计数-1
    // 函数结束时释放
}
```

### 7.2 时间计算

```cpp
void timeout_example() {
    // 设置超时时间
    srs_utime_t timeout = 10 * SRS_UTIME_SECONDS;
    srs_utime_t start = srs_time_now_cached();
    
    while (true) {
        // 检查是否超时
        srs_utime_t elapsed = srs_time_now_cached() - start;
        if (elapsed > timeout) {
            srs_error("Timeout after %d seconds", srsu2si(elapsed));
            break;
        }
        
        // 处理数据
        // ...
        
        // 短暂休眠
        st_usleep(10 * SRS_UTIME_MILLISECONDS);
    }
}
```

### 7.3 性能配置

```cpp
// 配置文件中的性能选项
vhost __defaultVhost__ {
    // 合并读取
    mr {
        enabled     on;
        sleep       350;  // 毫秒
    }
    
    // 合并写入
    mw {
        sleep       350;  // 毫秒
        msgs        128;
    }
    
    // 最小延迟模式
    min_latency     off;
    
    // TCP_NODELAY
    tcp_nodelay     on;
}
```

---

## 8. 总结

### 8.1 Core层特点

| 特性 | 说明 |
|------|------|
| **智能指针** | SrsUniquePtr/SrsSharedPtr，简化内存管理 |
| **时间体系** | srs_utime_t统一时间表示，微秒精度 |
| **性能配置** | 编译期宏定义，零运行时开销 |
| **平台兼容** | 跨平台宏定义，支持多种环境 |

### 8.2 关键类/宏

| 名称 | 类型 | 职责 |
|------|------|------|
| SrsUniquePtr | 模板类 | 独占智能指针 |
| SrsSharedPtr | 模板类 | 共享智能指针 |
| srs_utime_t | 类型定义 | 微秒时间类型 |
| SRS_UTIME_* | 宏 | 时间单位常量 |
| SRS_PERF_* | 宏 | 性能配置选项 |

### 8.3 源码对应

| 功能 | 源码文件 |
|------|---------|
| 智能指针 | src/core/srs_core_autofree.hpp |
| 时间体系 | src/core/srs_core_time.hpp |
| 性能配置 | src/core/srs_core_performance.hpp |
| 平台兼容 | src/core/srs_core_platform.hpp |
| 版本信息 | src/core/srs_core_version*.hpp |

---

**文档版本**: v1.0  
**更新日期**: 2026-04-20  
**维护者**: SRS 学习文档项目组

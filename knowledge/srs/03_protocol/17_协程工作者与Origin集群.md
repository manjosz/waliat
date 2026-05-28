---
tags: ['srs', 'streaming', 'server']
---

# 318 协程工作者与Origin集群

> 对应源码：`src/app/srs_app_coworkers.hpp`

## 1. 模块概述

协程工作者模块，用于Origin集群中管理协程和流信息。

## 2. 核心类

### SrsCoWorkers

协程工作者管理器，负责在集群中协调多个worker。

```cpp
class SrsCoWorkers {
    // 获取单例
    static SrsCoWorkers* instance();
    
    // 导出流信息为JSON
    SrsJsonAny* dumps(vhost, coworker, app, stream);
};
```

---

*对应源码文件：`src/app/srs_app_coworkers.hpp/cpp`*

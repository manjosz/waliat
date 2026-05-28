---
tags: ['srs', 'streaming', 'server']
---

# 31 HTTP 心跳

> 对应源码：`src/app/srs_app_heartbeat.hpp`

## 1. 模块概述

HTTP 心跳（Heartbeat）是 SRS 定期向 API 服务器发送的心跳机制，用于集群管理和状态同步。

## 2. 核心类

### SrsHttpHeartbeat

```cpp
class SrsHttpHeartbeat {
public:
    SrsHttpHeartbeat();
    virtual ~SrsHttpHeartbeat();
    
public:
    // 发送心跳
    virtual void heartbeat();
    
private:
    // 执行实际心跳
    virtual srs_error_t do_heartbeat();
};
```

## 3. 心跳内容

心跳请求包含以下信息：
- SRS 版本
- 服务器 ID
- 当前连接数
- 流数量
- CPU/内存使用率
- 带宽使用情况

## 4. 使用场景

- 集群状态同步
- 负载均衡决策
- 监控告警
- 服务发现

## 5. 配置示例

```nginx
# conf/full.conf
 heartbeat {
     # 是否启用
     enabled on;
     # 心跳间隔(秒)
     interval 10;
     # API 服务器地址
     api http://api-server/heartbeat;
 }
```

---

*对应源码文件：srs_app_heartbeat.hpp*

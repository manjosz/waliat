---
tags: ['srs', 'streaming', 'server']
---

# Factory 工厂模式

## 概述

`SrsFinalFactory` 是 SRS 的工厂模式实现，负责创建核心组件实例。通过工厂模式实现依赖注入，降低模块间耦合。

## 架构设计

### 工厂层次

```
┌─────────────────────────────────────────────────────────────┐
│                   ISrsKernelFactory                         │
│              (核心工厂接口)                                   │
│                        │                                    │
│                        ▼                                    │
│              ┌──────────────────┐                           │
│              │   SrsFinalFactory│                           │
│              │   (最终工厂实现)   │                           │
│              └────────┬─────────┘                           │
│                       │                                     │
│    ┌──────────────────┼──────────────────┐                  │
│    ▼                  ▼                  ▼                  │
│ ISrsCoroutine    ISrsConfig         ISrsCond                │
│    │                  │                  │                  │
│    ▼                  ▼                  ▼                  │
│ SrsSTCoroutine   SrsConfigProxy    SrsSTCond                │
└─────────────────────────────────────────────────────────────┘
```

### 核心类职责

| 类名 | 职责 |
|------|------|
| `SrsFinalFactory` | 最终工厂实现，创建各类核心组件 |
| `SrsConfigProxy` | 配置代理，提供默认配置访问 |
| `SrsTrueTime` | 时间服务实现，使用系统时间 |

## 工厂接口

```cpp
class SrsFinalFactory : public ISrsKernelFactory
{
public:
    virtual ISrsCoroutine *create_coroutine(
        const std::string &name, 
        ISrsCoroutineHandler *handler, 
        SrsContextId cid
    );
    
    virtual ISrsTime *create_time();
    virtual ISrsConfig *create_config();
    virtual ISrsCond *create_cond();
};
```

### 创建方法

| 方法 | 创建对象 | 用途 |
|------|----------|------|
| `create_coroutine()` | `ISrsCoroutine` | 创建协程实例 |
| `create_time()` | `ISrsTime` | 创建时间服务 |
| `create_config()` | `ISrsConfig` | 创建配置代理 |
| `create_cond()` | `ISrsCond` | 创建条件变量 |

## 配置代理

```cpp
class SrsConfigProxy : public ISrsConfig
{
public:
    virtual srs_utime_t get_pithy_print();
    virtual std::string get_default_app_name();
};
```

**作用**：
- 提供配置访问的统一入口
- 实现配置的延迟加载
- 隔离配置实现细节

## 时间服务

```cpp
class SrsTrueTime : public ISrsTime
{
public:
    virtual void usleep(srs_utime_t duration);
};
```

**作用**：
- 提供统一的时间接口
- 便于测试时进行时间模拟
- 封装系统调用

## 设计要点

1. **依赖注入**：通过工厂注入依赖，降低耦合
2. **接口抽象**：使用接口定义，便于替换实现
3. **统一入口**：所有核心组件通过工厂创建
4. **测试友好**：便于单元测试时注入 Mock 对象
5. **扩展性**：可通过继承工厂接口扩展功能
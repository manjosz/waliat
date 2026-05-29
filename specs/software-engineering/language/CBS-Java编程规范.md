---
name: CBS-Java编程规范
description: 本工程体系 Java 编程风格与高性能/高稳定性工程规范
license: Apache-2.0
compatibility: Java 21+ (LTS)
metadata:
  version: 1.0
  author: Project Architect
  status: Active
---

# CBS-Java编程规范

## 1. 核心目的 (Purpose)
Java 是 本工程体系中企业级中间件、大数据处理及遗留系统维护的核心语言。建立统一的 Java 规范，旨在确保在 JVM 生态下实现高吞吐、低延迟和长期运行的稳定性。

## 2. 解决的核心问题 (Problem Solved)
-   **并发性能**: 拥抱 Project Loom (虚拟线程)，规范并发编程模型。
-   **内存稳定**: 规范对象分配，减少 Full GC 频率。
-   **代码简洁**: 推广 Record, Switch Expressions 等新语法，减少样板代码。

### 1.1 历史背景 (Background)
随着 JDK 21 的发布，虚拟线程（Virtual Threads）改变了 Java 的并发模型。旧有的线程池管理方式在 IO 密集型场景下已非最优。同时，过度的抽象和复杂的依赖注入（DI）框架经常导致启动慢、内存占用高。

## 3. 适用场景 (When to Use)
1.  **版本**: 项目必须基于 **JDK 21+** (LTS)。
2.  **检查**: 使用 Checkstyle 和 SpotBugs 集成到 CI 流水线。
3.  **引用**: 编写 Java 代码时严格遵循本规范。

## 5. 使用相关示例
```java
package com.project.core.service;

import org.slf4j.Logger;
import org.slf4j.LoggerFactory;

import java.util.List;
import java.util.concurrent.Executors;

/**
 * 标准数据处理服务。
 */
public final class DataService {
    private static final Logger logger = LoggerFactory.getLogger(DataService.class);

    // 使用 Record 减少样板代码
    public record UserInfo(String id, String name, int age) {}

    public void processUsers(List<UserInfo> users) {
        if (users == null || users.isEmpty()) {
            return;
        }

        // 使用虚拟线程处理高并发 IO
        try (var executor = Executors.newVirtualThreadPerTaskExecutor()) {
            for (var user : users) {
                executor.submit(() -> {
                    try {
                        sendNotification(user);
                    } catch (Exception e) {
                        logger.error("Failed to notify user: {}", user.id(), e);
                    }
                });
            }
        } // 自动等待所有任务完成
    }

    private void sendNotification(UserInfo user) {
        // 模拟 IO 操作
    }
}
```

## 6. 标准与约束
### 6.1 基础规范
-   **版本**: 强制使用 **JDK 21+**。
-   **风格**: Google Java Style Guide 为基准。
-   **命名**:
    -   Class: `PascalCase`
    -   Method/Variable: `camelCase`
    -   Constant: `UPPER_CASE`

### 6.2 性能与稳定性 (Performance & Stability)
-   **并发**:
    -   **推荐**: IO 密集型任务优先使用 **Virtual Threads**。
    -   **禁止**: 随意创建线程，必须通过 ExecutorService 管理（即便使用虚拟线程也应使用结构化并发 API）。
    -   **必须**: 使用 `ConcurrentHashMap` 等并发集合代替同步块 (`synchronized`)，除非有强一致性事务需求。
-   **IO 操作**:
    -   **必须**: 使用 try-with-resources 确保流关闭。
    -   **推荐**: 大文件操作使用 NIO (Channels/Buffers)。
-   **内存管理**:
    -   **禁止**: 在循环中创建大对象或复杂对象图。
    -   **推荐**: 使用 `record` 替代不可变 POJO，减少内存开销。
-   **集合**:
    -   **推荐**: 明确集合初始容量，避免扩容开销。
    -   **推荐**: 使用 `List.of()`, `Set.of()` 创建不可变集合。

### 6.3 异常与日志
-   **禁止**: `catch (Exception e)` 后不做处理或仅打印堆栈（必须记录 Logger）。
-   **禁止**: 使用 `System.out.println`，必须使用 SLF4J/Logback。
-   **必须**: 所有的 Checked Exception 必须显式处理或重新抛出为 RuntimeException（携带原始 cause）。

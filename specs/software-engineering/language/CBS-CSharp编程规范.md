---
name: CBS-CSharp编程规范
description: 本工程体系 C# 编程风格与高性能/高稳定性工程规范
license: Apache-2.0
compatibility: .NET 8+
metadata:
  version: 1.0
  author: Project Architect
  status: Active
---

# CBS-CSharp编程规范

## 1. 核心目的 (Purpose)
C# 是 本工程体系中高性能后端服务和 Windows 桌面应用的核心语言。建立统一的 C# 规范，旨在确保所有 .NET 项目在高性能、高并发和长时间运行场景下的稳定性与一致性。

### 1.1 历史背景 (Background)
随着 .NET Core 及 .NET 5+ 的统一，C# 已成为跨平台高性能开发的首选之一。但团队内部在 `async/await` 使用、内存分配（Span/Memory）及异常处理上存在差异，导致部分服务在高负载下出现性能瓶颈或内存泄漏。

## 2. 解决的核心问题 (Problem Solved)
-   **性能优先**: 强制规范 `Span<T>`、`Memory<T>` 及结构体的使用，减少 GC 压力。
-   **稳定性**: 统一异常处理模式和 `async/await` 最佳实践（防止死锁）。
-   **代码一致性**: 统一命名风格（PascalCase/camelCase）和代码结构。

## 3. 适用场景 (When to Use)
1.  **开发**: 所有 C# 项目必须开启 `<Nullable>enable</Nullable>` 和 `<TreatWarningsAsErrors>true</TreatWarningsAsErrors>`。
2.  **配置**: 使用项目根目录下的 `.editorconfig` 自动应用规则。
3.  **引用**: 在 Agent 开发涉及 C# 模块时，必须引用本规范。

## 5. 使用相关示例
```csharp
using System;
using System.Threading.Tasks;

namespace 本工程.Services;

/// <summary>
/// 高性能数据处理器示例。
/// </summary>
public sealed class DataProcessor
{
    private readonly ILogger _logger;

    public DataProcessor(ILogger logger)
    {
        _logger = logger;
    }

    /// <summary>
    /// 异步处理数据，使用 ValueTask 减少分配。
    /// </summary>
    public async ValueTask<int> ProcessAsync(ReadOnlyMemory<byte> data)
    {
        if (data.IsEmpty)
        {
            return 0;
        }

        try 
        {
            // 模拟处理
            await Task.Delay(10);
            return data.Length;
        }
        catch (Exception ex)
        {
            _logger.LogError(ex, "Processing failed");
            throw; // 必须保留原始堆栈
        }
    }
}
```

## 6. 标准与约束
### 6.1 基础规范
-   **版本**: 必须使用 **.NET 8+** (LTS)。
-   **空安全**: 必须在项目文件中启用 `<Nullable>enable</Nullable>`。
-   **命名**:
    -   Class/Method/Property: `PascalCase`
    -   Parameter/LocalVariable: `camelCase`
    -   Private Field: `_camelCase`
    -   Interface: `IPascalCase`

### 6.2 性能与稳定性 (Performance & Stability)
-   **异步编程**:
    -   **禁止**: `async void` (仅事件处理除外)。
    -   **禁止**: `.Result` 或 `.Wait()`，必须全程 `await`。
    -   **推荐**: 高频调用路径使用 `ValueTask<T>`。
    -   **必须**: 库代码中使用 `ConfigureAwait(false)`。
-   **内存管理**:
    -   **推荐**: 字符串操作优先使用 `ReadOnlySpan<char>` 代替 `string.Substring`。
    -   **禁止**: 在热路径（Hot Path）中进行不必要的装箱（Boxing）或闭包分配。
    -   **必须**: 使用 `using` 语句或 `using` 声明确保 `IDisposable` 资源释放。
-   **集合**:
    -   **推荐**: 已知大小时，创建集合必须指定 `Capacity`。
    -   **推荐**: 数组优于 List，`ArrayPool<T>` 优于 `new T[]` (针对大数组)。

### 6.3 异常处理
-   **禁止**: 吞掉异常（`catch (Exception) {}`）。
-   **必须**: 使用结构化日志记录异常上下文。
-   **必须**: `throw` 保留原始堆栈（即使用 `throw;` 而不是 `throw ex;`）。

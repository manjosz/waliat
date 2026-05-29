---
name: CBS-Go编程规范
description: 本工程体系 Go 编程风格与高性能/高稳定性工程规范
license: Apache-2.0
compatibility: Go 1.22+
metadata:
  version: 1.0
  author: Project Architect
  status: Active
---

# CBS-Go编程规范

## 1. 核心目的 (Purpose)
Go (Golang) 是 本工程体系中云原生基础设施、微服务网关及高并发 Agent 运行时的核心语言。建立统一的 Go 规范，旨在发挥其“简单、高效、并发”的特性，避免因错误的 Goroutine 使用导致的泄漏和 Panic。

### 1.1 历史背景 (Background)
Go 语言虽然语法简单，但在错误处理、依赖管理（Go Modules）和 Context 传递上容易出现不规范代码。特别是在 Goroutine 泄漏和 interface{} 滥用方面，曾导致严重的生产事故。

## 2. 解决的核心问题 (Problem Solved)
-   **稳定性**: 杜绝 Goroutine 泄漏，规范 Panic/Recover 使用。
-   **性能**: 优化内存分配（逃逸分析友好），减少 GC 压力。
-   **可维护性**: 统一错误处理模式（Error Wrapping）和项目布局（Standard Go Project Layout）。

## 3. 适用场景 (When to Use)
1.  **版本**: 项目必须基于 **Go 1.22+**。
2.  **检查**: 必须通过 `golangci-lint` 检查。
3.  **布局**: 遵循 `cmd/`, `internal/`, `pkg/` 标准布局。

## 5. 使用相关示例
```go
package service

import (
	"context"
	"fmt"
	"log/slog"
	"time"
)

// User 定义用户结构
type User struct {
	ID   string
	Name string
}

// FetchUser 获取用户信息
// 必须传入 Context 以控制超时
func FetchUser(ctx context.Context, id string) (*User, error) {
	if id == "" {
		return nil, fmt.Errorf("invalid id: %s", id) // 使用 fmt.Errorf 携带上下文
	}

	// 模拟 IO 操作，监听 Context 取消
	select {
	case <-time.After(100 * time.Millisecond):
		return &User{ID: id, Name: "Project User"}, nil
	case <-ctx.Done():
		slog.Warn("fetch user timeout", "id", id)
		return nil, ctx.Err()
	}
}

// SafeGo 安全启动 Goroutine，防止 Panic 导致进程崩溃
func SafeGo(fn func()) {
	go func() {
		defer func() {
			if r := recover(); r != nil {
				slog.Error("goroutine panic recovered", "panic", r)
			}
		}()
		fn()
	}()
}
```

## 6. 标准与约束
### 6.1 基础规范
-   **版本**: 强制使用 **Go 1.22+**。
-   **格式化**: 必须使用 `gofmt` 或 `goimports`。
-   **命名**:
    -   Package: `lowercase` (单数，简短)
    -   Interface: `er` 结尾 (如 `Reader`, `Writer`)
    -   Variable: `camelCase` (首字母缩写词全大写，如 `userID` 而非 `userId`)

### 6.2 性能与稳定性 (Performance & Stability)
-   **并发**:
    -   **必须**: 所有阻塞/IO 函数必须接受 `context.Context` 作为第一个参数。
    -   **禁止**: 在库代码中随意启动 Goroutine，应由调用者控制并发或使用 Worker Pool。
    -   **必须**: 每一个 `go func()` 必须考虑 Panic Recovery (除非是 `main` 函数或彻底不可恢复的错误)。
    -   **必须**: 确保所有 Channel 都有明确的关闭时机，防止泄漏。
-   **内存**:
    -   **推荐**: 预分配 Slice 和 Map 容量 (`make([]T, 0, cap)`)。
    -   **推荐**: 尽量减少 `interface{}` 的使用，优先使用具体类型或 Generics (Go 1.18+)。
    -   **注意**: 关注指针逃逸，避免在热路径上产生大量堆分配。

### 6.3 错误处理
-   **禁止**: 忽略 error (`_ = func()`)，除非有详尽注释说明原因。
-   **必须**: 使用 `errors.Is` 和 `errors.As` 进行错误判定。
-   **推荐**: 使用 `%w` 包装错误，保留调用链上下文。

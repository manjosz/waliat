---
name: CBS-TypeScript前端规范
description: 本工程体系前端开发风格与性能/稳定性规范
license: Apache-2.0
compatibility: TypeScript 5.0+, React 18+/Vue 3+
metadata:
  version: 1.0
  author: Project Architect
  status: Active
---

# CBS-TypeScript前端规范

## 1. 核心目的 (Purpose)
前端是 本工程体系用户交互的窗口。随着 Web 应用复杂度提升，JavaScript 的弱类型特性导致了大量的运行时错误。引入 TypeScript 并建立严格规范，旨在提升代码的可维护性、健壮性和渲染性能。

## 2. 解决的核心问题 (Problem Solved)
-   **类型安全**: 严禁 `any`，强制类型覆盖，消除 `undefined` 引起的白屏。
-   **性能优化**: 规范 React/Vue 的响应式更新机制，防止无效渲染。
-   **工程化**: 统一 ESLint, Prettier 配置，确保多人协作风格一致。

### 1.1 历史背景 (Background)
早期项目混合使用了 JS 和 TS，类型定义缺失 (`any` 满天飞)，导致重构困难且 Bug 频发。页面加载速度慢，重渲染（Re-render）问题严重。

## 3. 适用场景 (When to Use)
1.  **版本**: 使用 **TypeScript 5.0+**。
2.  **配置**: 开启 `strict: true`。
3.  **工具**: 提交前必须通过 `tsc --noEmit` 和 `eslint` 检查。

## 5. 使用相关示例
```typescript
import { useState, useCallback, useMemo } from 'react';

// 定义 Props 接口
interface UserCardProps {
  readonly id: string;
  readonly name: string;
  readonly role?: 'admin' | 'user'; // 使用联合类型
  onUpdate: (id: string) => Promise<void>;
}

export const UserCard = ({ id, name, role = 'user', onUpdate }: UserCardProps) => {
  const [loading, setLoading] = useState(false);

  // 缓存回调，防止子组件不必要的重渲染
  const handleClick = useCallback(async () => {
    try {
      setLoading(true);
      await onUpdate(id);
    } catch (error) {
      console.error('Update failed', error);
    } finally {
      setLoading(false);
    }
  }, [id, onUpdate]);

  // 计算属性缓存
  const displayName = useMemo(() => {
    return `${name} (${role.toUpperCase()})`;
  }, [name, role]);

  return (
    <div className="user-card">
      <h3>{displayName}</h3>
      <button onClick={handleClick} disabled={loading}>
        {loading ? 'Updating...' : 'Update'}
      </button>
    </div>
  );
};
```

## 6. 标准与约束
### 6.1 基础规范
-   **语言**: 必须使用 **TypeScript**，禁止新建 `.js` 文件。
-   **类型**:
    -   **严禁**: 使用 `any`。无法确定类型时使用 `unknown` 并配合类型守卫（Type Guard）。
    -   **必须**: 开启 `strictNullChecks`，显式处理 `null/undefined`。
-   **命名**:
    -   Component: `PascalCase`
    -   Function/Variable: `camelCase`
    -   Type/Interface: `PascalCase`

### 6.2 性能与稳定性 (Performance & Stability)
-   **渲染性能**:
    -   **必须**: 在列表渲染中使用唯一的 `key`（严禁使用 index）。
    -   **推荐**: 使用 `useMemo`/`useCallback` (React) 或 `computed` (Vue) 缓存昂贵计算和引用。
    -   **必须**: 图片资源必须懒加载 (Lazy Load) 并指定宽高。
-   **状态管理**:
    -   **推荐**: 优先使用局部状态，避免全局状态滥用导致的全页重渲染。
    -   **推荐**: 使用 React Query / SWR / TanStack Query 处理服务端状态（自动缓存与去重）。
-   **网络请求**:
    -   **必须**: 统一封装 Axios/Fetch，处理超时、重试和统一错误提示。

### 6.3 异常监控
-   **必须**: 配置 Error Boundary (React) 或全局错误钩子 (Vue)，防止局部错误导致整个页面白屏。
-   **必须**: 接入 Sentry 或类似监控平台，上报 JS 运行时错误。

# Examples

## Example 1: Fact Verification (事实验证)

### ❌ Negative Case (幻觉)
**User**: 请告诉我 Python 4.0 的新特性。
**AI**: Python 4.0 引入了真正的多线程支持（去除 GIL）和全新的 JIT 编译器... (错误：Python 4.0 尚未发布)

### ✅ Positive Case (修正后)
**User**: 请告诉我 Python 4.0 的新特性。
**AI**: 
> **Thinking**: 正在检索 Python 版本历史... 目前最新稳定版为 3.x 系列。官方尚未发布 Python 4.0 的具体计划。
> **Check**: Python 4.0 是否存在？ -> 否。

**Response**:
目前（截至 2026-01-27），Python 官方**尚未发布 Python 4.0**，最新稳定版本仍处于 3.x 系列。
关于未来版本的讨论，官方曾表示 Python 4.0 可能会在语言发生重大不兼容变更时才会发布，但目前没有确切的时间表或特性列表。
*[需查证: 请访问 python.org 获取最新路线图]*

---

## Example 2: Library Usage (库的使用)

### ❌ Negative Case (虚构库)
**AI**: 你可以使用 `pandas.convert_to_image()` 函数直接将 DataFrame 保存为图片。 (错误：pandas 原生无此函数)

### ✅ Positive Case (正确引用)
**AI**: 
> **Thinking**: pandas 是否有 `convert_to_image`？ -> 否。需要第三方库 `dataframe_image` 或 `matplotlib`。

**Response**:
Pandas 原生不支持直接导出图片。你可以使用第三方库 `dataframe_image`：
```python
import dataframe_image as dfi
dfi.export(df, 'dataframe.png')
```
或者使用 `matplotlib` 进行绘制。

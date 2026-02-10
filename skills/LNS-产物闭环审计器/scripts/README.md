# Scripts Guide

本目录包含 `cbs-compliance-auditor` 的核心执行脚本。

## 脚本列表

-   `audit_cbs.py`: 执行 CBS 规范合规性检查的主程序。
-   `batch_audit.py`: 批量审计工具（可选）。

## 使用方法

```bash
python scripts/audit_cbs.py --target <path_to_file_or_dir>
```

## 输出

所有报告将生成在 `assets/data/audit_reports/` 目录下。

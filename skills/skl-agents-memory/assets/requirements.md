# Requirements: skl-agents-memory 依赖清单

## 核心依赖

| 包名 | 版本 | 用途 |
|------|------|------|
| psycopg2-binary | >=2.9.0 | PostgreSQL 数据库连接 |
| redis | >=4.5.0 | Redis 缓存连接 |
| openai | >=1.0.0 | OpenAI API (向量化) |

## 测试依赖

| 包名 | 版本 | 用途 |
|------|------|------|
| pytest | >=7.0.0 | 测试框架 |
| pytest-asyncio | >=0.21.0 | 异步测试支持 |
| pytest-cov | >=4.0.0 | 测试覆盖率 |

## 代码质量

| 包名 | 版本 | 用途 |
|------|------|------|
| black | >=23.0.0 | 代码格式化 |
| flake8 | >=6.0.0 | 代码风格检查 |
| mypy | >=1.0.0 | 类型检查 |

---

## 安装命令

```bash
pip install -r assets/requirements.md
```

> 注意：虽然文件后缀是.md，但 pip 仍然可以正确解析其中的依赖声明。

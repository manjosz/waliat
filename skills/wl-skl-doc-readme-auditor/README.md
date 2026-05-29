# README Auditor

[![Build](https://img.shields.io/badge/build-passing-brightgreen)](https://github.com)
[![License](https://img.shields.io/badge/license-Apache--2.0-blue)](LICENSE)

README Auditor 是用于审计和创建 README.md 文件的技能模块，确保项目文档符合标准化格式和最佳实践。

## ✨ Features

- **审计功能**: 36 项检查项，100 分满分，精准评估文档质量
- **创建功能**: 基于标准模板快速生成符合规范的 README.md
- **严格边界**: 明确禁止内容，确保文档简洁高效
- **30秒测试**: 自检清单，快速验证文档可用性

## 📌 Status

**Stable** – Actively maintained.

## 📦 Install

```bash
pip install wl-skl-doc-readme-auditor
```

## 🛠 Usage

```python
from readme_auditor import audit_readme

result = audit_readme("README.md")
print(f"Score: {result['score']}/100")
```

## 👥 Maintainers

- GitHub: @本工程-Architect

## 📖 Documentation

- [Full Specification](references/specs.md)
- [Audit Guide](references/specs-audit.md)
- [Closure Checklist](references/specs-closure-checklist.md)

## 🤝 Contributing

See [CONTRIBUTING.md](../../CONTRIBUTING.md) for details on how to contribute.

## 📄 License

[Apache-2.0 License](LICENSE)

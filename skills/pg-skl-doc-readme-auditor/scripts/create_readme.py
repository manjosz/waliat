#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""README.md 创建脚本 - 符合 README Auditor Specification v2.0.0 标准模板"""

import sys
import os
import platform
from pathlib import Path

PLATFORM = platform.system()
IS_WINDOWS = PLATFORM == "Windows"

if sys.stdout.encoding != 'utf-8':
    sys.stdout.reconfigure(encoding='utf-8', errors='replace')
    sys.stderr.reconfigure(encoding='utf-8', errors='replace')


def generate_readme(project_name, description, features, license_type="MIT", language="en"):
    features_list = "\n".join([f"- {feature}" for feature in features[:5]])

    if language == "zh-CN":
        template = f"""# {project_name}

[![Build](https://img.shields.io/badge/build-passing-brightgreen)](https://github.com)
[![License](https://img.shields.io/badge/license-{license_type}-blue)](LICENSE)

{description}

## ✨ 特性

{features_list}

## 📌 状态

**Stable** – 积极维护中

## 📦 安装

```bash
pip install {project_name.lower().replace(' ', '-')}
```

## 🛠 使用示例

```python
from {project_name.lower().replace(' ', '-')} import main

main()
```

## 📖 文档

- [完整 API 参考](docs/api.md)
- [教程](docs/tutorials/)

## 🤝 贡献

查看 [CONTRIBUTING.md](CONTRIBUTING.md) 了解如何参与贡献。

## 📄 许可证

[{license_type} License](LICENSE)
"""
    else:
        template = f"""# {project_name}

[![Build](https://img.shields.io/badge/build-passing-brightgreen)](https://github.com)
[![License](https://img.shields.io/badge/license-{license_type}-blue)](LICENSE)

{description}

## ✨ Features

{features_list}

## 📌 Status

**Stable** – Actively maintained.

## 📦 Install

```bash
pip install {project_name.lower().replace(' ', '-')}
```

## 🛠 Usage

```python
from {project_name.lower().replace(' ', '-')} import main

main()
```

## 📖 Documentation

- [Full API Reference](docs/api.md)
- [Tutorials](docs/tutorials/)

## 🤝 Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md) for details on how to contribute.

## 📄 License

[{license_type} License](LICENSE)
"""
    return template


def validate_args(project_name, description, features):
    errors = []
    if not project_name or len(project_name) > 100:
        errors.append("项目名称不能为空且长度不能超过 100 字符")
    if not description or len(description) > 500:
        errors.append("项目描述不能为空且长度不能超过 500 字符")
    if len(features) > 10:
        errors.append("特性数量不能超过 10 个")
    return errors


def main():
    try:
        if len(sys.argv) < 3:
            print("用法: python create_readme.py <项目名称> <项目描述> [特性1] [特性2] ...")
            print("示例: python create_readme.py MyProject '一个很棒的项目描述' '功能1' '功能2' '功能3'")
            print("多语言: python create_readme.py MyProject '描述' '功能1' -l zh-CN")
            sys.exit(1)

        project_name = sys.argv[1]
        description = sys.argv[2]
        features = []
        language = "en"

        i = 3
        while i < len(sys.argv):
            if sys.argv[i] == "-l" and i + 1 < len(sys.argv):
                language = sys.argv[i + 1]
                i += 2
            else:
                features.append(sys.argv[i])
                i += 1

        if not features:
            features = ["核心功能"]

        errors = validate_args(project_name, description, features)
        if errors:
            print("[FAIL] 参数验证失败:")
            for error in errors:
                print(f"  • {error}")
            sys.exit(1)

        content = generate_readme(project_name, description, features, language=language)

        output_path = "README.md"
        with open(output_path, 'w', encoding='utf-8') as f:
            f.write(content)

        print(f"✅ README.md 创建成功！")
        print(f"📁 输出路径: {Path(output_path).resolve()}")
        print(f"\n{'='*60}")
        print(content)
        print(f"{'='*60}")
        print(f"\n🎉 请根据项目实际情况修改以下内容:")
        print(f"  • 徽章链接 (Build, License)")
        print(f"  • 安装命令 (pip install ...)")
        print(f"  • 使用示例代码")
        print(f"  • 文档链接 (docs/api.md, docs/tutorials/)")
    except Exception as e:
        print(f"[FAIL] 创建 README.md 失败: {str(e)}")
        sys.exit(1)


if __name__ == '__main__':
    main()

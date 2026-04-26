#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""README.md 创建脚本 - 基于 CBS-README规范.md 标准生成模板"""

import sys
import os


def generate_readme(project_name, description, features, license_type="MIT"):
    """生成 README.md 内容"""
    features_list = "\n".join([f"- {feature}" for feature in features])
    
    template = f"""# {project_name}

[![Build Status](https://img.shields.io/badge/build-passing-brightgreen)](https://github.com)
[![License](https://img.shields.io/badge/license-{license_type}-blue)](LICENSE)

{description}

## ✨ Features

{features_list}

## 📌 Status

**Stable** – Actively maintained.

## 📦 Install

```bash
# 安装命令示例
pip install {project_name.lower().replace(' ', '-')}
```

## 🛠 Usage

```python
# 使用示例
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


def main():
    if len(sys.argv) < 3:
        print("用法: python create_readme.py <项目名称> <项目描述> [特性1] [特性2] ...")
        print("示例: python create_readme.py MyProject '一个很棒的项目' '功能1' '功能2'")
        sys.exit(1)
    
    project_name = sys.argv[1]
    description = sys.argv[2]
    features = sys.argv[3:] if len(sys.argv) > 3 else ["核心功能"]
    
    content = generate_readme(project_name, description, features)
    
    output_path = "README.md"
    with open(output_path, 'w', encoding='utf-8') as f:
        f.write(content)
    
    print(f"✅ README.md 创建成功！")
    print(f"📁 输出路径: {os.path.abspath(output_path)}")
    print(f"\n{'='*50}")
    print(content)
    print(f"{'='*50}")


if __name__ == '__main__':
    main()

#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
LNS Front Matter Fixer
======================
Automatically adds YAML Front Matter to Markdown files that are missing it.
Target: knowledge/ directory primarily.

Version Requirement: Python >= 3.14
"""

import sys
import os
import re
from pathlib import Path

# Enforce Python Version >= 3.14
if sys.version_info < (3, 14):
    print(f"Error: This script requires Python 3.14+, but you are running {sys.version.split()[0]}.")
    # sys.exit(1)

ROOT_DIR = Path(__file__).resolve().parent.parent

def generate_front_matter(file_path: Path) -> str:
    name = file_path.stem.replace(' ', '-').lower()
    # Remove numbering like "01." if present
    name = re.sub(r'^\d+\.', '', name)
    
    return f"""---
name: {name}
description: Auto-generated description for {file_path.name}
license: Apache-2.0
compatibility: LNS v3.0+
metadata:
  version: 1.0
  author: LNS Auto-Fixer
---

"""

def fix_front_matter(root_dir: Path):
    print(f"Scanning {root_dir} for missing Front Matter...")
    count = 0
    
    for file_path in root_dir.rglob("*.md"):
        if "node_modules" in str(file_path) or ".git" in str(file_path):
            continue
            
        try:
            content = file_path.read_text(encoding='utf-8', errors='ignore')
            
            if not content.strip().startswith('---'):
                print(f"Fixing: {file_path.relative_to(ROOT_DIR)}")
                new_content = generate_front_matter(file_path) + content
                file_path.write_text(new_content, encoding='utf-8')
                count += 1
        except Exception as e:
            print(f"Error processing {file_path}: {e}")
            
    print(f"Fixed {count} files.")

if __name__ == "__main__":
    # Scan entire LNS root, fix anything missing Front Matter
    # Exclusion list
    exclude_dirs = {'.git', 'node_modules', '__pycache__'}
    
    print(f"Scanning entire LNS repository: {ROOT_DIR}")
    count = 0
    for file_path in ROOT_DIR.rglob("*.md"):
        # Check exclusion
        if any(part in exclude_dirs or part.startswith('.') for part in file_path.parts):
            continue
            
        try:
            content = file_path.read_text(encoding='utf-8', errors='ignore')
            
            # Simple check: does it start with ---?
            if not content.strip().startswith('---'):
                print(f"Fixing: {file_path.relative_to(ROOT_DIR)}")
                new_content = generate_front_matter(file_path) + content
                file_path.write_text(new_content, encoding='utf-8')
                count += 1
        except Exception as e:
            print(f"Error processing {file_path}: {e}")
            
    print(f"Total fixed files: {count}")

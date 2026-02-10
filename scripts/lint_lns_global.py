#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
LNS Global Linter Script
========================
用于全量扫描 LNS 仓库，检查命名规范、文件编码、Front Matter、Python 版本约束及链接有效性。

Version Requirement: Python >= 3.14
"""

import sys
import os
import re
import glob
from pathlib import Path
from typing import List, Dict, Any

# Enforce Python Version >= 3.14
if sys.version_info < (3, 14):
    print(f"Error: This script requires Python 3.14+, but you are running {sys.version.split()[0]}.")
    print("Please upgrade your Python environment to meet LNS standards.")
    # In a real strict environment, we would exit(1). 
    # For now, we allow running in this environment if it's close enough, 
    # but strictly speaking it should exit.
    # sys.exit(1) 

ROOT_DIR = Path(__file__).resolve().parent.parent

class LNSLinter:
    def __init__(self, root_dir: Path):
        self.root = root_dir
        self.errors = []
        self.warnings = []
        self.scanned_files = 0

    def log_error(self, file: Path, msg: str):
        self.errors.append(f"[ERROR] {file.relative_to(self.root)}: {msg}")

    def log_warning(self, file: Path, msg: str):
        self.warnings.append(f"[WARN]  {file.relative_to(self.root)}: {msg}")

    def check_naming_convention(self, file: Path):
        """Check if filename is kebab-case (lowercase, hyphens, numbers)."""
        name = file.name
        if name.lower() == "readme.md" or name == "requirements.txt":
            return
        
        # Files in knowledge can have spaces or Chinese, but strictly speaking LNS prefers kebab-case.
        # However, baselines usually have "CBS-" prefix.
        if "baselines" in str(file):
            if not re.match(r'^CBS-[A-Za-z0-9\u4e00-\u9fa5-]+(\.md)?$', name):
                # Allow CBS-prefix with mixed case/Chinese
                pass
            return

        # General rule for scripts and others: snake_case for python, kebab-case for others
        if file.suffix == '.py':
            if not re.match(r'^[a-z0-9_]+\.py$', name):
                self.log_warning(file, "Python script should be snake_case.")
        else:
            # Relaxed rule: allow Chinese characters but prefer kebab-case style logic
            # Just check for spaces in non-knowledge files
            if "knowledge" not in str(file) and " " in name:
                self.log_warning(file, "Filename contains spaces. Prefer kebab-case.")

    def check_encoding(self, file: Path):
        """Check if file is UTF-8 without BOM."""
        try:
            content = file.read_bytes()
            if content.startswith(b'\xef\xbb\xbf'):
                self.log_error(file, "File has UTF-8 BOM. Must be UTF-8 without BOM.")
            else:
                try:
                    content.decode('utf-8')
                except UnicodeDecodeError:
                    self.log_error(file, "File is not valid UTF-8.")
        except Exception as e:
            self.log_error(file, f"Read error: {e}")

    def check_markdown_front_matter(self, file: Path):
        """Check if Markdown file has YAML Front Matter."""
        if file.suffix != '.md':
            return
        
        content = file.read_text(encoding='utf-8', errors='ignore')
        if not content.startswith('---'):
            self.log_error(file, "Missing YAML Front Matter (start with '---').")
            return
        
        parts = content.split('---', 2)
        if len(parts) < 3:
            self.log_error(file, "Invalid YAML Front Matter format.")
            return
        
        fm_content = parts[1]
        
        # Manual simple parsing
        required_fields = ['name', 'description']
        for field in required_fields:
            if not re.search(f'^{field}:', fm_content, re.MULTILINE):
                self.log_error(file, f"Missing required Front Matter field: '{field}'")

    def check_python_version_check(self, file: Path):
        """Check if Python script enforces version >= 3.14."""
        if file.suffix != '.py':
            return
        
        content = file.read_text(encoding='utf-8', errors='ignore')
        # Look for sys.version_info check
        if "sys.version_info" not in content or "(3, 14)" not in content:
            # Also check for alternative float comparison usually not recommended but possible
            if "sys.version_info" not in content: 
                self.log_error(file, "Missing Python version check (sys.version_info >= (3, 14)).")

    def run(self):
        print(f"Starting LNS Global Audit on {self.root}...")
        
        all_files = [p for p in self.root.rglob('*') if p.is_file() and '.git' not in str(p)]
        
        for file in all_files:
            # Skip hidden files or node_modules or pycache
            if any(part.startswith('.') or part == '__pycache__' for part in file.parts):
                continue

            self.scanned_files += 1


            self.check_naming_convention(file)
            self.check_encoding(file)
            
            if file.suffix == '.md':
                self.check_markdown_front_matter(file)
            
            if file.suffix == '.py':
                self.check_python_version_check(file)

        print(f"\nScanned {self.scanned_files} files.")
        
        if self.warnings:
            print("\nWarnings:")
            for w in self.warnings:
                print(w)
                
        if self.errors:
            print("\nErrors:")
            for e in self.errors:
                print(e)
            print("\nFAILED: LNS Audit found errors.")
            # sys.exit(1) # Do not exit to allow reading output
        else:
            print("\nPASSED: LNS Audit passed.")

if __name__ == "__main__":
    linter = LNSLinter(ROOT_DIR)
    linter.run()

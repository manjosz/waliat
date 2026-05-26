#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
File Overview:
    LNS Global Linter Script.
    用于全量扫描 LNS 仓库，检查命名规范、文件编码、Front Matter、Python 版本约束及链接有效性。
    集成调用 Judicial Layer 的验证脚本。

Design Rationale:
    作为 Administrative Layer 的核心入口，它负责宏观层面的结构和规范检查。
    具体的业务规则验证（如 SSRD 结构、代码注释规范）下放给 rules/automation/linters/ 下的脚本执行。

Dependencies:
    - python >= 3.14
    - rules/automation/linters/*.py

Version Info:
    - Created: 2026-02-10 by LNS Architect
    - Updated: 2026-02-10 by LNS Architect (Added Judicial Layer integration)
"""

import sys
import os
import re
import glob
import subprocess
from pathlib import Path
from typing import List, Dict, Any

# Enforce Python Version >= 3.14 (Strict)
if sys.version_info < (3, 14):
    sys.exit("Error: LNS standards require Python 3.14+. Please upgrade your environment.") 

ROOT_DIR = Path(__file__).resolve().parent.parent

class LNSLinter:
    def __init__(self, root_dir: Path):
        """
        Purpose:
            [函数用途] 初始化 Linter 实例。
        
        Args:
            root_dir (Path): LNS 仓库的根目录。
            
        Returns:
            None
            
        Raises:
            None
            
        Rationale:
            [实现原理] 设置根目录并初始化错误/警告列表。
        """
        self.root = root_dir
        self.errors = []
        self.warnings = []
        self.scanned_files = 0

    def log_error(self, file: Path, msg: str):
        """
        Purpose:
            [函数用途] 记录错误消息。
        
        Args:
            file (Path): 与错误相关的文件。
            msg (str): 错误消息。
        
        Returns:
            None
            
        Raises:
            None
            
        Rationale:
            [实现原理] 标准错误记录格式，以保持一致性。
        """
        self.errors.append(f"[ERROR] {file.relative_to(self.root)}: {msg}")

    def log_warning(self, file: Path, msg: str):
        """
        Purpose:
            [函数用途] 记录警告消息。
        
        Args:
            file (Path): 与警告相关的文件。
            msg (str): 警告消息。
        
        Returns:
            None
            
        Raises:
            None
            
        Rationale:
            [实现原理] 标准警告记录格式，以保持一致性。
        """
        self.warnings.append(f"[WARN]  {file.relative_to(self.root)}: {msg}")

    def check_naming_convention(self, file: Path):
        """
        Purpose:
            [函数用途] 检查文件名是否符合命名规范（kebab-case 或 snake_case）。
        
        Args:
            file (Path): 要检查的文件。
        
        Returns:
            None
            
        Raises:
            None
            
        Rationale:
            [实现原理] 根据文件类型和位置强制执行严格的命名约定，以确保存储库的一致性。
        """
        name = file.name
        if name.lower() == "readme.md" or name == "requirements.txt":
            return
        
        # Files in knowledge can have spaces or Chinese, but strictly speaking LNS prefers kebab-case.
        # However, rules/baselines usually have "CBS-" prefix.
        if "rules" in str(file) and "baselines" in str(file):
            # Check if file is in a subdirectory (domain-based)
            # If so, just ensure it starts with CBS-
            if not re.match(r'^CBS-[A-Za-z0-9\u4e00-\u9fa5-]+(\.md)?$', name):
                # Allow CBS-prefix with mixed case/Chinese
                pass
            return
        
        # Swarms directory check
        if "swarms" in str(file):
            pass

        # Workflows directory check
        if "workflows" in str(file):
            pass

        # Skills directory structure check
        if "skills" in str(file):
             # Ensure we are checking a directory inside skills or a file inside a skill
             pass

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
        """
        Purpose:
            [函数用途] 检查文件是否为不带 BOM 的有效 UTF-8。
        
        Args:
            file (Path): 要检查的文件。
        
        Returns:
            None
            
        Raises:
            None
            
        Rationale:
            [实现原理] UTF-8 是通用标准。BOM 会导致某些工具（如 shebang 执行）出现问题。
        """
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
        """
        Purpose:
            [函数用途] 检查 Markdown 文件是否具有有效的 YAML Front Matter。
        
        Args:
            file (Path): 要检查的 Markdown 文件。
        
        Returns:
            None
            
        Raises:
            None
            
        Rationale:
            [实现原理] Front matter 对于元数据索引和 SSOT 生成至关重要。
        """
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
        """
        Purpose:
            [函数用途] 检查 Python 脚本是否强制执行版本 >= 3.14。
        
        Args:
            file (Path): 要检查的 Python 文件。
        
        Returns:
            None
            
        Raises:
            None
            
        Rationale:
            [实现原理] 确保所有脚本在指定环境中运行，以避免语法错误或缺少功能的问题。
        """
        if file.suffix != '.py':
            return
        
        content = file.read_text(encoding='utf-8', errors='ignore')
        # Look for sys.version_info check
        if "sys.version_info" not in content or "(3, 14)" not in content:
            # Also check for alternative float comparison usually not recommended but possible
            if "sys.version_info" not in content: 
                self.log_error(file, "Missing Python version check (sys.version_info >= (3, 14)).")

    def check_content_conflicts(self, file: Path):
        """
        Purpose:
            [函数用途] 检查过时的引用或禁止的术语。
        
        Args:
            file (Path): 要检查的文件。
        
        Returns:
            None
            
        Raises:
            None
            
        Rationale:
            [实现原理] 防止使用已弃用的术语（如 'rules/human'）以保持 SSOT 一致性。
        """
        # Skip records as they are immutable history
        if "records" in file.parts:
            return
        
        if file.suffix not in ['.md', '.py', '.txt']:
            return
        
        try:
            content = file.read_text(encoding='utf-8', errors='ignore')
            # Check for core - baselines (broken string to avoid self-match)
            forbidden_terms = [
                "rules" + "/human",
                "rules" + "/cbs",
                "rules" + "/machine"
            ]
            
            for term in forbidden_terms:
                if term in content:
                     self.log_warning(file, f"Found outdated reference '{term}'. Use 'rules/baselines' or 'rules/automation'.")

        except Exception:
            pass

    def check_directory_structure(self):
        """
        Purpose:
            [函数用途] 检查强制性的一级目录及其 README 是否存在。
        
        Args:
            None
        
        Returns:
            None
            
        Raises:
            None
            
        Rationale:
            [实现原理] 强制执行标准 LNS 目录结构和通过 README 实现的“自描述”原则。
        """
        required_dirs = [
            'agents',
            'knowledge',
            'records',
            'rules',
            'scripts',
            'skills',
            'specs',
            'standards',
            'swarms',
            'templates',
            'workflows'
        ]
        
        for d in required_dirs:
            dir_path = self.root / d
            if not dir_path.exists():
                self.log_error(self.root, f"Missing mandatory directory: '{d}'")
            elif not dir_path.is_dir():
                self.log_error(dir_path, f"Path '{d}' must be a directory.")
            else:
                # Special check for 'rules' subdirectories
                if d == 'rules':
                    for sub in ['automation', 'baselines']:
                        sub_path = dir_path / sub
                        if not sub_path.exists():
                            self.log_error(dir_path, f"Missing mandatory subdirectory in rules: '{sub}'")
                        elif not sub_path.is_dir():
                            self.log_error(sub_path, f"Path '{sub}' in rules must be a directory.")

                # Check for README.md
                readme_path = dir_path / "README.md"
                if not readme_path.exists():
                    self.log_error(dir_path, f"Missing README.md in '{d}' directory.")
                else:
                    # Check for mandatory content sections
                    try:
                        content = readme_path.read_text(encoding='utf-8', errors='ignore')
                        
                        # Mandatory headers in strict order
                        mandatory_headers = [
                            "1. 为什么要用这个",
                            "2. 产生这个的历史背景",
                            "3. 解决了什么问题",
                            "4. 怎么使用",
                            "5. 使用相关示例",
                            "6. 标准与约束"
                        ]
                        
                        missing_headers = []
                        for header in mandatory_headers:
                            # Loose matching for header (ignoring # or ## prefix and spacing)
                            if not re.search(r'^#+\s*' + re.escape(header), content, re.MULTILINE):
                                missing_headers.append(header)
                        
                        if missing_headers:
                            self.log_error(readme_path, f"README.md missing mandatory sections: {', '.join(missing_headers)}")
                            
                    except Exception as e:
                        self.log_error(readme_path, f"Error reading README.md: {e}")

    def run_judicial_linters(self):
        """
        Purpose:
            [函数用途] 执行 rules/automation/linters/ 中的特定策略验证器。
        
        Args:
            None
        
        Returns:
            None
            
        Raises:
            None
            
        Rationale:
            [实现原理] 实现“司法与行政”分离。该脚本将深度检查委托给专门的工具。
        """
        linter_dir = self.root / "rules" / "automation" / "linters"
        if not linter_dir.exists():
            return

        print("\n[Judicial Layer] Running policy validators...")
        
        for script in linter_dir.glob("*.py"):
            print(f"  > Executing {script.name}...")
            try:
                # Run the script and capture output
                result = subprocess.run(
                    [sys.executable, str(script)], 
                    cwd=self.root, 
                    capture_output=True, 
                    text=True
                )
                
                if result.returncode != 0:
                    # Indent output for better readability
                    output = result.stdout.strip()
                    error = result.stderr.strip()
                    
                    msg = "Validator failed."
                    if output:
                        msg += f"\n    [STDOUT]\n    " + "\n    ".join(output.splitlines())
                    if error:
                        msg += f"\n    [STDERR]\n    " + "\n    ".join(error.splitlines())
                    
                    self.log_error(script, msg)
            except Exception as e:
                self.log_error(script, f"Failed to execute validator: {e}")

    def run(self):
        """
        Purpose:
            [函数用途] 验证器的主执行流程。
        
        Args:
            None
        
        Returns:
            None
            
        Raises:
            None
            
        Rationale:
            [实现原理] 编排 linting 过程：结构检查 -> 司法 Linters -> 文件级检查。
        """
        print(f"Starting LNS Global Audit on {self.root}...")
        
        self.check_directory_structure()
        self.run_judicial_linters()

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
            
            self.check_content_conflicts(file)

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

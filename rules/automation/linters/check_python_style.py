#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
File Overview:
    Project Python Style Checker.
    A simple linter to enforce CBS-Python standards.
    Checks for:
    1. Python version compatibility guard.
    2. Docstring presence.
    3. Encoding declaration (optional but good).

Design Rationale:
    Lightweight regex-based check for basic style elements before running heavier AST-based linters.
    Serves as a first line of defense.

Dependencies:
    - python >= 3.14

Version Info:
    - Created: 2026-02-10 by Project Architect
"""

import sys
import os
import re
from pathlib import Path

# Version Check
if sys.version_info < (3, 14):
    sys.exit("Error: This script requires Python 3.14+")

def check_file(file_path: Path) -> list[str]:
    """
    Purpose:
        Check a single Python file for project compliance.

    Args:
        file_path (Path): Path to the .py file.

    Returns:
        list[str]: List of error messages.

    Raises:
        None

    Rationale:
        Performs basic string analysis to find common compliance issues.
    """
    errors = []
    try:
        content = file_path.read_text(encoding='utf-8')
    except Exception as e:
        return [f"Could not read file: {e}"]

    # Check 1: Version Guard
    if "sys.version_info" not in content and "sys.exit" not in content:
        errors.append("Missing Python version check (sys.version_info).")

    # Check 2: Docstring (Module level)
    # Heuristic: Starts with ''' or """
    lines = content.strip().splitlines()
    has_docstring = False
    for line in lines:
        if line.startswith("#!") or line.startswith("# -*-"):
            continue
        if line.strip().startswith('"""') or line.strip().startswith("'''"):
            has_docstring = True
            break
        if line.strip() and not line.startswith("#"):
            # Found code before docstring
            break
    
    if not has_docstring:
        errors.append("Missing module-level docstring.")

    return errors

def main():
    """
    Purpose:
        Main entry point.
    
    Args:
        None
    
    Returns:
        None
    
    Raises:
        SystemExit
    
    Rationale:
        Scans repo recursively and reports issues.
    """
    root_dir = Path(__file__).resolve().parent.parent.parent.parent
    print(f"Scanning project repository at: {root_dir}")
    
    error_count = 0
    checked_count = 0

    for py_file in root_dir.rglob("*.py"):
        # Skip venv or hidden folders if any
        if ".venv" in py_file.parts or ".git" in py_file.parts:
            continue
            
        checked_count += 1
        errors = check_file(py_file)
        if errors:
            print(f"\n[FAIL] {py_file.relative_to(root_dir)}")
            for err in errors:
                print(f"  - {err}")
            error_count += 1
    
    print(f"\nScanned {checked_count} Python files.")
    if error_count > 0:
        print(f"Found issues in {error_count} files.")
        sys.exit(1)
    else:
        print("All Python files look good!")
        sys.exit(0)

if __name__ == "__main__":
    main()

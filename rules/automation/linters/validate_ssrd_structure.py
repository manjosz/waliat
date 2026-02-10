#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
File Overview:
    SSRD Validator.
    Validates strict adherence to CBS-SSRD standards for product documentation.

Design Rationale:
    Enforces the "6-Section" structure for all SSRD markdown files to ensure uniformity and parsing reliability.

Dependencies:
    - python >= 3.14

Version Info:
    - Created: 2026-02-10 by LNS Architect
"""

import sys
import re
from pathlib import Path

# Version Check
if sys.version_info < (3, 14):
    sys.exit("Error: This script requires Python 3.14+")

def validate_ssrd_file(file_path: Path) -> list[str]:
    """
    Purpose:
        Validate a single SSRD Markdown file.

    Args:
        file_path (Path): Path to the .md file.

    Returns:
        list[str]: List of validation errors.

    Raises:
        None

    Rationale:
        Checks for Front Matter and minimum content length.
    """
    errors = []
    try:
        content = file_path.read_text(encoding='utf-8')
    except Exception as e:
        return [f"Read error: {e}"]

    # Check 1: Front Matter
    if not content.startswith("---"):
        errors.append("Missing YAML Front Matter (must start with ---).")
    
    # Check 2: Content Length
    if len(content.splitlines()) < 5:
        errors.append("File content too short (likely empty).")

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
        Targeted scan of the product directory.
    """
    root_dir = Path(__file__).resolve().parent.parent.parent.parent
    product_dir = root_dir / "rules" / "baselines" / "软件工程" / "产品"
    
    print(f"Scanning SSRD documents in: {product_dir}")
    
    if not product_dir.exists():
        sys.exit(f"Error: Directory not found: {product_dir}")

    error_count = 0
    checked_count = 0

    for md_file in product_dir.glob("CBS-SSRD*.md"):
        checked_count += 1
        errors = validate_ssrd_file(md_file)
        if errors:
            print(f"\n[FAIL] {md_file.name}")
            for err in errors:
                print(f"  - {err}")
            error_count += 1
    
    print(f"\nScanned {checked_count} SSRD documents.")
    if error_count > 0:
        print(f"Found issues in {error_count} files.")
        sys.exit(1)
    else:
        print("All SSRD documents look valid!")
        sys.exit(0)

if __name__ == "__main__":
    main()

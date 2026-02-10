#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
File Overview:
    File Encoding Checker.
    Scans a directory to identify files with non-UTF-8 encoding or BOM.

Design Rationale:
    "Python First" principle.
    Ensures all text files in the project adhere to the UTF-8 standard without BOM.
    Identifies files that might be corrupted (replacement characters) or legacy encoded (GBK).

Dependencies:
    - python >= 3.14

Version Info:
    - Created: 2026-02-10 by LNS Architect
"""

import os
import sys
from pathlib import Path

# Version Check
if sys.version_info < (3, 14):
    sys.exit("Error: This script requires Python 3.14+")

def check_encoding(directory: str) -> None:
    """
    Purpose:
        Recursively check encoding of files in a directory.
    
    Args:
        directory (str): Directory path to scan.
    
    Returns:
        None
    
    Raises:
        None
    
    Rationale:
        Iterates through files, skipping binaries, and tests for UTF-8 compliance.
    """
    print(f"🔍 Start checking directory: {directory}")
    directory_path = Path(directory)
    
    if not directory_path.exists():
        print(f"❌ Directory not found: {directory}")
        return

    issues_found = 0
    checked_files = 0

    # [Traversal] Walk through directory
    for root, _, files in os.walk(directory_path):
        for file in files:
            file_path = Path(root) / file
            
            # [Filter] Skip binaries and hidden files
            if file_path.suffix.lower() in ['.exe', '.dll', '.pyc', '.git', '.png', '.jpg']:
                continue
            if '.git' in str(file_path):
                continue

            checked_files += 1
            try:
                # [Check 1] Try UTF-8 read
                with open(file_path, 'r', encoding='utf-8') as f:
                    content = f.read()

                # [Check 2] BOM Detection
                if content.startswith('\ufeff'):
                    print(f"⚠️  [BOM Detected] {file_path} (Must remove BOM)")
                    issues_found += 1
                    
                # [Check 3] Replacement Character Detection
                if '\ufffd' in content:
                     print(f"⚠️  [Corruption Suspected] {file_path} (Contains Replacement Character)")
                     issues_found += 1
                
            except UnicodeDecodeError:
                print(f"❌ [Non-UTF-8] {file_path}")
                issues_found += 1
                # [Guess] Try GBK
                try:
                    with open(file_path, 'r', encoding='gbk') as f:
                        f.read()
                    print(f"   -> Likely GBK encoding")
                except:
                    pass
            except Exception as e:
                print(f"❌ [Read Error] {file_path}: {str(e)}")
                issues_found += 1

    print(f"\n📊 Check Complete")
    print(f"Scanned: {checked_files}")
    print(f"Issues: {issues_found}")

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python check_encoding.py <directory>")
        sys.exit(1)
    
    target_dir = sys.argv[1]
    check_encoding(target_dir)

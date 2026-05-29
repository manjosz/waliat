#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
File Overview:
    LNS Encoding Fixer.
    Batch converts files in the LNS directory from GBK/GB2312 to UTF-8.

Design Rationale:
    Many legacy files or files from Windows environments may have GBK encoding.
    This script automates the detection and conversion to the standard UTF-8.
    It uses a heuristic approach (try UTF-8 first, then GBK variants) to minimize data loss.

Dependencies:
    - python >= 3.14

Version Info:
    - Created: 2026-02-10 by waliat-codex Architect
"""

import os
import sys
import shutil
from pathlib import Path

# Version Check
if sys.version_info < (3, 14):
    sys.exit("Error: This script requires Python 3.14+")

def convert_file(file_path: Path) -> str:
    """
    Purpose:
        Convert a single file to UTF-8 encoding.
    
    Args:
        file_path (Path): Path to the file to convert.
    
    Returns:
        str: Result status ("FIXED_BOM_REMOVED", "ALREADY_UTF8", "CONVERTED_FROM_...", "FAILED").
    
    Raises:
        None
    
    Rationale:
        Uses a backup strategy (.bak) to prevent data loss.
        Tries multiple encodings in order of likelihood.
    """
    # [Backup] Create a backup before modification
    backup_path = str(file_path) + ".bak"
    if not os.path.exists(backup_path):
        shutil.copy2(file_path, backup_path)

    content = None
    encoding_found = None
    
    # [Check] Try UTF-8 first
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            content = f.read()
            
        # [BOM Handling] Remove BOM if present
        if content.startswith('\ufeff'):
            content = content.lstrip('\ufeff')
            with open(file_path, 'w', encoding='utf-8') as f:
                f.write(content)
            return "FIXED_BOM_REMOVED"
            
        # [Validation] Check for replacement characters indicating potential previous bad conversion
        if '\ufffd' not in content:
            return "ALREADY_UTF8"
        else:
            # Fallthrough to try other encodings if replacement char found
            pass 
    except UnicodeDecodeError:
        pass

    # [Conversion] Try GBK variants
    for enc in ['gb18030', 'gbk', 'cp936']:
        try:
            with open(file_path, 'r', encoding=enc) as f:
                content = f.read()
            encoding_found = enc
            break
        except UnicodeDecodeError:
            continue
    
    if content is not None and encoding_found:
        # [Write] Save as UTF-8
        with open(file_path, 'w', encoding='utf-8') as f:
            f.write(content)
        return f"CONVERTED_FROM_{encoding_found.upper()}"
    
    return "FAILED"

def fix_lns_encoding(directory: str) -> None:
    """
    Purpose:
        Recursively fix encoding for all files in a directory.
    
    Args:
        directory (str): The root directory to scan.
    
    Returns:
        None
    
    Raises:
        None
    
    Rationale:
        Walks the directory tree, skipping binary and system files.
    """
    print(f"🛠️  Start fixing directory encoding: {directory}")
    directory_path = Path(directory)
    
    count_converted = 0
    count_already = 0
    count_failed = 0

    # [Traversal] Walk through the directory
    for root, _, files in os.walk(directory_path):
        for file in files:
            file_path = Path(root) / file
            
            # [Filter] Skip non-text or system files
            if file_path.suffix.lower() in ['.exe', '.dll', '.pyc', '.git', '.png', '.jpg', '.bak']:
                continue
            
            result = convert_file(file_path)
            
            # [Logging] Report result
            if result.startswith("CONVERTED") or result == "FIXED_BOM_REMOVED":
                print(f"✅ Fixed: {file_path.name} ({result})")
                count_converted += 1
            elif result == "ALREADY_UTF8":
                count_already += 1
            else:
                print(f"❌ Failed: {file_path.name} (Unknown encoding)")
                count_failed += 1

    print(f"\n📊 Fix Complete")
    print(f"Fixed: {count_converted}")
    print(f"Skipped: {count_already}")
    print(f"Failed: {count_failed}")

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python fix_lns_encoding.py <directory>")
        sys.exit(1)
    fix_lns_encoding(sys.argv[1])

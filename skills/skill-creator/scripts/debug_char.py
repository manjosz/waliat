#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
File Overview:
    Debug Character Script.
    A utility to inspect a specific file for encoding issues or specific characters.

Design Rationale:
    Simple script to pinpoint the location of replacement characters (\ufffd) in a file.
    Useful for debugging encoding corruption.

Dependencies:
    - python >= 3.14

Version Info:
    - Created: 2026-02-10 by LNS Architect
"""

import sys
from pathlib import Path

# Version Check
if sys.version_info < (3, 14):
    sys.exit("Error: This script requires Python 3.14+")

def debug_file(file_path: str) -> None:
    """
    Purpose:
        Scan a file for the Unicode Replacement Character.
    
    Args:
        file_path (str): Path to the file.
    
    Returns:
        None
    
    Raises:
        None
    
    Rationale:
        Reads file as UTF-8 and searches for \ufffd.
    """
    path = Path(file_path)
    if not path.exists():
        print(f"File not found: {path}")
        return

    try:
        with open(path, 'r', encoding='utf-8') as f:
            content = f.read()
    except UnicodeDecodeError as e:
        print(f"Unicode Decode Error: {e}")
        return

    # [Search] Look for replacement character
    if '\ufffd' in content:
        print("Found REPLACEMENT CHARACTER!")
        pos = content.find('\ufffd')
        print(f"Position: {pos}")
        # Show context (20 chars before and after)
        print(f"Context: {content[max(0, pos-20):min(len(content), pos+20)]!r}")
    else:
        print("No REPLACEMENT CHARACTER found.")

if __name__ == "__main__":
    # Hardcoded path in original script, updated to use CLI arg if provided
    default_path = r"e:\WorkSpace\VisualStudio\Kararo-2025\LNS\meta-protocols-元协议\SSRD-项目定义元协议.md"
    target = sys.argv[1] if len(sys.argv) > 1 else default_path
    debug_file(target)

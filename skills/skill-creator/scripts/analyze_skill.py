#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
File Overview:
    SKILL Content Analyzer.
    Analyzes the structure, scale, and key characteristics of a SKILL.

Design Rationale:
    Provides a quick summary of a SKILL's metadata, content length, and directory structure.
    Useful for assessing the completeness and complexity of a SKILL.

Dependencies:
    - python >= 3.14
    - pyyaml

Version Info:
    - Created: 2026-02-10 by LNS Architect
"""

import sys
import yaml
import re
from pathlib import Path

# Version Check
if sys.version_info < (3, 14):
    sys.exit("Error: This script requires Python 3.14+")

def count_words(text: str) -> int:
    """
    Purpose:
        Count words in a text string (supports mixed English/Chinese).
    
    Args:
        text (str): Input text.
    
    Returns:
        int: Word count.
    
    Raises:
        None
    
    Rationale:
        Uses regex \w+ to match words.
    """
    return len(re.findall(r'\w+', text))

def analyze_skill(skill_path: str) -> None:
    """
    Purpose:
        Analyze a SKILL directory and print a report.
    
    Args:
        skill_path (str): Path to the SKILL directory.
    
    Returns:
        None
    
    Raises:
        None
    
    Rationale:
        Checks SKILL.md for metadata and sections, README.md for stats, and subdirectories.
    """
    skill_dir = Path(skill_path)
    skill_file = skill_dir / "SKILL.md"
    readme_file = skill_dir / "README.md"
    
    print(f"📊 SKILL Analysis Report: {skill_dir.name}")
    print("-" * 40)
    
    # [Analysis] SKILL.md
    if skill_file.exists():
        with open(skill_file, 'r', encoding='utf-8') as f:
            content = f.read()
            
        # [Metadata] Extract Frontmatter
        parts = content.split('---')
        if len(parts) >= 3:
            try:
                meta = yaml.safe_load(parts[1])
                print(f"🔹 Metadata:")
                print(f"  - Name: {meta.get('name', 'N/A')}")
                print(f"  - Version: {meta.get('version', 'N/A')}")
                print(f"  - Description: {meta.get('description', 'N/A')[:100]}...")
            except Exception as e:
                print(f"⚠️ YAML Parse Failed: {e}")
                
        body = parts[2] if len(parts) >= 3 else content
        print(f"🔹 Content Stats (SKILL.md):")
        print(f"  - Char Count: {len(body)}")
        print(f"  - Word Count: {count_words(body)}")
        print(f"  - Sections: {len(re.findall(r'^#+\s', body, re.MULTILINE))}")
        
    else:
        print(f"❌ SKILL.md not found")

    # [Analysis] README.md
    if readme_file.exists():
        with open(readme_file, 'r', encoding='utf-8') as f:
            content = f.read()
        print(f"🔹 Content Stats (README.md):")
        print(f"  - Char Count: {len(content)}")
        print(f"  - Word Count: {count_words(content)}")
    else:
        print(f"⚠️ README.md not found")

    # [Structure] Scan subdirectories
    subdirs = [d.name for d in skill_dir.iterdir() if d.is_dir()]
    print(f"🔹 Directory Structure: {', '.join(subdirs)}")

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python analyze_skill.py <skill_path>")
        sys.exit(1)
    
    analyze_skill(sys.argv[1])

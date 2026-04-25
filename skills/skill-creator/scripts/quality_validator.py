#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
File Overview:
    SKILL Quality Validator.
    Validates if a SKILL effectively guides Large Models to produce high-quality content.

Design Rationale:
    Checks for specific keywords and structures known to improve LLM performance (Chain of Thought, clear context, etc.).
    Ensures the "Core Capabilities" section explicitly addresses guidance quality.

Dependencies:
    - python >= 3.14

Version Info:
    - Created: 2026-02-10 by LNS Architect
"""

import os
import re
import sys
from pathlib import Path

# Version Check
if sys.version_info < (3, 14):
    sys.exit("Error: This script requires Python 3.14+")

def validate_content_guidance_quality(skill_path: str) -> list[str]:
    """
    Purpose:
        Validate the content guidance quality of a SKILL.
    
    Args:
        skill_path (str): Path to the SKILL directory.
    
    Returns:
        list[str]: List of issues found.
    
    Raises:
        None
    
    Rationale:
        Searches for specific regex patterns in SKILL.md that indicate high-quality prompt engineering.
    """
    path = Path(skill_path)
    issues = []
    
    # [Check] SKILL.md existence
    skill_md_path = path / 'SKILL.md'
    if skill_md_path.exists():
        with open(skill_md_path, 'r', encoding='utf-8') as f:
            content = f.read()
            
        # [Keywords] Define quality indicators
        guidance_keywords = [
            r'引导大模型持续输出高质量内容',
            r'内容格式.*大模型的阅读.*理解.*生成特性',
            r'结构编排.*大模型的阅读.*理解.*生成特性', 
            r'语义组织.*大模型的阅读.*理解.*生成特性',
            r'高质量内容引导'
        ]
        
        found_guidance_elements = 0
        for keyword in guidance_keywords:
            if re.search(keyword, content, re.IGNORECASE):
                found_guidance_elements += 1
                
        if found_guidance_elements == 0:
            issues.append("⚠️  SKILL missing high-quality content guidance elements")
        else:
            print(f"✅ Found {found_guidance_elements} guidance elements")
    
    else:
        issues.append("❌ SKILL.md missing")

    # [Check] Core Capabilities Section - only check if content was loaded
    if skill_md_path.exists() and '核心能力' in content and ('引导大模型' in content or '高质量内容' in content):
        print("✅ Core Capabilities section includes guidance description")
    elif skill_md_path.exists():
        issues.append("⚠️  Core Capabilities section missing guidance description")

    return issues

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
    """
    if len(sys.argv) != 2:
        print("Usage: python quality_validator.py <skill_directory>")
        sys.exit(1)
    
    skill_path = sys.argv[1]
    issues = validate_content_guidance_quality(skill_path)
    
    if issues:
        print("\nIssues Found:")
        for i, issue in enumerate(issues, 1):
            print(f"{i}. {issue}")
        print(f"\nTotal {len(issues)} issues found.")
        sys.exit(0) # Warning only
    else:
        print("\n✅ SKILL has good content guidance quality!")
        sys.exit(0)

if __name__ == "__main__":
    main()

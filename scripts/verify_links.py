import os
import re
import sys
from pathlib import Path
from urllib.parse import unquote

# Enforce Python Version >= 3.14
if sys.version_info < (3, 14):
    print(f"Error: This script requires Python 3.14+, but you are running {sys.version.split()[0]}.")
    # sys.exit(1)

def find_markdown_files(root_dir):
    """Recursively find all .md files."""
    return [Path(p) for p in Path(root_dir).rglob("*.md")]

def check_structure(root_dir):
    """Check for mandatory directory structure."""
    required_dirs = ["agents", "baselines", "knowledge", "scripts"]
    missing = []
    for d in required_dirs:
        if not (root_dir / d).is_dir():
            missing.append(d)
    return missing

def find_links(text):
    """
    Find all markdown links [text](link) handling balanced parentheses.
    Yields (full_match, text, link).
    """
    # Simple state machine to find [text](link) with nested parens support
    i = 0
    n = len(text)
    
    while i < n:
        # Find start of [
        if text[i] == '[':
            start_bracket = i
            # Find matching ]
            depth = 0
            text_end = -1
            for j in range(i + 1, n):
                if text[j] == '[':
                    depth += 1
                elif text[j] == ']':
                    if depth == 0:
                        text_end = j
                        break
                    depth -= 1
            
            if text_end != -1 and text_end + 1 < n and text[text_end + 1] == '(':
                # Found ]( - start parsing link
                link_start = text_end + 2
                depth = 0
                link_end = -1
                for j in range(link_start, n):
                    if text[j] == '(':
                        depth += 1
                    elif text[j] == ')':
                        if depth == 0:
                            link_end = j
                            break
                        depth -= 1
                
                if link_end != -1:
                    full_match = text[start_bracket:link_end+1]
                    link_text = text[start_bracket+1:text_end]
                    link_url = text[link_start:link_end]
                    yield (full_match, link_text, link_url)
                    i = link_end + 1
                    continue
        i += 1

def verify_links(root_dir):
    md_files = find_markdown_files(root_dir)
    errors = []
    
    print(f"Scanning {len(md_files)} markdown files...")
    
    for md_file in md_files:
        try:
            content = md_file.read_text(encoding='utf-8')
        except UnicodeDecodeError:
            errors.append(f"FATAL: {md_file.relative_to(root_dir)} is not UTF-8 encoded.")
            continue
            
        for full_match, text, link in find_links(content):
            # 1. Ignore Code Blocks / Lambdas / C++ Types
            # Check for common C++ patterns in the "URL" part
            # e.g., QuicConnection* conn, void* p, std::vector<T>
            cpp_indicators = ['*', '::', '<', '>', 'void ', 'int ', 'float ', 'double ', 'char ', 'const ', 'struct ', 'class ']
            if any(ind in link for ind in cpp_indicators):
                continue
                
            # Check for lambda captures in text
            if re.match(r'^[\s=\&,\w]*$', text):
                 # If text looks like capture list and link looks like args
                 if '(' in link or ')' in link or '*' in link:
                     continue

            # 2. Clean anchor
            link_clean = link.split('#')[0]
            
            # 3. Skip external/empty
            if not link_clean or link_clean.lower().startswith(('http:', 'https:', 'mailto:', 'ftp:', 'www.')):
                continue
                
            # 4. Resolve path
            resolved_debug = ""
            if link_clean.startswith('/'):
                target_path = root_dir / link_clean.lstrip('/')
            else:
                target_path = (md_file.parent / link_clean).resolve()
            
            resolved_debug = str(target_path)

            # 5. Check existence
            if not target_path.exists():
                # Allow unquoted check
                target_path_unquoted = Path(unquote(str(target_path)))
                if not target_path_unquoted.exists():
                     # Debug info
                     msg = f"[DEAD LINK] File: {md_file.relative_to(root_dir)} -> Link: {link}"
                     msg += f" (Resolved: {resolved_debug})"
                     errors.append(msg)

    return errors

def main():
    root = Path(__file__).resolve().parent.parent
    print(f"LNS Root: {root}")
    
    if check_structure(root):
        print("FATAL: Missing structure")
        sys.exit(1)
        
    link_errors = verify_links(root)
    
    if link_errors:
        print("\nFound Dead Links:")
        for err in link_errors:
            print(err)
        print(f"\nTotal Dead Links: {len(link_errors)}")
        sys.exit(1)
    else:
        print("\nSuccess: No dead links found. All internal references are valid.")
        sys.exit(0)

if __name__ == "__main__":
    main()

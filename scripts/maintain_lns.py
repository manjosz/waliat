import sys
import argparse
from pathlib import Path

# Check for Python 3.14+ (as per LNS standard request, though current env might be lower, we warn)
if sys.version_info < (3, 14):
    print("Warning: LNS standards require Python 3.14+. Proceeding with current version for maintenance task.")

def merge_lns_to_readme(root):
    lns_path = root / "LNS.md"
    readme_path = root / "README.md"
    
    # Fallback to backup if LNS.md is missing
    if not lns_path.exists():
        backup_path = root / "LNS - 副本.md"
        if backup_path.exists():
            print(f"LNS.md missing, using {backup_path}...")
            lns_path = backup_path
        else:
            print(f"Error: {lns_path} does not exist.")
            return
        
    print(f"Reading {lns_path}...")
    content = lns_path.read_text(encoding="utf-8")
    
    # 1. Replace self-references
    content = content.replace("本文档 (`LNS.md`)", "本文档 (`README.md`)")
    content = content.replace("`LNS.md` 是 LNS 体系的最高宪法", "`README.md` 是 LNS 体系的最高宪法")
    # Adjust path reference if needed (assuming standards/LNS was old context)
    content = content.replace("针对 `standards/LNS` 目录下文档", "针对本仓库下文档")
    
    # 2. Replace Tree View and Table references
    content = content.replace("├── LNS.md", "├── README.md")
    content = content.replace("| `LNS.md` |", "| `README.md` |")
    
    # 3. Fix Directory Inconsistencies (Docs vs Reality)
    # core-baselines -> baselines
    content = content.replace("core-baselines/", "baselines/")
    content = content.replace("`core-baselines`", "`baselines`")
    
    # knowledge-base -> knowledge
    content = content.replace("knowledge-base/", "knowledge/")
    content = content.replace("`knowledge-base`", "`knowledge`")
    
    # 4. Write to README.md
    print(f"Overwriting {readme_path}...")
    readme_path.write_text(content, encoding="utf-8")
    
    # 5. Delete LNS.md
    print(f"Deleting {lns_path}...")
    lns_path.unlink()
    
    print("Merge complete: LNS.md has been merged into README.md with fixes.")

def main():
    parser = argparse.ArgumentParser(description="LNS Maintenance Tool")
    subparsers = parser.add_subparsers(dest="command", required=True)
    
    subparsers.add_parser("merge-lns", help="Merge LNS.md into README.md")
    
    args = parser.parse_args()
    
    root = Path(__file__).resolve().parent.parent
    
    if args.command == "merge-lns":
        merge_lns_to_readme(root)

if __name__ == "__main__":
    main()

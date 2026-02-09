import sys
import os
import json
import re
from pathlib import Path

if sys.version_info < (3, 14):
    sys.exit("Error: Python 3.14 or higher is required.")

errors = []

def add_err(msg):
    errors.append(msg)

def check_relative_path(name, path_str, context):
    if re.match(r'^(?i)https?://', path_str):
        return
    if re.match(r'^(?i)file://', path_str):
        add_err(f"{context} must not use file URI: {name}:{path_str}")
        return
    
    p = Path(path_str)
    if p.is_absolute():
         add_err(f"{context} path must be relative: {name}:{path_str}")
         return
         
    if '..' in path_str.split(os.sep) or '..' in path_str.split('/'):
         add_err(f"{context} path must not contain .. segments: {name}:{path_str}")

def main():
    root = Path(__file__).resolve().parent.parent
    
    for month_dir in root.iterdir():
        if month_dir.is_dir() and re.match(r'^\d{4}-\d{2}$', month_dir.name):
            for sess_dir in month_dir.iterdir():
                if not sess_dir.is_dir():
                    continue
                    
                name = sess_dir.name
                if not re.match(r'^\d{8}-\d{2,}-[a-z0-9-]+$', name):
                    add_err(f"bad session dir name: {name}")
                    
                index_md = sess_dir / "index.md"
                index_jsonl = sess_dir / "index.jsonl"
                manifest = sess_dir / "manifest.json"
                
                if not index_md.exists(): add_err(f"missing index.md: {name}")
                if not index_jsonl.exists(): add_err(f"missing index.jsonl: {name}")
                if not manifest.exists(): 
                    add_err(f"missing manifest.json: {name}")
                else:
                    try:
                        mf = json.loads(manifest.read_text(encoding='utf-8'))
                        if not mf.get("id"): add_err(f"missing id in manifest: {name}")
                        if not mf.get("topic"): add_err(f"missing topic in manifest: {name}")
                        if not mf.get("timezone"): add_err(f"missing timezone in manifest: {name}")
                        if not mf.get("participants"): add_err(f"missing participants in manifest: {name}")
                        
                        for a in mf.get("assets", []):
                            check_relative_path(name, str(a), "asset")
                    except Exception:
                        add_err(f"invalid manifest json: {name}")
                        
                if index_jsonl.exists():
                    try:
                        lines = index_jsonl.read_text(encoding='utf-8').splitlines()
                        for i, ln in enumerate(lines, 1):
                            if not ln.strip(): continue
                            try:
                                obj = json.loads(ln)
                                if not obj.get("message_id"): add_err(f"missing message_id: {name}#{i}")
                                if not obj.get("session_id"): add_err(f"missing session_id: {name}#{i}")
                                if not obj.get("timestamp"): add_err(f"missing timestamp: {name}#{i}")
                                if not obj.get("role"): add_err(f"missing role: {name}#{i}")
                                if not obj.get("content"): add_err(f"missing content: {name}#{i}")
                                
                                for r in obj.get("references", []):
                                    check_relative_path(name, str(r.get("uri", "")), f"reference {i}")
                            except json.JSONDecodeError:
                                add_err(f"invalid json syntax: {name}#{i}")
                    except Exception:
                        pass

                if index_md.exists():
                    try:
                        md_lines = index_md.read_text(encoding='utf-8').splitlines()
                        for j, ln in enumerate(md_lines, 1):
                            # Regex for [text](url) or ![text](url)
                            matches = re.findall(r'!\[[^\]]*\]\(([^)]+)\)|\[[^\]]*\]\(([^)]+)\)', ln)
                            for m in matches:
                                url = m[0] or m[1]
                                if not url or not url.strip(): continue
                                check_relative_path(name, url, f"markdown link {j}")
                    except Exception:
                        pass

    if errors:
        for e in errors:
            print(e)
        print(f"errors: {len(errors)}")
        sys.exit(1)
    else:
        print("lint ok")

if __name__ == '__main__':
    main()

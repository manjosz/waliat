import sys
import os
import json
import argparse
import re
from pathlib import Path

if sys.version_info < (3, 14):
    sys.exit("Error: Python 3.14 or higher is required.")

def main():
    # Assumes script is in tools/
    root = Path(__file__).resolve().parent.parent
    index_dir = root / "index"
    index_dir.mkdir(parents=True, exist_ok=True)
    
    sessions = []
    
    # Iterate YYYY-MM directories
    for month_dir in root.iterdir():
        if month_dir.is_dir() and re.match(r'^\d{4}-\d{2}$', month_dir.name):
            for sess_dir in month_dir.iterdir():
                if sess_dir.is_dir():
                    manifest = sess_dir / "manifest.json"
                    if manifest.exists():
                        try:
                            mf = json.loads(manifest.read_text(encoding='utf-8'))
                            sessions.append({
                                "id": mf.get("id"),
                                "topic": mf.get("topic"),
                                "started_at": mf.get("started_at"),
                                "ended_at": mf.get("ended_at"),
                                "timezone": mf.get("timezone"),
                                "participants": mf.get("participants"),
                                "confidentiality": mf.get("confidentiality"),
                                "retention": mf.get("retention"),
                                "tags": mf.get("tags"),
                                "month": month_dir.name,
                                "session_dir": sess_dir.name,
                                "day_file": mf.get("day_file")
                            })
                        except Exception:
                            pass
                            
    out_path = index_dir / "sessions.index.json"
    out_path.write_text(json.dumps(sessions, indent=2, ensure_ascii=False), encoding='utf-8')
    print(f"Sessions indexed: {len(sessions)}")

if __name__ == '__main__':
    main()

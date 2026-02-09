import sys
import os
import json
import argparse
import subprocess
from pathlib import Path

if sys.version_info < (3, 14):
    sys.exit("Error: Python 3.14 or higher is required.")

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--query', '-q')
    parser.add_argument('--tag', '-t')
    parser.add_argument('--open', action='store_true')
    args = parser.parse_args()
    
    root = Path(__file__).resolve().parent.parent
    index_path = root / "index" / "sessions.index.json"
    
    if not index_path.exists():
        sys.exit("Index not found. Please run build_sessions_index.py first.")
        
    sessions = json.loads(index_path.read_text(encoding='utf-8'))
    
    if args.query:
        q = args.query.lower()
        sessions = [s for s in sessions if q in s.get('topic', '').lower() or q in s.get('id', '').lower()]
        
    if args.tag:
        t = args.tag.lower()
        sessions = [s for s in sessions if t in (tag.lower() for tag in s.get('tags', []) if tag)]
        
    # Display
    print(f"{'ID':<15} {'Topic':<40} {'Month':<10} {'Started':<20}")
    print("-" * 90)
    for s in sessions:
        print(f"{s.get('id', ''):<15} {s.get('topic', '')[:38]:<40} {s.get('month', ''):<10} {s.get('started_at', '')[:19]:<20}")
        
    if args.open and sessions:
        # Sort by started_at descending
        sessions.sort(key=lambda x: x.get('started_at', ''), reverse=True)
        target = sessions[0]
        
        if len(sessions) > 1:
            print(f"Warning: Multiple matches found. Opening the most recent one: {target['id']} - {target['topic']}")
            
        sess_path = root / target['month'] / target['session_dir']
        index_md = sess_path / "index.md"
        
        path_to_open = index_md if index_md.exists() else sess_path
        
        if sys.platform == 'win32':
            os.startfile(path_to_open)
        elif sys.platform == 'darwin':
            subprocess.call(['open', str(path_to_open)])
        else:
            subprocess.call(['xdg-open', str(path_to_open)])

if __name__ == '__main__':
    main()

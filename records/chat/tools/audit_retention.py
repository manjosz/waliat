import sys
import os
import json
import argparse
import datetime
import shutil
from pathlib import Path

if sys.version_info < (3, 14):
    sys.exit("Error: Python 3.14 or higher is required.")

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--delete', action='store_true')
    args = parser.parse_args()
    
    root = Path(__file__).resolve().parent.parent
    index_path = root / "index" / "sessions.index.json"
    
    if not index_path.exists():
        sys.exit("Index not found. Please run build_sessions_index.py first.")
        
    sessions = json.loads(index_path.read_text(encoding='utf-8'))
    now = datetime.datetime.now()
    expired = []
    
    for sess in sessions:
        if not sess.get('ended_at'):
            continue
            
        try:
            # Handle timezone format potentially having space instead of T or other variants
            # But we generated it with isoformat, so it should be fine.
            # However, older python versions might struggle with strict ISO.
            # We are on 3.14 so fromisoformat handles almost everything.
            end = datetime.datetime.fromisoformat(sess['ended_at'])
            
            if end.tzinfo:
                now_aware = now.astimezone(end.tzinfo)
                age = (now_aware - end).days
            else:
                age = (now - end).days
        except Exception:
            continue
            
        policy = sess.get('retention', 'standard-2y')
        limit_days = 730
        
        if policy == 'confidential': limit_days = 365
        elif policy == 'internal': limit_days = 730
        elif policy == 'standard-2y': limit_days = 730
        elif policy == 'public': limit_days = 3650
        
        if age > limit_days:
            expired.append({
                "id": sess['id'],
                "topic": sess['topic'],
                "ended_at": sess['ended_at'],
                "age_days": age,
                "limit_days": limit_days,
                "path": root / sess['month'] / sess['session_dir']
            })
            
    if not expired:
        print("No expired sessions found.")
        sys.exit(0)
        
    print(f"Found {len(expired)} expired sessions:")
    print(f"{'ID':<15} {'Topic':<40} {'Ended':<20} {'Age':<5} {'Limit':<5}")
    print("-" * 90)
    for e in expired:
        print(f"{e['id']:<15} {e['topic'][:38]:<40} {e['ended_at'][:19]:<20} {e['age_days']:<5} {e['limit_days']:<5}")
        
    if args.delete:
        for item in expired:
            print(f"Deleting {item['path']}...")
            if item['path'].exists():
                shutil.rmtree(item['path'])
        print("Cleanup complete. Please rebuild index.")
    else:
        print("Run with --delete to remove these sessions.")

if __name__ == '__main__':
    main()

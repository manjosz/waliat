import psycopg2
from pathlib import Path

conn = psycopg2.connect(host='localhost', database='postgres', user='postgres')
conn.autocommit = True
cur = conn.cursor()

cur.execute("SELECT 1 FROM pg_database WHERE datname = 'wali-agents-memory'")
if not cur.fetchone():
    cur.execute('CREATE DATABASE "wali-agents-memory"')
    print('数据库创建成功')
else:
    print('数据库已存在')
conn.close()

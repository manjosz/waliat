import psycopg2

with open(r"e:\solo-park\third-party-lns\wali-lns\skills\skl-agents-memory\setup\sql\init_database.sql", "r", encoding="utf-8") as f:
    sql = f.read()

conn = psycopg2.connect(host='localhost', database='wali-agents-memory', user='postgres')
cur = conn.cursor()
cur.execute(sql)
conn.commit()
print("SQL 执行成功")
conn.close()

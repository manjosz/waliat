import psycopg2

conn = psycopg2.connect(host='localhost', database='wali-agents-memory', user='postgres')
conn.autocommit = True
cur = conn.cursor()

# 读取并执行 SQL
with open(r"e:\solo-park\third-party-lns\wali-lns\skills\skl-agents-memory\setup\sql\init_database.sql", "r", encoding="utf-8") as f:
    sql = f.read()

# 只执行新增的表
new_tables = [
    "memory_access_logs",
    "memory_sessions",
    "memory_system_config",
    "agent_capabilities",
    "agent_relationships",
    "agent_tasks",
    "evolution_history"
]

for table in new_tables:
    try:
        # 检查表是否存在
        cur.execute(f"""
            SELECT EXISTS (
                SELECT FROM information_schema.tables 
                WHERE table_schema = 'public' 
                AND table_name = '{table}'
            )
        """)
        exists = cur.fetchone()[0]
        if exists:
            print(f"✅ 表 {table} 已存在")
        else:
            print(f"⏳ 表 {table} 不存在，需要重建数据库")
    except Exception as e:
        print(f"❌ 检查 {table} 失败: {e}")

conn.close()

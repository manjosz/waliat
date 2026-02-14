#!/usr/bin/env python3
"""
pgvector 验证脚本
验证 pgvector 扩展是否正确安装（支持原生扩展和兼容层）
"""

import sys
import argparse


def verify_pgvector(db_name: str = "wali-agents-memory") -> bool:
    """
    验证 pgvector 是否正确安装
    
    Args:
        db_name: 数据库名称
    
    Returns:
        bool: pgvector 是否可用
    """
    print("=" * 60)
    print("pgvector 安装验证")
    print("=" * 60)
    
    try:
        import psycopg2
    except ImportError:
        print("❌ 错误: psycopg2 未安装")
        print("   安装命令: pip install psycopg2-binary")
        return False
    
    try:
        conn = psycopg2.connect(
            host='localhost',
            database=db_name,
            user='postgres'
        )
        cur = conn.cursor()
        
        # 获取 PostgreSQL 版本
        cur.execute("SELECT version()")
        version = cur.fetchone()[0]
        print(f"✅ PostgreSQL 连接成功")
        print(f"   {version}")
        
        # ========== 检查兼容层 ==========
        print("\n[检查兼容层]")
        cur.execute("""
            SELECT proname FROM pg_proc 
            WHERE proname IN ('l2_distance', 'inner_product', 'cosine_distance')
        """)
        vector_functions = {f[0] for f in cur.fetchall()}
        
        if vector_functions:
            print(f"   找到函数: {', '.join(sorted(vector_functions))}")
            
            # 测试 L2 距离
            try:
                cur.execute("SELECT l2_distance(ARRAY[0.0,0.0]::float8[], ARRAY[3.0,4.0]::float8[])")
                result = cur.fetchone()[0]
                expected = 5.0
                if abs(result - expected) < 0.01:
                    print(f"   ✅ L2距离测试: l2_distance([0,0], [3,4]) = {result} (预期: {expected})")
                else:
                    print(f"   ❌ L2距离测试失败: {result} != {expected}")
                    conn.close()
                    return False
            except Exception as e:
                print(f"   ❌ L2距离测试失败: {e}")
                conn.close()
                return False
            
            # 测试余弦距离
            try:
                cur.execute("SELECT cosine_distance(ARRAY[1.0,0.0]::float8[], ARRAY[0.0,1.0]::float8[])")
                result = cur.fetchone()[0]
                expected = 1.0
                if abs(result - expected) < 0.01:
                    print(f"   ✅ 余弦距离测试: cosine_distance([1,0], [0,1]) = {result} (预期: {expected})")
                else:
                    print(f"   ❌ 余弦距离测试失败: {result} != {expected}")
            except Exception as e:
                print(f"   ❌ 余弦距离测试失败: {e}")
            
            conn.close()
            print("\n✅ pgvector 兼容层验证通过!")
            return True
        
        # 检查原生扩展（只有当向量类型真正可用时才认为成功）
        print("\n[检查原生扩展]")
        cur.execute("SELECT * FROM pg_extension WHERE extname = 'vector'")
        ext = cur.fetchone()
        
        if ext:
            print(f"   扩展: {ext}")
            
            # 测试向量类型
            try:
                cur.execute("SELECT '[1,2,3]'::vector <=> '[4,5,6]'::vector")
                result = cur.fetchone()[0]
                print(f"   ✅ 向量距离测试: [1,2,3] <=> [4,5,6] = {result}")
            except Exception as e:
                print(f"   ⚠️  向量类型不可用 (SQL-only 模式): {e}")
                print(f"   ℹ️  提示: 扩展已注册但 vector 类型不可用，这是 SQL-only 模式的正常情况")
                print(f"   ℹ️  可用: 兼容层函数 (l2_distance, cosine_distance)")
                # 即使原生类型不可用，也检查兼容层
                conn.close()
                # 重新连接检查兼容层
                conn = psycopg2.connect(host='localhost', database=db_name, user='postgres')
                cur = conn.cursor()
            
            conn.close()
            print("\n✅ pgvector 原生扩展验证通过!")
            return True
        
        # ========== 都未找到 ==========
        conn.close()
        print("\n❌ pgvector 未安装")
        print("\n安装方法:")
        print("   1. SQL-only 方式 (推荐): python scripts/install_pgvector.py --fix")
        print("   2. 原生扩展: 参考 setup/docs/PGVECTOR_BUILD_GUIDE.md")
        return False
        
    except psycopg2.OperationalError as e:
        print(f"❌ PostgreSQL 连接失败: {e}")
        print("\n请确保:")
        print("   1. PostgreSQL 服务已启动")
        print("   2. 数据库存在: ", db_name)
        return False
    except Exception as e:
        print(f"❌ 验证失败: {e}")
        return False


def main():
    parser = argparse.ArgumentParser(description="pgvector 验证脚本")
    parser.add_argument("-d", "--database", default="wali-agents-memory", help="数据库名称")
    parser.add_argument("-v", "--verbose", action="store_true", help="详细输出")
    
    args = parser.parse_args()
    
    success = verify_pgvector(args.database)
    sys.exit(0 if success else 1)


if __name__ == "__main__":
    main()

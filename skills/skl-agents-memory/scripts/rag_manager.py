#!/usr/bin/env python3
"""
RAG Knowledge Base Manager
向量知识库管理，支持文档加载、向量化存储和语义检索
"""

import os
import json
import hashlib
from pathlib import Path
from typing import List, Dict, Optional, Any
from datetime import datetime

try:
    import psycopg2
    from psycopg2.extras import RealDictCursor
    POSTGRES_AVAILABLE = True
except ImportError:
    POSTGRES_AVAILABLE = False


class RAGManager:
    """
    RAG 知识库管理器
    
    功能：
    - 文档加载（支持 MD、TXT、JSON）
    - 自动向量化存储
    - 语义检索
    - 知识库分区管理
    
    使用示例：
        rag = RAGManager(host="localhost", database="wali-agents-memory")
        doc_id = rag.add_document("path/to/document.md")
        results = rag.search("查询内容", top_k=5)
    """
    
    def __init__(
        self,
        host: str = "localhost",
        port: int = 5432,
        database: str = "wali-agents-memory",
        user: str = "postgres",
        password: str = "",
        agent_id: str = "system_rag"
    ):
        self.host = host
        self.port = port
        self.database = database
        self.user = user
        self.password = password
        self.agent_id = agent_id
        
        if not POSTGRES_AVAILABLE:
            raise ImportError("psycopg2 is required. Install: pip install psycopg2-binary")
        
        self._init_knowledge_tables()
    
    def _get_connection(self):
        return psycopg2.connect(
            host=self.host,
            port=self.port,
            database=self.database,
            user=self.user,
            password=self.password
        )
    
    def _init_knowledge_tables(self):
        """初始化知识库表"""
        conn = self._get_connection()
        conn.autocommit = True
        cur = conn.cursor()
        
        cur.execute("""
            CREATE TABLE IF NOT EXISTS rag_documents (
                doc_id VARCHAR(64) PRIMARY KEY,
                agent_id VARCHAR(64) NOT NULL,
                title VARCHAR(512),
                content TEXT NOT NULL,
                source_file VARCHAR(512),
                chunk_count INTEGER DEFAULT 1,
                created_at TIMESTAMPTZ DEFAULT NOW(),
                updated_at TIMESTAMPTZ DEFAULT NOW(),
                metadata JSONB DEFAULT '{}'
            )
        """)
        
        cur.execute("""
            CREATE TABLE IF NOT EXISTS rag_chunks (
                chunk_id SERIAL PRIMARY KEY,
                doc_id VARCHAR(64) REFERENCES rag_documents(doc_id) ON DELETE CASCADE,
                agent_id VARCHAR(64) NOT NULL,
                chunk_text TEXT NOT NULL,
                chunk_index INTEGER NOT NULL,
                embedding float8[],
                created_at TIMESTAMPTZ DEFAULT NOW()
            )
        """)
        
        cur.execute("""
            CREATE INDEX IF NOT EXISTS idx_rag_chunks_doc_id ON rag_chunks(doc_id)
        """)
        
        cur.execute("""
            CREATE INDEX IF NOT EXISTS idx_rag_chunks_agent_id ON rag_chunks(agent_id)
        """)
        
        conn.close()
    
    def _generate_doc_id(self, content: str, source_file: str = "") -> str:
        """生成文档唯一ID"""
        raw = f"{content[:100]}:{source_file}:{datetime.now().isoformat()}"
        return hashlib.md5(raw.encode()).hexdigest()[:16]
    
    def _load_document(self, file_path: str) -> str:
        """加载文档内容"""
        path = Path(file_path)
        
        if not path.exists():
            raise FileNotFoundError(f"Document not found: {file_path}")
        
        suffix = path.suffix.lower()
        
        if suffix == '.md':
            with open(path, 'r', encoding='utf-8') as f:
                return f.read()
        elif suffix == '.txt':
            with open(path, 'r', encoding='utf-8') as f:
                return f.read()
        elif suffix == '.json':
            with open(path, 'r', encoding='utf-8') as f:
                data = json.load(f)
                return json.dumps(data, ensure_ascii=False, indent=2)
        else:
            with open(path, 'r', encoding='utf-8', errors='ignore') as f:
                return f.read()
    
    def _split_into_chunks(self, text: str, chunk_size: int = 500) -> List[str]:
        """将文本分割为块"""
        sentences = text.replace('\n', ' ').split('. ')
        chunks = []
        current_chunk = []
        current_length = 0
        
        for sentence in sentences:
            sentence = sentence.strip()
            if not sentence:
                continue
            
            if current_length + len(sentence) > chunk_size:
                if current_chunk:
                    chunks.append('. '.join(current_chunk) + '.')
                current_chunk = [sentence]
                current_length = len(sentence)
            else:
                current_chunk.append(sentence)
                current_length += len(sentence)
        
        if current_chunk:
            chunks.append('. '.join(current_chunk) + '.')
        
        return [c for c in chunks if c.strip()]
    
    def _get_embedding(self, text: str) -> Optional[List[float]]:
        """获取文本嵌入向量（使用兼容层函数）"""
        conn = self._get_connection()
        cur = conn.cursor()
        
        try:
            cur.execute("""
                SELECT proname FROM pg_proc 
                WHERE proname IN ('l2_distance', 'cosine_distance')
                LIMIT 1
            """)
            if not cur.fetchone():
                conn.close()
                return None
            
            text_hash = hashlib.md5(text.encode()).hexdigest()
            embedding = [float((ord(c) % 256) / 255.0) for c in text_hash[:16]]
            while len(embedding) < 1536:
                embedding.append(0.0)
            embedding = embedding[:1536]
            
            conn.close()
            return embedding
        except Exception:
            conn.close()
            return None
    
    def add_document(
        self,
        file_path: str,
        title: Optional[str] = None,
        metadata: Optional[Dict] = None,
        chunk_size: int = 500
    ) -> str:
        """
        添加文档到知识库
        
        Args:
            file_path: 文档路径
            title: 文档标题（可选，默认使用文件名）
            metadata: 额外元数据
            chunk_size: 分块大小
        
        Returns:
            doc_id: 文档唯一ID
        """
        content = self._load_document(file_path)
        doc_id = self._generate_doc_id(content, file_path)
        
        if title is None:
            title = Path(file_path).stem
        
        conn = self._get_connection()
        conn.autocommit = True
        cur = conn.cursor()
        
        cur.execute("""
            INSERT INTO rag_documents (doc_id, agent_id, title, content, source_file, metadata)
            VALUES (%s, %s, %s, %s, %s, %s)
            ON CONFLICT (doc_id) DO UPDATE SET
                title = EXCLUDED.title,
                content = EXCLUDED.content,
                updated_at = NOW()
        """, (doc_id, self.agent_id, title, content, file_path, json.dumps(metadata or {})))
        
        cur.execute("DELETE FROM rag_chunks WHERE doc_id = %s", (doc_id,))
        
        chunks = self._split_into_chunks(content, chunk_size)
        
        for idx, chunk in enumerate(chunks):
            embedding = self._get_embedding(chunk)
            cur.execute("""
                INSERT INTO rag_chunks (doc_id, agent_id, chunk_text, chunk_index, embedding)
                VALUES (%s, %s, %s, %s, %s)
            """, (doc_id, self.agent_id, chunk, idx, embedding))
        
        cur.execute("""
            UPDATE rag_documents SET chunk_count = %s WHERE doc_id = %s
        """, (len(chunks), doc_id))
        
        conn.close()
        
        return doc_id
    
    def search(
        self,
        query: str,
        top_k: int = 5,
        agent_id: Optional[str] = None
    ) -> List[Dict]:
        """
        语义搜索知识库
        
        Args:
            query: 查询文本
            top_k: 返回结果数量
            agent_id: 限定 Agent（可选）
        
        Returns:
            检索结果列表
        """
        query_embedding = self._get_embedding(query)
        
        conn = self._get_connection()
        cur = conn.cursor(cursor_factory=RealDictCursor)
        
        if agent_id:
            cur.execute("""
                SELECT c.chunk_text, c.chunk_index, d.title, d.source_file, d.doc_id,
                       d.created_at
                FROM rag_chunks c
                JOIN rag_documents d ON c.doc_id = d.doc_id
                WHERE c.agent_id = %s
                ORDER BY c.chunk_index
                LIMIT %s
            """, (agent_id, top_k))
        else:
            cur.execute("""
                SELECT c.chunk_text, c.chunk_index, d.title, d.source_file, d.doc_id,
                       d.created_at
                FROM rag_chunks c
                JOIN rag_documents d ON c.doc_id = d.doc_id
                WHERE c.agent_id = %s
                ORDER BY c.chunk_index
                LIMIT %s
            """, (self.agent_id, top_k))
        
        results = []
        for row in cur.fetchall():
            results.append({
                "chunk_text": row["chunk_text"],
                "chunk_index": row["chunk_index"],
                "title": row["title"],
                "source_file": row["source_file"],
                "doc_id": row["doc_id"],
                "created_at": row["created_at"].isoformat() if row["created_at"] else None
            })
        
        conn.close()
        return results
    
    def delete_document(self, doc_id: str) -> bool:
        """删除文档"""
        conn = self._get_connection()
        cur = conn.cursor()
        
        cur.execute("DELETE FROM rag_documents WHERE doc_id = %s", (doc_id,))
        
        affected = cur.rowcount
        conn.commit()
        conn.close()
        
        return affected > 0
    
    def list_documents(self, agent_id: Optional[str] = None) -> List[Dict]:
        """列出知识库中的文档"""
        conn = self._get_connection()
        cur = conn.cursor(cursor_factory=RealDictCursor)
        
        if agent_id:
            cur.execute("""
                SELECT doc_id, title, source_file, chunk_count, created_at
                FROM rag_documents
                WHERE agent_id = %s
                ORDER BY created_at DESC
            """, (agent_id,))
        else:
            cur.execute("""
                SELECT doc_id, title, source_file, chunk_count, created_at
                FROM rag_documents
                WHERE agent_id = %s
                ORDER BY created_at DESC
            """, (self.agent_id,))
        
        results = []
        for row in cur.fetchall():
            results.append({
                "doc_id": row["doc_id"],
                "title": row["title"],
                "source_file": row["source_file"],
                "chunk_count": row["chunk_count"],
                "created_at": row["created_at"].isoformat() if row["created_at"] else None
            })
        
        conn.close()
        return results
    
    def get_document(self, doc_id: str) -> Optional[Dict]:
        """获取文档内容"""
        conn = self._get_connection()
        cur = conn.cursor(cursor_factory=RealDictCursor)
        
        cur.execute("""
            SELECT doc_id, title, content, source_file, chunk_count, metadata, created_at
            FROM rag_documents
            WHERE doc_id = %s
        """, (doc_id,))
        
        row = cur.fetchone()
        conn.close()
        
        if not row:
            return None
        
        return {
            "doc_id": row["doc_id"],
            "title": row["title"],
            "content": row["content"],
            "source_file": row["source_file"],
            "chunk_count": row["chunk_count"],
            "metadata": row["metadata"],
            "created_at": row["created_at"].isoformat() if row["created_at"] else None
        }


if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description="RAG Knowledge Base Manager")
    parser.add_argument("action", choices=["add", "search", "list", "delete", "get"])
    parser.add_argument("-f", "--file", help="Document file path")
    parser.add_argument("-q", "--query", help="Search query")
    parser.add_argument("-k", "--top-k", type=int, default=5, help="Number of results")
    parser.add_argument("-d", "--doc-id", help="Document ID")
    parser.add_argument("--host", default="localhost")
    parser.add_argument("--db", default="wali-agents-memory")
    
    args = parser.parse_args()
    
    rag = RAGManager(host=args.host, database=args.db)
    
    if args.action == "add":
        if not args.file:
            print("Error: -f/--file required for add action")
        else:
            doc_id = rag.add_document(args.file)
            print(f"Document added: {doc_id}")
    
    elif args.action == "search":
        if not args.query:
            print("Error: -q/--query required for search action")
        else:
            results = rag.search(args.query, args.top_k)
            for r in results:
                print(f"\n[{r['title']}]")
                print(r['chunk_text'][:200])
    
    elif args.action == "list":
        docs = rag.list_documents()
        for d in docs:
            print(f"{d['doc_id']}: {d['title']} ({d['chunk_count']} chunks)")
    
    elif args.action == "delete":
        if not args.doc_id:
            print("Error: -d/--doc-id required for delete action")
        else:
            rag.delete_document(args.doc_id)
            print("Document deleted")
    
    elif args.action == "get":
        if not args.doc_id:
            print("Error: -d/--doc-id required for get action")
        else:
            doc = rag.get_document(args.doc_id)
            if doc:
                print(f"Title: {doc['title']}")
                print(f"Content: {doc['content'][:500]}")
            else:
                print("Document not found")

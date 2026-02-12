import hashlib
import numpy as np
from typing import List

class LocalEmbedding:
    """
    本地化确定性嵌入生成器 (Zero-Dependency)
    
    使用字符串哈希和确定性随机映射生成向量。
    保证相同文本生成相同向量，且不同文本具有一定的伪随机区分度。
    适用于断网环境下的结构测试、去重检查和离线检索验证。
    """
    
    @staticmethod
    def generate(text: str, dimension: int = 1536) -> List[float]:
        # 使用 SHA-256 确保确定性
        hash_obj = hashlib.sha256(text.encode('utf-8'))
        seed = int(hash_obj.hexdigest(), 16) % (2**32)
        
        # 确定性种子生成的伪随机向量
        rng = np.random.default_rng(seed)
        vector = rng.standard_normal(dimension)
        
        # L2 归一化 (余弦相似度 = 点积)
        norm = np.linalg.norm(vector)
        if norm > 0:
            vector = vector / norm
            
        return vector.tolist()

    @staticmethod
    def fallback_generate(text: str, dimension: int = 1536) -> List[float]:
        """纯 Python 降级实现 (不依赖 numpy)"""
        hash_obj = hashlib.sha256(text.encode('utf-8'))
        seed_str = hash_obj.hexdigest()
        
        vector = []
        for i in range(dimension):
            # 简单的线性同余生成器模拟
            val_str = seed_str[i % 64] + seed_str[(i+1) % 64]
            val = int(val_str, 16) / 255.0
            vector.append(val - 0.5)
            
        # 简单长度归一化
        sq_sum = sum(v*v for v in vector)
        mag = sq_sum**0.5
        if mag > 0:
            vector = [v/mag for v in vector]
            
        return vector

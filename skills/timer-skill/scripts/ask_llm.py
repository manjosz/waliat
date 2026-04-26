#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""询问大模型脚本"""

import sys
import os
import time

def ask_llm(question):
    """询问大模型"""
    print(f"🤖 输入: {question}")
    print("⏳ 正在思考...")
    
    # 模拟大模型响应（可替换为真实API调用）
    time.sleep(1)
    
    responses = [
        "是的，我刚刚更新了记忆！",
        "记忆已同步完成。",
        "记忆系统正在运行中。",
        "已更新最新信息。",
        "记忆状态：正常。"
    ]
    
    # 返回一个模拟响应
    response = responses[int(time.time()) % len(responses)]
    print(f"💬 输出: {response}")
    return response

def main():
    if len(sys.argv) < 2:
        print("用法: python ask_llm.py <问题>")
        sys.exit(1)
    
    question = " ".join(sys.argv[1:])
    ask_llm(question)
    sys.exit(0)

if __name__ == '__main__':
    main()
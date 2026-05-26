import urllib.request
import json
import ssl
import os

# 创建 SSL 上下文以忽略证书验证
ctx = ssl.create_default_context()
ctx.check_hostname = False
ctx.verify_mode = ssl.CERT_NONE

# 读取凭证
def get_credentials():
    """获取 API 凭证"""
    client_id = os.environ.get('IMA_OPENAPI_CLIENTID')
    api_key = os.environ.get('IMA_OPENAPI_APIKEY')
    
    if not client_id or not api_key:
        try:
            client_id = open(os.path.expanduser('~/.config/ima/client_id'), encoding='utf-8-sig').read().strip()
            api_key = open(os.path.expanduser('~/.config/ima/api_key'), encoding='utf-8-sig').read().strip()
        except Exception as e:
            print(f"获取凭证失败: {e}")
            return None, None
    
    return client_id, api_key

# 调用 API
def call_api(url, body, headers):
    """调用 API"""
    try:
        req = urllib.request.Request(url, data=json.dumps(body).encode('utf-8'), headers=headers, method='POST')
        with urllib.request.urlopen(req, context=ctx, timeout=30) as resp:
            data = json.loads(resp.read().decode('utf-8'))
            return data
    except Exception as e:
        print(f"API 调用失败: {e}")
        return None

# 获取知识库列表
def get_knowledge_bases():
    """获取知识库列表"""
    client_id, api_key = get_credentials()
    if not client_id or not api_key:
        return []
    
    headers = {
        'ima-openapi-clientid': client_id,
        'ima-openapi-apikey': api_key,
        'Content-Type': 'application/json; charset=utf-8'
    }
    
    url = 'https://ima.qq.com/openapi/wiki/v1/search_knowledge_base'
    body = {
        'query': '',  # 空查询获取所有知识库
        'cursor': '',  # 首次请求传空字符串
        'limit': 20    # 符合 API 要求的范围 (0, 20]
    }
    
    result = call_api(url, body, headers)
    
    if result and result.get('code') == 0:
        # 处理返回的数据格式
        info_list = result.get('data', {}).get('info_list', [])
        # 转换字段名
        converted_list = []
        for item in info_list:
            converted_list.append({
                'id': item.get('kb_id'),
                'name': item.get('kb_name'),
                'description': item.get('description'),
                'creator': item.get('creator'),
                'role_type': item.get('role_type'),
                'content_count': item.get('content_count')
            })
        return converted_list
    
    return []

# 主函数
def main():
    """主函数"""
    print("=== 获取知识库列表 ===")
    
    knowledge_bases = get_knowledge_bases()
    
    if not knowledge_bases:
        print("❌ 未获取到知识库列表")
        return
    
    print(f"\n找到 {len(knowledge_bases)} 个知识库:")
    
    for i, kb in enumerate(knowledge_bases, 1):
        print(f"\n{i}. {kb.get('name', '未命名知识库')}")
        print(f"   ID: {kb.get('id')}")
        print(f"   描述: {kb.get('description', '无')}")
        print(f"   创建者: {kb.get('creator', '未知')}")
        print(f"   角色: {kb.get('role_type', '未知')}")
        print(f"   内容数: {kb.get('content_count', '0')}")

if __name__ == '__main__':
    main()

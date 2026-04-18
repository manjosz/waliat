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
        'query': '',
        'cursor': '',
        'limit': 20
    }
    
    result = call_api(url, body, headers)
    
    if result and result.get('code') == 0:
        info_list = result.get('data', {}).get('info_list', [])
        converted_list = []
        for item in info_list:
            converted_list.append({
                'id': item.get('kb_id'),
                'name': item.get('kb_name')
            })
        return converted_list
    
    return []

# 获取知识库内容
def get_knowledge_content(kb_id, folder_id=None):
    """获取知识库内容"""
    client_id, api_key = get_credentials()
    if not client_id or not api_key:
        return {}
    
    headers = {
        'ima-openapi-clientid': client_id,
        'ima-openapi-apikey': api_key,
        'Content-Type': 'application/json; charset=utf-8'
    }
    
    url = 'https://ima.qq.com/openapi/wiki/v1/get_knowledge_list'
    body = {
        'knowledge_base_id': kb_id,
        'cursor': '',
        'limit': 20
    }
    
    if folder_id:
        body['folder_id'] = folder_id
    
    result = call_api(url, body, headers)
    
    if result and result.get('code') == 0:
        return result.get('data', {})
    
    return {}

# 显示内容
def display_content(content, indent=0):
    """显示知识库内容"""
    knowledge_list = content.get('knowledge_list', [])
    
    if not knowledge_list:
        print(f"{'  ' * indent}📭 空")
        return
    
    for item in knowledge_list:
        title = item.get('title', '未命名')
        media_id = item.get('media_id', 'N/A')
        media_type = item.get('media_type', 0)
        
        # 媒体类型映射
        media_type_map = {
            1: 'PDF',
            2: '网页',
            3: 'Word',
            4: 'PPT',
            5: 'Excel',
            9: '图片',
            11: '笔记',
            99: '文件夹'
        }
        
        media_type_str = media_type_map.get(media_type, f'未知类型({media_type})')
        
        if media_type == 99:
            # 文件夹
            print(f"{'  ' * indent}📁 {title} ({media_type_str})")
            # 递归获取文件夹内容
            folder_id = item.get('folder_id') or (item.get('media_id', '').replace('folder_', '') if item.get('media_id', '').startswith('folder_') else None)
            if folder_id:
                folder_content = get_knowledge_content(content.get('knowledge_base_id', ''), folder_id)
                display_content(folder_content, indent + 1)
        else:
            # 文件
            print(f"{'  ' * indent}📄 {title} ({media_type_str})")

# 主函数
def main():
    """主函数"""
    print("=== 列出 ZLMediaKit项目分析 知识库内容 ===")
    
    # 获取知识库列表
    knowledge_bases = get_knowledge_bases()
    
    # 找到 ZLMediaKit项目分析 知识库
    zlm_kb = None
    for kb in knowledge_bases:
        if kb.get('name') == 'ZLMediaKit项目分析':
            zlm_kb = kb
            break
    
    if not zlm_kb:
        print("未找到 ZLMediaKit项目分析 知识库")
        return
    
    kb_id = zlm_kb.get('id')
    print(f"找到 ZLMediaKit项目分析 知识库，ID: {kb_id}")
    
    # 获取根目录内容
    content = get_knowledge_content(kb_id)
    
    if not content:
        print("获取知识库内容失败")
        return
    
    print("\n知识库内容:")
    display_content(content)

if __name__ == '__main__':
    main()

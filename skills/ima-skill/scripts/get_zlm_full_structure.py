import urllib.request
import json
import ssl
import os

ctx = ssl.create_default_context()
ctx.check_hostname = False
ctx.verify_mode = ssl.CERT_NONE

def get_credentials():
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

def call_api(url, body, headers):
    try:
        req = urllib.request.Request(url, data=json.dumps(body).encode('utf-8'), headers=headers, method='POST')
        with urllib.request.urlopen(req, context=ctx, timeout=30) as resp:
            data = json.loads(resp.read().decode('utf-8'))
            return data
    except Exception as e:
        print(f"API 调用失败: {e}")
        return None

def get_knowledge_list(kb_id, folder_id=None):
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
        'limit': 50
    }

    if folder_id:
        body['folder_id'] = folder_id

    result = call_api(url, body, headers)

    if result and result.get('code') == 0:
        return result.get('data', {})

    return {}

def main():
    kb_id = '44tgLBeLWUYVUQkd36KdUGVmrT-xvTi8afaaX8p1-qg='

    print("=== 获取 ZLMediaKit 项目分析 完整知识库结构 ===\n")

    content = get_knowledge_list(kb_id)

    if not content:
        print("获取内容失败")
        return

    print(f"is_end: {content.get('is_end')}")
    print(f"next_cursor: {content.get('next_cursor')}")
    print(f"\ncurrent_path: {json.dumps(content.get('current_path', []), ensure_ascii=False)}")
    print()

    knowledge_list = content.get('knowledge_list', [])
    print(f"根目录项目数: {len(knowledge_list)}\n")

    for i, item in enumerate(knowledge_list, 1):
        title = item.get('title', '未命名')
        media_id = item.get('media_id', 'N/A')
        media_type = item.get('media_type', 0)
        parent_folder_id = item.get('parent_folder_id', 'N/A')

        type_map = {99: '📁文件夹', 11: '📄笔记'}
        type_str = type_map.get(media_type, f'类型{media_type}')

        print(f"{i}. {type_str}: {title}")
        print(f"   media_id: {media_id}")
        print(f"   parent_folder_id: {parent_folder_id}")
        print()

        # 如果是文件夹，获取子内容
        if media_type == 99:
            print(f"   → 获取子内容...")
            sub_content = get_knowledge_list(kb_id, media_id)
            if sub_content:
                sub_list = sub_content.get('knowledge_list', [])
                print(f"   子项目数: {len(sub_list)}")
                for sub in sub_list:
                    print(f"     - {sub.get('title')} (media_type: {sub.get('media_type')})")
            print()

if __name__ == '__main__':
    main()
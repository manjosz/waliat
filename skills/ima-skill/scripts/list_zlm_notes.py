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

def get_knowledge_bases():
    client_id, api_key = get_credentials()
    if not client_id or not api_key:
        return []

    headers = {
        'ima-openapi-clientid': client_id,
        'ima-openapi-apikey': api_key,
        'Content-Type': 'application/json; charset=utf-8'
    }

    url = 'https://ima.qq.com/openapi/wiki/v1/search_knowledge_base'
    body = {'query': '', 'cursor': '', 'limit': 20}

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

def list_all_notes(kb_id, folder_id=None, path=""):
    """递归获取所有笔记"""
    content = get_knowledge_list(kb_id, folder_id)
    if not content:
        return []

    notes = []
    knowledge_list = content.get('knowledge_list', [])

    for item in knowledge_list:
        title = item.get('title', '未命名')
        media_id = item.get('media_id', 'N/A')
        media_type = item.get('media_type', 0)
        current_path = path or "根目录"

        if media_type == 11:
            notes.append({
                'title': title,
                'media_id': media_id,
                'path': current_path
            })
        elif media_type == 99:
            sub_folder = item.get('media_id', '')
            notes.extend(list_all_notes(kb_id, sub_folder, f"{current_path}/{title}"))

    return notes

def main():
    print("=== 获取 ZLMediaKit 项目分析 知识库笔记列表 ===\n")

    knowledge_bases = get_knowledge_bases()

    zlm_kb = None
    for kb in knowledge_bases:
        if 'ZLMediaKit' in kb.get('name', ''):
            zlm_kb = kb
            break

    if not zlm_kb:
        print("未找到 ZLMediaKit 相关知识库")
        return

    kb_id = zlm_kb.get('id')
    kb_name = zlm_kb.get('name')
    print(f"知识库: {kb_name} (ID: {kb_id})\n")

    notes = list_all_notes(kb_id)

    if not notes:
        print("未找到任何笔记")
        return

    print(f"共找到 {len(notes)} 条笔记:\n")
    print("-" * 60)

    for i, note in enumerate(notes, 1):
        print(f"{i}. {note['title']}")
        print(f"   路径: {note['path']}")
        print(f"   media_id: {note['media_id']}")
        print()

if __name__ == '__main__':
    main()
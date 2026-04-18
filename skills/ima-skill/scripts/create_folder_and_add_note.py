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

def create_folder_in_kb(kb_id, folder_id, folder_name):
    """在知识库指定文件夹下创建子文件夹"""
    client_id, api_key = get_credentials()
    if not client_id or not api_key:
        return None

    headers = {
        'ima-openapi-clientid': client_id,
        'ima-openapi-apikey': api_key,
        'Content-Type': 'application/json; charset=utf-8'
    }

    url = 'https://ima.qq.com/openapi/wiki/v1/add_knowledge'
    body = {
        'knowledge_base_id': kb_id,
        'folder_id': folder_id,
        'media_type': 99,
        'title': folder_name
    }

    result = call_api(url, body, headers)
    print(f"创建文件夹响应: {json.dumps(result, ensure_ascii=False)}")

    if result and result.get('code') == 0:
        return result.get('data', {}).get('media_id')
    return None

def add_note_to_knowledge_base(kb_id, folder_id, title, content):
    """向知识库指定文件夹添加笔记"""
    client_id, api_key = get_credentials()
    if not client_id or not api_key:
        return False

    headers = {
        'ima-openapi-clientid': client_id,
        'ima-openapi-apikey': api_key,
        'Content-Type': 'application/json; charset=utf-8'
    }

    note_url = 'https://ima.qq.com/openapi/note/v1/import_doc'
    note_body = {
        'content_format': 1,
        'content': content,
        'title': title
    }

    note_result = call_api(note_url, note_body, headers)
    if not note_result or note_result.get('code') != 0:
        print(f"创建笔记失败: {note_result}")
        return False

    docid = note_result.get('data', {}).get('note_id')
    if not docid:
        print("获取笔记 ID 失败")
        return False

    print(f"创建笔记成功，note_id: {docid}")

    add_url = 'https://ima.qq.com/openapi/wiki/v1/add_knowledge'
    add_body = {
        'knowledge_base_id': kb_id,
        'folder_id': folder_id,
        'media_type': 11,
        'title': title,
        'note_info': {
            'content_id': docid
        }
    }

    add_result = call_api(add_url, add_body, headers)
    print(f"添加笔记响应: {json.dumps(add_result, ensure_ascii=False)}")

    if add_result and add_result.get('code') == 0:
        print("笔记添加成功")
        return True
    else:
        print("笔记添加失败")
        return False

def main():
    print("=== 在 ZLMediaKit项目分析 下创建文件夹并添加笔记 ===\n")

    knowledge_bases = get_knowledge_bases()

    zlm_kb = None
    for kb in knowledge_bases:
        if kb.get('name') == 'ZLMediaKit项目分析':
            zlm_kb = kb
            break

    if not zlm_kb:
        print("未找到 ZLMediaKit项目分析 知识库")
        return

    kb_id = zlm_kb.get('id')
    print(f"知识库 ID: {kb_id}")

    # 根目录 folder_id
    root_folder_id = '7451078891148954'

    # 1. 创建"测试1"文件夹
    print(f"\n步骤1: 在根目录下创建 '测试1' 文件夹...")
    new_folder_media_id = create_folder_in_kb(kb_id, root_folder_id, '测试1')

    if not new_folder_media_id:
        print("❌ 创建文件夹失败")
        return

    print(f"✅ 创建文件夹成功，media_id: {new_folder_media_id}")

    # 2. 获取新文件夹的 folder_id
    # 新文件夹的 folder_id 格式是 folder_xxxxxx
    new_folder_id = new_folder_media_id  # media_id 就是 folder_xxxxxx 格式

    print(f"\n步骤2: 获取新文件夹的 folder_id: {new_folder_id}")

    # 3. 在新文件夹下添加测试笔记
    print(f"\n步骤3: 在 '测试1' 文件夹下添加测试笔记...")
    title = "测试笔记"
    content = "这是向 '测试1' 文件夹添加的测试笔记。"

    success = add_note_to_knowledge_base(kb_id, new_folder_id, title, content)

    if success:
        print("\n✅ 全部操作成功！")
    else:
        print("\n❌ 添加笔记失败")

if __name__ == '__main__':
    main()
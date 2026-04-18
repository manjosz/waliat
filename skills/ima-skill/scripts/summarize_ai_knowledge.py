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

def get_all_knowledge_bases():
    client_id, api_key = get_credentials()
    if not client_id or not api_key:
        return []

    headers = {
        'ima-openapi-clientid': client_id,
        'ima-openapi-apikey': api_key,
        'Content-Type': 'application/json; charset=utf-8'
    }

    url = 'https://ima.qq.com/openapi/wiki/v1/search_knowledge_base'

    all_kbs = []
    cursor = ''

    while True:
        body = {'query': '', 'cursor': cursor, 'limit': 20}
        result = call_api(url, body, headers)

        if result and result.get('code') == 0:
            data = result.get('data', {})
            info_list = data.get('info_list', [])
            all_kbs.extend(info_list)

            is_end = data.get('is_end', True)
            if is_end:
                break

            cursor = data.get('next_cursor', '')
        else:
            break

    return all_kbs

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

def get_knowledge_content(kb_id, media_id):
    client_id, api_key = get_credentials()
    if not client_id or not api_key:
        return {}

    headers = {
        'ima-openapi-clientid': client_id,
        'ima-openapi-apikey': api_key,
        'Content-Type': 'application/json; charset=utf-8'
    }

    url = 'https://ima.qq.com/openapi/wiki/v1/get_knowledge'
    body = {
        'knowledge_base_id': kb_id,
        'media_id': media_id
    }

    result = call_api(url, body, headers)

    if result and result.get('code') == 0:
        return result.get('data', {})

    return {}

def analyze_folder(kb_id, folder_id, folder_name, level=0):
    """递归分析文件夹内容"""
    indent = "  " * level
    print(f"{indent}📁 {folder_name}")
    
    content = get_knowledge_list(kb_id, folder_id)
    if not content:
        print(f"{indent}  无内容")
        return

    knowledge_list = content.get('knowledge_list', [])
    print(f"{indent}  包含 {len(knowledge_list)} 个项目:")

    for item in knowledge_list:
        title = item.get('title', '未命名')
        media_id = item.get('media_id', 'N/A')
        media_type = item.get('media_type', 0)

        type_map = {
            1: 'PDF',
            2: '网页',
            3: 'Word',
            4: 'PPT',
            5: 'Excel',
            7: '图片',
            9: 'TXT',
            11: '笔记',
            12: 'AI会话',
            13: '音频',
            14: '视频',
            15: '压缩包',
            99: '文件夹'
        }

        type_str = type_map.get(media_type, f'类型{media_type}')
        print(f"{indent}  - {type_str}: {title}")

        # 递归分析子文件夹
        if media_type == 99:
            analyze_folder(kb_id, media_id, title, level + 2)

def main():
    print("=== AI 知识库（持续更新） 汇总分析 ===\n")

    # 获取所有知识库
    kb_list = get_all_knowledge_bases()

    if not kb_list:
        print("未获取到知识库列表")
        return

    # 找到 AI 知识库（持续更新）
    ai_kb = None
    for kb in kb_list:
        if kb.get('kb_name') == 'AI 知识库（持续更新）':
            ai_kb = kb
            break

    if not ai_kb:
        print("未找到 'AI 知识库（持续更新）'")
        return

    # 打印知识库基本信息
    print("### 知识库基本信息")
    print(f"- 名称: {ai_kb.get('kb_name')}")
    print(f"- ID: {ai_kb.get('kb_id')}")
    print(f"- 创建者: {ai_kb.get('creator')}")
    print(f"- 成员数: {ai_kb.get('member_count')}")
    print(f"- 内容数: {ai_kb.get('content_count')}")
    print(f"- 描述: {ai_kb.get('description', '无')}")
    print()

    # 分析根目录内容
    print("### 目录结构")
    content = get_knowledge_list(ai_kb.get('kb_id'))
    if not content:
        print("未获取到内容")
        return

    knowledge_list = content.get('knowledge_list', [])
    print(f"根目录包含 {len(knowledge_list)} 个项目:\n")

    for item in knowledge_list:
        title = item.get('title', '未命名')
        media_id = item.get('media_id', 'N/A')
        media_type = item.get('media_type', 0)

        type_map = {
            1: 'PDF',
            2: '网页',
            3: 'Word',
            4: 'PPT',
            5: 'Excel',
            7: '图片',
            9: 'TXT',
            11: '笔记',
            12: 'AI会话',
            13: '音频',
            14: '视频',
            15: '压缩包',
            99: '文件夹'
        }

        type_str = type_map.get(media_type, f'类型{media_type}')

        if media_type == 99:
            # 分析文件夹
            analyze_folder(ai_kb.get('kb_id'), media_id, title, 0)
        else:
            # 打印文件信息
            print(f"- {type_str}: {title}")

    print("\n### 分析完成")

if __name__ == '__main__':
    main()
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

def list_knowledge_contents(kb_id, kb_name):
    print(f"\n=== {kb_name} 内容列表 ===")
    content = get_knowledge_list(kb_id)

    if not content:
        print("  未获取到内容")
        return

    knowledge_list = content.get('knowledge_list', [])
    print(f"  共 {len(knowledge_list)} 个项目:")

    for item in knowledge_list[:10]:  # 只显示前10个
        title = item.get('title', '未命名')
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
        print(f"  - {type_str}: {title}")

    if len(knowledge_list) > 10:
        print(f"  ... 还有 {len(knowledge_list) - 10} 个项目")

def main():
    print("=== 获取订阅知识库内容列表 ===\n")

    # 获取所有知识库
    kb_list = get_all_knowledge_bases()

    if not kb_list:
        print("未获取到知识库列表")
        return

    # 订阅知识库列表
    subscribed_kbs = []
    known_subscribed = ['Git整理', 'AI 知识库（持续更新）', 'AI工具收录中心（持续更新）']

    for kb in kb_list:
        if kb.get('kb_name') in known_subscribed:
            subscribed_kbs.append(kb)

    if not subscribed_kbs:
        print("未找到订阅知识库")
        return

    print(f"找到 {len(subscribed_kbs)} 个订阅知识库:\n")

    # 遍历订阅知识库并获取内容
    for kb in subscribed_kbs:
        kb_name = kb.get('kb_name')
        kb_id = kb.get('kb_id')
        member_count = kb.get('member_count', '0')
        content_count = kb.get('content_count', '0')

        print(f"• {kb_name}")
        print(f"  ID: {kb_id}")
        print(f"  成员数: {member_count}")
        print(f"  内容数: {content_count}")

        # 获取内容列表
        list_knowledge_contents(kb_id, kb_name)

if __name__ == '__main__':
    main()
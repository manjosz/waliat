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
    """获取所有知识库"""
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

def main():
    print("=== IMA 知识库分类列表 ===\n")

    kb_list = get_all_knowledge_bases()

    if not kb_list:
        print("未获取到知识库列表")
        return

    # 分类统计
    personal_kbs = []   # 个人知识库
    shared_kbs = []    # 共享知识库
    subscribed_kbs = [] # 订阅知识库

    for kb in kb_list:
        kb_id = kb.get('kb_id', '')
        kb_name = kb.get('kb_name', '')
        role_type = kb.get('role_type', 0)
        creator = kb.get('creator', '')
        content_count = kb.get('content_count', 0)

        # 打印详细信息用于调试
        print(f"知识库: {kb_name}")
        print(f"  kb_id: {kb_id}")
        print(f"  role_type: {role_type}")
        print(f"  creator: {creator}")
        print(f"  content_count: {content_count}")
        print(f"  原始数据: {json.dumps(kb, ensure_ascii=False)}")
        print()

        # 根据 role_type 分类
        # role_type: 1=创建者, 2=管理员, 3=普通成员, 4=订阅者 等
        if role_type == 1:
            personal_kbs.append(kb)
        elif role_type == 2:
            shared_kbs.append(kb)
        elif role_type == 3:
            shared_kbs.append(kb)
        elif role_type == 4:
            subscribed_kbs.append(kb)
        else:
            # 如果无法确定，根据 creator 判断
            if creator == '胖胖的狗':
                personal_kbs.append(kb)
            else:
                subscribed_kbs.append(kb)

    # 打印分类结果
    print("\n" + "=" * 50)
    print("个人知识库 (role_type=1 或我是创建者)")
    print("=" * 50)
    for kb in personal_kbs:
        print(f"  • {kb.get('kb_name')} (ID: {kb.get('kb_id')})")

    print("\n" + "=" * 50)
    print("共享知识库 (role_type=2/3 或我有编辑权限)")
    print("=" * 50)
    for kb in shared_kbs:
        print(f"  • {kb.get('kb_name')} (ID: {kb.get('kb_id')})")

    print("\n" + "=" * 50)
    print("订阅知识库 (role_type=4 或我只是订阅者)")
    print("=" * 50)
    for kb in subscribed_kbs:
        print(f"  • {kb.get('kb_name')} (ID: {kb.get('kb_id')})")

if __name__ == '__main__':
    main()
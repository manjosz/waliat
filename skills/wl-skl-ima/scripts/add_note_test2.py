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

def add_note_to_knowledge_base(kb_id, folder_id, title, content):
    """向知识库添加笔记"""
    client_id, api_key = get_credentials()
    if not client_id or not api_key:
        return False

    headers = {
        'ima-openapi-clientid': client_id,
        'ima-openapi-apikey': api_key,
        'Content-Type': 'application/json; charset=utf-8'
    }

    # 1. 创建笔记
    note_url = 'https://ima.qq.com/openapi/note/v1/import_doc'
    note_body = {
        'content_format': 1,
        'content': content,
        'title': title
    }

    note_result = call_api(note_url, note_body, headers)
    print(f"创建笔记响应: {json.dumps(note_result, ensure_ascii=False)}")

    if not note_result or note_result.get('code') != 0:
        print("❌ 创建笔记失败")
        return False

    docid = note_result.get('data', {}).get('note_id')
    if not docid:
        print("❌ 获取笔记 ID 失败")
        return False

    print(f"✅ 创建笔记成功，note_id: {docid}")

    # 2. 添加笔记到知识库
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

    print(f"添加笔记body: {json.dumps(add_body, ensure_ascii=False)}")
    add_result = call_api(add_url, add_body, headers)
    print(f"添加笔记响应: {json.dumps(add_result, ensure_ascii=False)}")

    if add_result and add_result.get('code') == 0:
        print("✅ 笔记添加到知识库成功")
        return True
    else:
        print("❌ 笔记添加到知识库失败")
        return False

def main():
    kb_id = '44tgLBeLWUYVUQkd36KdUGVmrT-xvTi8afaaX8p1-qg='
    root_folder_id = '7451078891148954'

    print("=== 向 ZLMediaKit项目分析/Hello 添加测试笔记 ===\n")

    # Hello 文件夹的 folder_id 格式是 folder_xxxxxx
    hello_folder_id = 'folder_7451081919437951'

    title = "测试笔记"
    content = "这是一条测试笔记内容。"

    success = add_note_to_knowledge_base(kb_id, hello_folder_id, title, content)

    if success:
        print("\n✅ 操作成功！")
    else:
        print("\n❌ 操作失败")

if __name__ == '__main__':
    main()
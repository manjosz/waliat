import urllib.request
import json
import ssl
import os
import sys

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

def get_note_content(note_id):
    client_id, api_key = get_credentials()
    if not client_id or not api_key:
        return None

    url = 'https://ima.qq.com/openapi/note/v1/get_doc_content'
    body = json.dumps({'doc_id': note_id}).encode('utf-8')
    headers = {
        'Content-Type': 'application/json',
        'ima-openapi-clientid': client_id,
        'ima-openapi-apikey': api_key
    }

    try:
        req = urllib.request.Request(url, body=body, headers=headers)
        with urllib.request.urlopen(req, context=ctx, timeout=30) as resp:
            data = json.loads(resp.read().decode('utf-8'))
            return data
    except Exception as e:
        print(f"获取笔记 {note_id} 内容失败: {e}")
        return None

def main():
    if len(sys.argv) < 2:
        print("用法: python get_note_content.py <note_id> [note_id2 ...]")
        print("示例: python get_note_content.py 7451079054725414")
        return

    note_ids = sys.argv[1:]

    for note_id in note_ids:
        print(f"\n获取笔记 ID: {note_id}")
        result = get_note_content(note_id)
        if result and result.get('code') == 0:
            data = result.get('data', {})
            title = data.get('title', '无标题')
            content = data.get('content', '无内容')
            print(f"标题: {title}")
            print(f"内容: {content[:500]}..." if len(content) > 500 else f"内容: {content}")
        else:
            msg = result.get('message', '未知错误') if result else '连接失败'
            print(f"获取失败: {msg}")

if __name__ == '__main__':
    main()
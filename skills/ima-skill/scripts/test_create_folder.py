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

def add_knowledge(kb_id, folder_id, media_type, title, **kwargs):
    """添加知识到知识库"""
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
        'media_type': media_type,
        'title': title,
    }

    if folder_id:
        body['folder_id'] = folder_id

    # 添加其他可选字段
    for key, value in kwargs.items():
        if value is not None:
            body[key] = value

    print(f"请求body: {json.dumps(body, ensure_ascii=False)}")
    result = call_api(url, body, headers)
    return result

def main():
    kb_id = '44tgLBeLWUYVUQkd36KdUGVmrT-xvTi8afaaX8p1-qg='
    root_folder_id = '7451078891148954'

    print("=== 测试创建文件夹 ===\n")

    # 测试1: 使用 folder_id
    print("测试1: 使用 folder_id=root_folder_id")
    result1 = add_knowledge(kb_id, root_folder_id, 99, '测试1')
    print(f"结果: {json.dumps(result1, ensure_ascii=False)}\n")

    # 测试2: 不使用 folder_id
    print("测试2: 不使用 folder_id")
    result2 = add_knowledge(kb_id, None, 99, '测试1-无folder')
    print(f"结果: {json.dumps(result2, ensure_ascii=False)}\n")

    # 测试3: 使用空字符串 folder_id
    print("测试3: 使用空字符串 folder_id")
    result3 = add_knowledge(kb_id, '', 99, '测试1-空folder')
    print(f"结果: {json.dumps(result3, ensure_ascii=False)}\n")

if __name__ == '__main__':
    main()
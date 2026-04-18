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
    body = {'query': '', 'cursor': '', 'limit': 50}

    print(f"请求URL: {url}")
    print(f"请求Body: {json.dumps(body)}")

    result = call_api(url, body, headers)

    print(f"\nAPI响应: {json.dumps(result, ensure_ascii=False)[:1000]}")

    if result and result.get('code') == 0:
        info_list = result.get('data', {}).get('info_list', [])
        print(f"\n获取到 {len(info_list)} 个知识库")
        return info_list

    return []

def main():
    print("=== 调试: 获取所有知识库 ===\n")
    kb_list = get_all_knowledge_bases()

    if kb_list:
        for kb in kb_list:
            print(f"\n知识库: {kb.get('kb_name')}")
            print(f"  完整数据: {json.dumps(kb, ensure_ascii=False)}")

if __name__ == '__main__':
    main()
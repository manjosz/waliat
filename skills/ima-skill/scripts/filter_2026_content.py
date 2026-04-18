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

def find_2026_content(kb_id, folder_id=None, path=""):
    """查找2026年相关内容"""
    content = get_knowledge_list(kb_id, folder_id)
    if not content:
        return []

    relevant_content = []
    knowledge_list = content.get('knowledge_list', [])

    for item in knowledge_list:
        title = item.get('title', '未命名')
        media_id = item.get('media_id', 'N/A')
        media_type = item.get('media_type', 0)
        current_path = f"{path}/{title}" if path else title

        # 筛选2026年相关内容
        if '2026' in title:
            relevant_content.append({
                'title': title,
                'media_id': media_id,
                'media_type': media_type,
                'path': current_path
            })

        # 递归搜索子文件夹
        if media_type == 99:
            sub_content = find_2026_content(kb_id, media_id, current_path)
            relevant_content.extend(sub_content)

    return relevant_content

def get_knowledge_content(kb_id, media_id):
    """获取知识内容"""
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

def main():
    print("=== 2026年编程相关信息整理 ===\n")

    # AI知识库ID
    ai_kb_id = 'STUjv33uBRee0wkwDEfAulzq2JDhyT02NiDqAIKc6zE='

    # 查找2026年相关内容
    content_list = find_2026_content(ai_kb_id)

    if not content_list:
        print("未找到2026年相关内容")
        return

    print(f"找到 {len(content_list)} 条2026年相关内容:\n")

    # 分类整理
    categories = {
        '编程相关': [],
        'AI工具': [],
        'AI Agent': [],
        'AI秘书': [],
        '其他': []
    }

    for item in content_list:
        title = item.get('title', '')
        path = item.get('path', '')

        # 分类逻辑
        if any(keyword in title.lower() or keyword in path.lower() for keyword in ['编程', 'code', 'coding', 'developer', '程序员']):
            categories['编程相关'].append(item)
        elif any(keyword in title.lower() or keyword in path.lower() for keyword in ['工具', '平台', 'software', 'tool']):
            categories['AI工具'].append(item)
        elif any(keyword in title.lower() or keyword in path.lower() for keyword in ['agent', '智能体']):
            categories['AI Agent'].append(item)
        elif any(keyword in title.lower() or keyword in path.lower() for keyword in ['秘书', 'assistant']):
            categories['AI秘书'].append(item)
        else:
            categories['其他'].append(item)

    # 打印分类结果
    for category, items in categories.items():
        if items:
            print(f"\n【{category}】 ({len(items)}条)")
            print("-" * 60)
            for item in items:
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
                type_str = type_map.get(item.get('media_type', 0), '未知')
                print(f"• {type_str}: {item.get('title')}")
                print(f"  路径: {item.get('path')}")

    print("\n=== 整理完成 ===")

if __name__ == '__main__':
    main()
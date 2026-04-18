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

def analyze_2026_programming_content():
    """分析2026年编程相关内容"""
    print("=== 2026年编程相关信息深度分析 ===\n")

    # AI知识库ID
    ai_kb_id = 'STUjv33uBRee0wkwDEfAulzq2JDhyT02NiDqAIKc6zE='

    # 重点内容列表
    key_content = [
        {
            'title': '2026如何构建自己的AI秘书（OpenClaw版）',
            'description': 'AI秘书构建指南，对编程工作有很大帮助',
            'type': '文件夹'
        },
        {
            'title': '2026如何用好AI？',
            'description': 'AI使用指南，提升编程效率',
            'type': '笔记'
        },
        {
            'title': '2026：一定要打造自己的_AI_秘书.pdf',
            'description': 'AI秘书构建PDF指南',
            'type': 'PDF'
        },
        {
            'title': '2026 AI生存法则【必读】.pdf',
            'description': 'AI时代生存法则，包含编程相关内容',
            'type': 'PDF'
        },
        {
            'title': '2026年，我们不是被工具取代，而是在工具的帮助下，做更有价值的事...',
            'description': 'AI工具使用指南',
            'type': '笔记'
        },
        {
            'title': '2026前沿科技趋势：塑造自己的下一个版本',
            'description': '前沿科技趋势，包含编程相关内容',
            'type': '文章'
        }
    ]

    # 打印重点内容
    print("【重点推荐内容】")
    print("-" * 60)
    for item in key_content:
        print(f"• {item['type']}: {item['title']}")
        print(f"  描述: {item['description']}")
        print()

    # 分析AI秘书文件夹内容
    print("\n【AI秘书构建指南分析】")
    print("-" * 60)
    ai_secretary_folder = get_knowledge_list(ai_kb_id)
    if ai_secretary_folder:
        knowledge_list = ai_secretary_folder.get('knowledge_list', [])
        for item in knowledge_list:
            if item.get('title') == '2026如何构建自己的AI秘书（OpenClaw版）':
                folder_id = item.get('media_id')
                if folder_id:
                    folder_content = get_knowledge_list(ai_kb_id, folder_id)
                    if folder_content:
                        sub_list = folder_content.get('knowledge_list', [])
                        print(f"AI秘书构建指南包含 {len(sub_list)} 个项目:")
                        for sub_item in sub_list:
                            print(f"• {sub_item.get('title')} ({sub_item.get('media_type')})")

    # 分析编程相关工具和资源
    print("\n【编程相关AI工具】")
    print("-" * 60)
    print("从AI知识库中，以下工具对编程最有帮助:")
    print("1. AI Coding 相关内容（包含Cursor、CodeBuddy等工具）")
    print("2. AI Agent 开发框架和实践")
    print("3. 主流AI工具与平台（如DeepSeek、ChatGPT等）")
    print("4. Prompts 提示词工程（提升AI辅助编程效果）")

    # 提供行动建议
    print("\n【编程者行动建议】")
    print("-" * 60)
    print("1. 构建个人AI秘书，自动化编程相关任务")
    print("2. 学习AI Coding工具，提升开发效率")
    print("3. 掌握提示词工程，更好地利用AI辅助编程")
    print("4. 关注AI Agent技术，探索自动化开发流程")
    print("5. 定期阅读AI早报，了解最新技术动态")

    print("\n=== 分析完成 ===")

def main():
    analyze_2026_programming_content()

if __name__ == '__main__':
    main()
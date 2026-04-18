import urllib.request, json, ssl, sys, io, datetime, os
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

client_id = os.environ.get('IMA_OPENAPI_CLIENTID') or open(os.path.expanduser('~/.config/ima/client_id'), encoding='utf-8-sig').read().strip()
api_key = os.environ.get('IMA_OPENAPI_APIKEY') or open(os.path.expanduser('~/.config/ima/api_key'), encoding='utf-8-sig').read().strip()

ctx = ssl.create_default_context()
headers = {
    'ima-openapi-clientid': client_id,
    'ima-openapi-apikey': api_key,
    'Content-Type': 'application/json; charset=utf-8'
}

url = 'https://ima.qq.com/openapi/note/v1/list_note_by_folder_id'
body = json.dumps({'cursor': '', 'limit': 20}).encode('utf-8')
req = urllib.request.Request(url, data=body, headers=headers, method='POST')
with urllib.request.urlopen(req, context=ctx, timeout=30) as resp:
    data = json.loads(resp.read().decode('utf-8'))

notes = data.get('data', {}).get('note_book_list', [])
is_end = data.get('data', {}).get('is_end', True)

print(f'获取到 {len(notes)} 条笔记，is_end={is_end}')
print()
for i, n in enumerate(notes, 1):
    bi = n.get('basic_info', {}).get('basic_info', {})
    title = bi.get('title', 'N/A')
    docid = bi.get('docid', 'N/A')
    mt = int(bi.get('modify_time', 0)) // 1000
    dt = datetime.datetime.fromtimestamp(mt).strftime('%Y-%m-%d %H:%M') if mt > 0 else 'N/A'
    folder_id = n.get('folder_id', '无')
    folder_name = n.get('folder_name', '无')
    print(f'{i}. [{docid}] {title}')
    print(f'   修改时间: {dt}')
    print(f'   文件夹ID: {folder_id}')
    print(f'   文件夹名称: {folder_name}')
    print()
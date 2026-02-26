import json, re, sys

sys.stdout.reconfigure(encoding='utf-8')

with open(r'C:\Users\24234\AppData\Local\Google\Chrome\User Data\Default\Bookmarks', 'r', encoding='utf-8') as f:
    data = json.load(f)

def extract(node, results, path=''):
    if node.get('type') == 'url':
        results.append((path, node.get('name',''), node.get('url','')))
    for child in node.get('children', []):
        extract(child, results, path + '/' + node.get('name',''))

results = []
for k, v in data.get('roots', {}).items():
    if isinstance(v, dict):
        extract(v, results)

kw = re.compile(
    r'推荐|营销|定价|混排|uplift|因果|MMoE|PEPNet|CTR|CVR|排序|召回|精排|粗排'
    r'|特征|embedding|红包|核销|运筹|补贴|ata\.alibaba|算法|模型|DNN|attention'
    r'|序列|样式|style|starnet|agent|LLM|大模型|机器学习|深度学习|causal|pricing'
    r'|coupon|饿了么|eleme',
    re.IGNORECASE
)

for path, name, url in results:
    if kw.search(name) or kw.search(url):
        print(f'[{path}]')
        print(f'  {name}')
        print(f'  {url}')
        print()

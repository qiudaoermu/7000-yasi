import re, json, io

src = open('/Users/mac/Downloads/7000-yasi/full.txt', encoding='utf-8').read()
lines = src.splitlines()

# 找正文区：第二次出现 Sentence 01 的位置
s01 = [i for i,l in enumerate(lines) if l.strip()=='Sentence 01']
body_start = s01[1]

# 切块
blocks = []
cur = None
for i,l in enumerate(lines[body_start:], start=body_start):
    m = re.fullmatch(r'Sentence (\d+)', l.strip())
    if m:
        if cur: blocks.append(cur)
        cur = {'no': int(m.group(1)), 'lines': []}
    elif cur is not None:
        cur['lines'].append(l)
if cur: blocks.append(cur)

def has_cjk(s): return bool(re.search(r'[\u4e00-\u9fff]', s))
def has_latin(s): return bool(re.search(r'[A-Za-z]', s))

out = []
for b in blocks:
    en_lines, zh_lines, source = [], [], ''
    state = 'en'
    for raw in b['lines']:
        line = raw.strip()
        if line in ('语法笔记', '核心词表', '主题归纳'):
            break
        if not line: continue
        if has_cjk(line):
            if line.startswith('（剑桥') or line.startswith('(剑桥'):
                source = line
            else:
                state = 'zh'
                zh_lines.append(line)
        elif has_latin(line):
            if state == 'zh':
                continue
            en_lines.append(line)
    en = ' '.join(en_lines).strip()
    zh = ''.join(zh_lines).strip()
    out.append({'no': b['no'], 'en': en, 'zh': zh, 'source': source})

print('blocks:', len(out))
missing = [n for n in range(1,101) if not any(o['no']==n for o in out)]
print('missing:', missing)
for o in out[:3]:
    print(o['no'], '|', o['en'][:90], '|', o['zh'][:60])
# 校验英文/中文为空的
bad = [o['no'] for o in out if not o['en'] or not o['zh']]
print('bad:', bad)
# 保留人工整理的细颗粒度练习步骤，供页面模板渲染使用。
parts_path = '/Users/mac/Downloads/7000-yasi/sentence_parts.json'
try:
    parts = json.load(open(parts_path, encoding='utf-8'))
    parts_by_no = {item['no']: item for item in parts}
    for item in out:
        detailed = parts_by_no.get(item['no'])
        if detailed:
            item['steps'] = detailed.get('steps', [])
            item['practice_steps'] = detailed.get('practice_steps', [])
            item['theme_vocabulary'] = detailed.get('theme_vocabulary', [])
except FileNotFoundError:
    pass

json.dump(out, open('/Users/mac/Downloads/7000-yasi/sentences.json','w',encoding='utf-8'), ensure_ascii=False, indent=1)

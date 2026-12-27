from pathlib import Path
import json,os,re
def normalize(s):
    return re.sub(r'[^一-龥a-z0-9]','',s.lower().replace('专题回顾',''))
def key(s):
    title,*lines=s.strip().splitlines()
    body=normalize(''.join(x for x in lines if not x.startswith(('*','[','归档日'))))
    return normalize(title),{body[i:i+4] for i in range(len(body)-3)}
def duplicate(a,b):
    x,y=a[1],b[1]
    return a[0]==b[0] or len(x&y)>.55*max(1,min(len(x),len(y)))
def available():
    seen=[key(p.read_text()) for p in Path('notes').glob('*.md')]
    pool=json.loads(os.environ.get('STOCK') or '[]')
    for line in (os.environ.get('EXTRA') or '').splitlines()+Path('reserve.txt').read_text().splitlines():
        if not line.strip():continue
        title,*body=line.split('|')
        pool.append('# '+title+'\n\n*方法笔记 · 存稿*\n\n'+'\n\n'.join(body)+'\n')
    for draft in pool:
        if not draft.startswith('# ') or len(draft.splitlines())<3:continue
        k=key(draft)
        if any(duplicate(k,existing) for existing in seen):continue
        seen.append(k)
        yield draft

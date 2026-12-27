from datetime import datetime,timezone,timedelta
from pathlib import Path
import os,json
now=datetime.now(timezone(timedelta(hours=8)))
if os.getenv("GITHUB_ACTIONS") and now.hour<17:
    print("尚未到本地整理结束时间，保留当天发布机会")
    raise SystemExit(0)
today=now.date()
root=Path('notes')
p=root/f'{today}.md'
if not p.exists():
    used={x.read_text().splitlines()[0] for x in root.glob('*.md')}
    for draft in json.loads(os.environ.get('STOCK') or '[]'):
        if draft.startswith('# 如何') and draft.splitlines()[0] not in used:
            p.write_text(draft)
            break
if not p.exists():
    for line in Path('reserve.txt').read_text().splitlines():
        title,*body=line.split('|')
        if '# '+title not in used:
            p.write_text('# '+title+'\n\n*方法笔记 · 存稿*\n\n'+'\n\n'.join(body)+'\n')
            break
    else:raise RuntimeError('存稿已用完，请补充')
r=Path('README.md')
s=r.read_text().split('## 手记目录')[0]+'## 手记目录\n\n'
for f in sorted(root.glob('*.md'),reverse=True):
    s+=f'- [{f.stem} · {f.read_text().splitlines()[0][2:]}]({f})\n'
r.write_text(s)

from datetime import datetime,timezone,timedelta
from pathlib import Path
today=datetime.now(timezone(timedelta(hours=8))).date()
root=Path('notes')
p=root/f'{today}.md'
if not p.exists():
    used={x.read_text().splitlines()[0] for x in root.glob('*.md')}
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

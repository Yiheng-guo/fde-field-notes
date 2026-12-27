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
    from pool import available
    draft=next(available(),None)
    if not draft:raise RuntimeError('存稿已用完，请补充')
    p.write_text(draft)
r=Path('README.md')
s=r.read_text().split('## 手记目录')[0]+'## 手记目录\n\n'
for f in sorted(root.glob('*.md'),reverse=True):
    s+=f'- [{f.stem} · {f.read_text().splitlines()[0][2:]}]({f})\n'
r.write_text(s)

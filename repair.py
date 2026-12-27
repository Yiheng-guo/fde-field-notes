"""Reconcile completed Beijing days. Keep actual committer times."""
import os,subprocess,json
from pathlib import Path
from datetime import datetime,timezone,timedelta,date
tz=timezone(timedelta(hours=8))
now=datetime.now(tz)
start=max(date(2026,12,25),now.date()-timedelta(days=30))
end=now.date()-timedelta(days=1)
repo='https://github.com/Yiheng-guo/fde-field-notes'
def git(*args):
    return subprocess.check_output(['git',*args],text=True).strip()
def calendar():
    query='query { user(login:"Yiheng-guo"){ contributionsCollection(from:"'+str(start)+'T00:00:00Z",to:"'+str(end)+'T23:59:59Z"){ contributionCalendar{weeks{contributionDays{date contributionCount}}}}}}'
    data=json.loads(subprocess.check_output(['gh','api','graphql','-f','query='+query]))
    return {d['date']:d['contributionCount'] for w in data['data']['user']['contributionsCollection']['contributionCalendar']['weeks'] for d in w['contributionDays']}
def repair(day):
    p=Path(f'notes/{day}.md')
    index=Path(f'archive/{day:%Y-%m}.md')
    index.parent.mkdir(exist_ok=True)
    text=index.read_text() if index.exists() else f'# {day:%Y 年 %m 月} · 手记原文索引\n\n时间按北京时间记录，补发稿单独标注。\n\n'
    if str(p) in text:return 'pending'
    if not p.exists():
        used={x.read_text().splitlines()[0] for x in Path('notes').glob('*.md')}
        pool=json.loads(os.environ.get('STOCK') or '[]')
        for line in Path('reserve.txt').read_text().splitlines():
            title,*body=line.split('|')
            pool.append('# '+title+'\n\n*方法笔记 · 存稿*\n\n'+'\n\n'.join(body)+'\n')
        body=next((b for b in pool if b.startswith('# ') and b.splitlines()[0] not in used),None)
        if not body:return 'empty'
        p.write_text(body+f'\n\n归档日 {day}，实际补发于 {now:%Y-%m-%d %H:%M}（北京时间）。\n')
        title=body.splitlines()[0][2:]
        text+=f'- [{day} · {title}](../{p}) · 补发于 {now:%Y-%m-%d %H:%M}\n'
        stamp=datetime.combine(day,datetime.min.time(),tz).replace(hour=17,minute=27)
        readme=Path('README.md')
        prefix=readme.read_text().split('## 手记目录')[0]
        readme.write_text(prefix+'## 手记目录\n\n'+''.join(f'- [{f.stem} · {f.read_text().splitlines()[0][2:]}]({f})\n' for f in sorted(Path('notes').glob('*.md'),reverse=True)))
        git('add',str(p),'README.md')
        reason='存稿补发，作者日期为归档日'
    else:
        sha=git('log','--diff-filter=A','--format=%H','--',str(p)).splitlines()[-1]
        stamp=datetime.fromisoformat(git('show','-s','--format=%aI',sha)).astimezone(tz)
        if stamp.date()!=day:return 'date mismatch'
        title=git('show',sha+':'+str(p)).splitlines()[0][2:]
        text+=f'- [{title}]({repo}/blob/{sha}/{p}) · [{stamp:%m-%d %H:%M:%S}]({repo}/commit/{sha})\n'
        reason='按原稿北京时间补录首发索引'
    index.write_text(text)
    git('add',str(index))
    git('commit','--date='+stamp.isoformat(),'-m',f'{day} {reason}，实际操作时间见提交者时间')
    return 'repaired'
if __name__=='__main__' and start<=end:
    days=calendar()
    results=[]
    for i in range((end-start).days+1):
        d=start+timedelta(days=i)
        result='ok' if days[str(d)] else repair(d)
        print(d,result)
        results.append(result)
    if 'repaired' in results:git('push','origin','HEAD:main')
    if set(results)-{'ok','repaired'}:raise RuntimeError('仍有缺口，请检查库存、首发日期或贡献统计延迟')

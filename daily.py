from pathlib import Path
from datetime import datetime,timedelta,timezone,date
import sys
today=datetime.now(timezone(timedelta(hours=8))).date()
if len(sys.argv)>1: today=date.fromisoformat(sys.argv[1])
n=(today-date(2026,12,25)).days
cases=[l.split('|') for l in Path('cases.txt').read_text().splitlines()]
assert len(cases)==30 and all(len(c)==4 for c in cases)
i=n%30
topic,q,a,test=cases[i]
extra=''
if n>=30:
    t,b,c,d=cases[(i+1+(n//30-1)%29)%30]
    extra=f'\n## 追加条件 · {t}\n\n{b}。原方案需要调整哪一步？\n\n<details><summary>展开复核要点</summary>\n\n{c}\n\n{d}\n\n</details>\n'
p=Path(f'notes/{today}.md')
p.parent.mkdir(exist_ok=True)
if p.exists():sys.exit()
p.write_text(f"""# {topic} · {q}

如果只能做一次现场验证，你会怎么做？什么结果能让你决定下一步？

<details><summary>展开参考做法</summary>

{a}

**验收标准**　{test}

</details>
{extra}
[返回手记](../README.md)
""")
r=Path('README.md')
r.write_text(r.read_text()+f'- [{today} · {topic}｜{q}]({p})\n')

# -*- coding: utf-8 -*-
"""把 docs/sitemap.xml 里每个页面的 <lastmod> 改成这个页面最后一次提交的日期（北京时间）。
daily-today.yml 每天跑；需要完整的 git 历史（checkout 用 fetch-depth: 0）。
"""
import os, re, subprocess

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SM = os.path.join(REPO, 'docs', 'sitemap.xml')
SITE = 'https://youfuhaishu.com/'


def last_date(path):
    out = subprocess.run(['git', 'log', '-1', '--format=%cd', '--date=format-local:%Y-%m-%d', '--', path],
                         capture_output=True, text=True, cwd=REPO, env={**os.environ, 'TZ': 'Asia/Shanghai'}).stdout
    return out.strip()


def fix(m):
    url, old = m.group(1), m.group(2)
    rel = url[len(SITE):]
    path = 'docs/' + (rel + 'index.html' if rel == '' or rel.endswith('/') else rel)
    new = last_date(path) if os.path.exists(os.path.join(REPO, path)) else ''
    return m.group(0).replace(old, new) if new and new > old else m.group(0)


s = open(SM, encoding='utf-8').read()
s2 = re.sub(r'<loc>([^<]+)</loc><lastmod>([^<]+)</lastmod>', fix, s)
open(SM, 'w', encoding='utf-8').write(s2)
print('sitemap 日期更新了', sum(a != b for a, b in zip(s.splitlines(), s2.splitlines())), '行')


# 攻略页标题下的「更新于」：用上面 sitemap 里的日期，和搜索引擎看到的一致。
# 自动生成的 today.html、caizhai.html（自己带日期）和两个目录页不加。
SKIP = {'guide/index.html', 'guide/today.html', 'guide/caizhai.html', 'fz/index.html', 'fz/credits.html'}
MARK = re.compile(r'<p class="updated"[^>]*>更新于[^<]*</p>\n?')
dates = dict(re.findall(r'<loc>' + re.escape(SITE) + r'([^<]+)</loc><lastmod>([^<]+)</lastmod>', s2))
changed = 0
for rel, day in dates.items():
    if not rel.startswith(('guide/', 'fz/')) or rel in SKIP or not rel.endswith('.html'):
        continue
    path = os.path.join(REPO, 'docs', rel)
    if not os.path.exists(path):
        continue
    html = open(path, encoding='utf-8').read()
    y, m, d = day.split('-')
    tag = f'<p class="updated" style="font-size:14px;opacity:.7;margin:4px 0 16px">更新于 {y} 年 {int(m)} 月 {int(d)} 日</p>\n'
    body = MARK.sub('', html)
    i = body.find('</h1>')
    if i < 0:
        continue
    new = body[:i + 5] + '\n' + tag + body[i + 5:].lstrip('\n')
    if new != html:
        open(path, 'w', encoding='utf-8').write(new)
        changed += 1
print('攻略页「更新于」改了', changed, '页')

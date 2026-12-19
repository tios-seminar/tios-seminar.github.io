"""Generate a standalone preview and the GitHub Pages artifact."""
import re
from datetime import date
from html import escape
from pathlib import Path
from urllib.parse import urlsplit
import yaml

root = Path(__file__).resolve().parents[1]
dist = root / 'dist'
dist.mkdir(exist_ok=True)

def read(path):
    return (root / path).read_text(encoding='utf-8')

def link(url, label, css=''):
    if not url:
        return escape(label)
    parsed = urlsplit(url)
    if parsed.scheme not in ('https','http') or not parsed.hostname:
        raise ValueError('Invalid URL: ' + url)
    attr = f' class="{css}"' if css else ''
    if css == 'join':
        return f'<a{attr} href="{escape(url)}" rel="noopener noreferrer" target="_blank">{escape(label)}</a>'
    return f'<a{attr} href="{escape(url)}" target="_blank" rel="noopener noreferrer">{escape(label)}</a>'

def render(s):
    upcoming = s['status']=='upcoming'
    day = date.fromisoformat(str(s['date']))
    time = s['time']
    start = re.split('[-–]',time)[0].strip()
    heading = 'Next Seminar' if upcoming else str(day.year)
    title = escape(s['title'])
    label = day.strftime('%A, %d %B %Y')
    people = ''
    for key,role in [('speaker','Presenter'),('discussant','Discussant')]:
        if s.get(key):
            name = link(s.get(key+'_url'),s[key])
            people += f'<div><dt>{role}:</dt><dd>{name}</dd></div>'
    if upcoming:
        action = link(s.get('meeting_url'),'Join Tencent Meeting','join') if s.get('meeting_url') else ''
        if s.get('meeting_id'):
            action += '<p>Meeting ID: '+escape(str(s['meeting_id']))+'</p>'
    else:
        action = ' · '.join(link(s[k],name) for k,name in [('paper_url','Paper'),('slides_url','Slides'),('recording_url','Recording')] if s.get(k))
    controls = f'<div class="meeting">{action}</div>' if action else ''
    return f'''<section class="next">
<h2>{heading}</h2>
<h3>{title}</h3>
<div><time class="date" datetime="{day}T{escape(start)}:00+08:00">{label}</time><p>{escape(time)} Beijing Time (UTC+8)</p></div>
<dl class="people">{people}</dl>
{controls}
</section>'''

site = yaml.safe_load(read('data/site.yml'))
events = sorted(yaml.safe_load(read('data/seminars.yml'))['seminars'] or [],key=lambda s:(str(s['date']),s['time']))
for s in events:
    if s['status'] not in ('upcoming','past') or not re.fullmatch('[a-zA-Z0-9_-]+',s['slug']):
        raise ValueError('Check status and slug')
future = [s for s in events if s['status']=='upcoming']
past = [s for s in reversed(events) if s['status']=='past']
survey = 'Open registration questionnaire →'
values = dict(style=read('assets/style.css'),script=read('assets/site.js'),
    intro=escape(site['intro']),email=escape(site['email']),
    next=render(future[0]) if future else '',
    past=''.join(map(render,past)) or '<p>No past seminars yet.</p>',
    survey=link(site['questionnaire_url'],survey,'survey') if site.get('questionnaire_url') else
        f'<span class="survey" aria-disabled="true">{survey}</span>\n<small>Coming soon</small>')
page = re.sub(r'@@(\w+)@@',lambda m:values[m[1]],read('assets/template.html'))
for path in [root,dist]:
    (path/'index.html').write_text(page,encoding='utf-8')

# Keep previously circulated links valid.
routes = {'archive':'past','schedule':'home','about':'contact'}
routes.update({'seminars/'+s['slug']:('past' if s['status']=='past' else 'home') for s in events})
for path,section in routes.items():
    folder = dist/path
    folder.mkdir(parents=True,exist_ok=True)
    url = '/#'+section
    (folder/'index.html').write_text(f'<!doctype html><meta charset="utf-8"><meta http-equiv="refresh" content="0;url={url}"><a href="{url}">TIOS</a>',encoding='utf-8')
(dist/'robots.txt').write_text('User-agent: *\nAllow: /\nSitemap: https://tios-seminar.github.io/sitemap.xml\n')
(dist/'sitemap.xml').write_text('<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9"><url><loc>https://tios-seminar.github.io/</loc></url></urlset>')

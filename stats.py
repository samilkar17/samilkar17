from pathlib import Path
import re, urllib.request, datetime, xml.etree.ElementTree as ET
from itertools import groupby

html = urllib.request.urlopen("https://github.com/users/samilkar17/contributions", timeout=30).read().decode()
dates = dict(re.findall(r'data-date="([0-9-]+)" id="([^"]+)"', html))
counts = dict(re.findall(r'<tool-tip [^>]*for="([^"]+)"[^>]*>(No|[0-9,]+) contributions? on', html))
days = sorted(dates)
values = [int(counts[dates[d]].replace("No","0").replace(",","")) for d in days]
if not 365 <= len(days) <= 372 or not sum(values):
    raise ValueError("Unexpected GitHub calendar")
streak = max(len(list(g)) for active,g in groupby(values, bool) if active)
start,end = [datetime.date.fromisoformat(d).strftime("%d %b %Y") for d in (days[0],days[-1])]
def label(x,y,t,size=13,color="#91a4ba",weight=500):
    return f'<text x="{x}" y="{y}" font-family="Segoe UI,Arial,sans-serif" font-size="{size}" font-weight="{weight}" fill="{color}">{t}</text>'
def card(name,w,h,body):
    svg = f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}"><rect x="1" y="1" width="{w-2}" height="{h-2}" rx="14" fill="#161b22" stroke="#364457"/>{body}</svg>'
    ET.fromstring(svg)
    Path(name+".svg").write_text(svg,encoding="utf8")
blue="#57dafa"
white="#f0f6fc"
total=sum(values)
active=sum(v>0 for v in values)
body=label(22,30,"GITHUB  /  CONTRIBUTIONS",12,blue,700)+label(21,82,f"{total:,}",46,white,700)+label(22,116,f"{start} – {end}")
daily=values[-28:]
for i,v in enumerate(daily):
    h=3+int(46*v/max(1,max(daily)))
    body+=f'<rect x="{167+i*6}" y="{84-h}" width="4" height="{h}" rx="2" fill="{blue if v else "#35465c"}"/>'
body+=label(261,100,"Last 28 days",10)
card("activity",350,138,body)
body=label(22,30,"CONSISTENCY  /  SAME PERIOD",12,blue,700)
for x,v,title in [(22,active,"Active days"),(177,streak,"Best streak · days")]:
    body+=label(x,82,v,39,white,700)+label(x,115,title,14,blue)
card("consistency",350,138,body)
print(total,active,streak,start,end)

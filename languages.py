from pathlib import Path
from xml.sax.saxutils import escape
import xml.etree.ElementTree as ET

cyan,white,gray='#57dafa','#f0f6fc','#a7b7ca'
def text(x,y,t,size=14,color=gray,weight=500):
    return f'<text x="{x}" y="{y}" font-family="Segoe UI,Arial,sans-serif" font-size="{size}" font-weight="{weight}" fill="{color}">{escape(t)}</text>'
def card(name,w,h,body):
    svg=f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}"><rect x="1" y="1" width="{w-2}" height="{h-2}" rx="14" fill="#161b22" stroke="#364457"/>{body}</svg>'
    ET.fromstring(svg)
    Path(name+'.svg').write_text(svg,encoding='utf8')

def languages(counts,n,date):
    total=sum(counts.values())
    if total<=0: raise ValueError('No language data')
    items=counts.most_common()
    lang,b=items[0]
    body=text(22,29,'LANGUAGES  /  SOURCE BYTES',12,cyan,700)+text(22,79,f'{b/total:.1%}',38,white,700)+text(22,106,lang,16,cyan,600)
    body+=text(22,135,f'{n} public and private repositories · {date}',12)
    body+='<path d="M277 22V112" stroke="#364457"/>'
    rest=items[1:6]
    if len(items)>6: rest.append(('Other',sum(v for _,v in items[6:])))
    for i,((label,v),color) in enumerate(zip(rest,['#66bbff','#ad95ff','#ee83bb','#f5dd66','#ff9466','#8496b0'])):
        x,y=306+i//3*194,39+i%3*34
        body+=f'<circle cx="{x}" cy="{y-5}" r="5" fill="{color}"/>'
        body+=text(x+13,y,label, min(14,155/max(len(label),1)),white)+text(x+119,y,f'{v/total:.1%}' if v/total>=.001 else '<0.1%',13)
    card('languages',704,150,body)

if __name__=='__main__':
    import datetime,json,os,urllib.request,sys
    from collections import Counter
    token=os.environ.get('LANGUAGE_TOKEN')
    if not token:
        sys.exit('Missing LANGUAGE_TOKEN. Keeping the last language card.')
    def get(path):
        req=urllib.request.Request('https://api.github.com/'+path,headers={'Authorization':'Bearer '+token,'Accept':'application/vnd.github+json'})
        with urllib.request.urlopen(req,timeout=30) as response:
            return json.load(response)
    try:
        if get('user')['login']!='samilkar17': raise ValueError()
        repos={}
        page=1
        while True:
            batch=get(f'user/repos?affiliation=owner&per_page=100&page={page}&sort=full_name')
            repos.update({r['id']:r for r in batch})
            if len(batch)<100: break
            page+=1
        if not any(r['private'] for r in repos.values()): raise ValueError()
        counts=Counter()
        for r in repos.values():
            counts.update(get('repos/'+r['full_name']+'/languages'))
        languages(counts,len(repos),datetime.date.today().isoformat())
    except Exception:
        sys.exit('Language refresh failed. Check token access and API limits. Previous card preserved.')

from pathlib import Path
from html.parser import HTMLParser
import json, re, subprocess
R=Path(__file__).resolve().parents[1];P=R/'public'
class Page(HTMLParser):
 def __init__(self):super().__init__();self.h1=0;self.links=[]
 def handle_starttag(self,tag,attrs):
  a=dict(attrs)
  if tag=='h1':self.h1+=1
  if tag=='a':self.links.append(a.get('href',''))
for f in P.rglob('*.html'):
 p=Page();p.feed(f.read_text());assert p.h1==1,f
 for link in p.links:
  if link.startswith('/'):
   target=link.split('#')[0]
   assert not target or (P/target.lstrip('/')/'index.html').is_file(),(f,link)
company=json.loads((R/'config/company.json').read_text())
phone=re.sub(r'\D','',company['phone'])
home=(P/'index.html').read_text()
if re.fullmatch(r'7\d{10}',phone):
 assert f'href="tel:+{phone}"' in home
else:
 assert 'href="tel:' not in home
original=(R/'config/portfolio.json').read_text()
has_published_works=any(work.get('published') for work in json.loads(original))
assert ('/raboty/' in (P/'index.html').read_text()) == has_published_works
assert (P/'raboty/index.html').is_file() == has_published_works
try:
 (R/'config/portfolio.json').write_text('[]')
 subprocess.run(['python3','bin/build.py'],cwd=R,check=True)
 assert '/raboty/' not in (P/'index.html').read_text()
 assert not (P/'raboty/index.html').exists()
 # Local fixture is removed in finally and never part of production output.
 fixture=P/'assets/images/work/test.svg';fixture.write_text('<svg xmlns="http://www.w3.org/2000/svg" width="20" height="20"/>')
 (R/'config/portfolio.json').write_text(json.dumps([{'published':True,'title':'TEST','description':'TEST','images':[{'src':'/assets/images/work/test.svg','alt':'TEST','width':20,'height':20}]}]))
 subprocess.run(['python3','bin/build.py'],cwd=R,check=True)
 assert '/raboty/' in (P/'index.html').read_text()
 assert (P/'raboty/index.html').is_file()
finally:
 (R/'config/portfolio.json').write_text(original);fixture.unlink(missing_ok=True)
 subprocess.run(['python3','bin/build.py'],cwd=R,check=True)
assert (P/'raboty/index.html').is_file() == has_published_works
print('Static pages, internal links and automatic portfolio toggle passed')

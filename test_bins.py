from decimal import Decimal as D, getcontext
from collections import defaultdict
from pathlib import Path
from playwright.sync_api import sync_playwright
getcontext().prec=40
with sync_playwright() as w:
 b=w.chromium.launch(channel='chrome')
 p=b.new_page(offline=True,viewport=dict(width=390,height=844))
 p.set_default_timeout(3000)
 p.goto(Path('index.html').resolve().as_uri())
 for u in [10,100]:
  bins=defaultdict(list)
  for i in range(4001):
   report=(D(i)/u).to_integral_value(rounding='ROUND_HALF_UP')
   bins[report].append((i,4+4*(-D(i)/2000).exp()>=6))
  cases=[]
  for n,items in bins.items():
   label=str(n) if u==100 else format(n/10,'.1f')
   yes=sum(v for _,v in items)
   cases.append([items[0][0],f'{len(items)} settings round to {label} ms. {yes} fire and {len(items)-yes} stay below threshold.',0<yes<len(items)])
  p.select_option('#unit',str(u))
  p.evaluate("""xs=>{for(const [t,s,show] of xs){
    const e=id=>document.getElementById(id);
    e('gap').value=t;e('gap').dispatchEvent(new Event('input'));
    if(e('count').textContent!==s||['last','next'].some(id=>(getComputedStyle(e(id)).display!=='none')!==show))throw Error(s)
  }}""",cases)
  print(u,len(cases),'bins',sum(len(a) for a in bins.values()),'gaps')
 for size in [320,390,1280]:
  p.set_viewport_size(dict(width=size,height=844))
  p.click('[data-t="1385"]')
  for key,value,out in [('last','1386','Fires'),('next','1387','Below threshold')]:
   p.locator('#'+key).press('Enter')
   assert p.input_value('#gap')==value and out in p.inner_text('#actual')
   assert '13.9 ms' in p.inner_text('#reading').lower() and '2 fire and 8 stay' in p.inner_text('#count')
   assert p.evaluate('document.documentElement.scrollWidth<=innerWidth')
  if size==390 and not Path('boundary.png').exists():p.locator('#proof').screenshot(path='boundary.png')
  p.select_option('#unit','100')
  assert '37 fire and 63 stay' in p.inner_text('#count')
 print('paired keyboard/button checks OK')
 b.close()

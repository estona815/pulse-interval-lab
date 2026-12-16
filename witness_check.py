"""Check the displayed numbers with Decimal voltages. Synthetic only. OpenAI Codex assisted."""
from parameter_check import expected,D
from playwright.sync_api import sync_playwright
from pathlib import Path
import re,sys,os
assert __debug__
cases=list(expected())
with sync_playwright() as w:
 for e,width in [(w.chromium,320),(w.webkit,1150)]:
  b=e.launch(executable_path=os.getenv('PULSE_WEBKIT') if e==w.webkit else None)
  page=b.new_page(viewport=dict(width=width,height=850))
  page.set_default_timeout(4800)
  src=Path(__file__).with_name('index.html').resolve()
  r=page.goto('https://estona815.github.io/pulse-interval-lab/' if 'live' in sys.argv else src.as_uri())
  assert r.body()==src.read_bytes()
  page.context.set_offline(True)
  page.click('#clocks summary');page.click('[data-pair="1483"]');page.click('[data-precision="3"]')
  page.click('#witnesses summary')
  print(e.name,page.inner_text('#matched'),flush=True)
  assert page.evaluate('document.documentElement.scrollWidth<=innerWidth')
  out=page.evaluate("""rows=>rows.map(([a,b,d,width])=>{
    const g=id=>document.getElementById(id)
    g('timeA').value=a;g('timeB').value=b;g('tauWidth').value=width
    g('timeB').dispatchEvent(new Event('input'))
    document.querySelector('[data-precision="'+d+'"]').click()
    return [g('witnesses').hidden,...Array.from(g('matched').querySelectorAll('p'),x=>x.textContent)]
  })""",[x[:4] for x in cases])
  counts=[0,0,0]
  for (a,z,d,width,exact,label),(hidden,*lines) in zip(cases,out):
   assert hidden==(label!='Could go either way')
   assert len(lines)==(0 if hidden else 4 if width else 2)
   if hidden:continue
   counts[0]+=1
   coords=[]
   for i,line in enumerate(lines):
    m=re.fullmatch(r'Gap ([0-9.]+) ms · τ ([0-9.]+) ms → ([0-9.]+) mV · (Fires|Below threshold)',line)
    gap,tau,peak=map(D,m.groups()[:3])
    coords.append((gap,tau))
    center=D(z-a)/100
    half=D(5)/10**(d+1)
    assert center-half<=gap<center+half and abs(tau-20)<=D(width)/100
    value=4+4*(-gap/tau).exp()
    assert abs(value-peak)<=D('0.000000005')
    assert (value>=6)==(m[4]=='Fires')==(i%2==0)==(peak>=6)
   assert coords[0][1]==coords[1][1]
   if width:
    assert coords[2][0]==coords[3][0]
    counts[1]+=1
    counts[2]+=int(exact!='Could go either way')
  print('ambiguous, both comparisons, exact slider definite',counts,flush=True)
  b.close()

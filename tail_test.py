from pathlib import Path
from decimal import Decimal as D, getcontext
from playwright.sync_api import sync_playwright
import sys
getcontext().prec=42
url=Path(sys.argv[1] if len(sys.argv)>1 else 'index.html').resolve().as_uri()
with sync_playwright() as w:
 b=w.chromium.launch(channel='chrome')
 for width,height in [(320,690),(667,320),(1280,900)]:
  a=b.new_page(offline=True,viewport=dict(width=width,height=height))
  a.set_default_timeout(3000)
  errors=[]
  a.on('pageerror',lambda e:errors.append(str(e)))
  a.goto(url)
  a.click('[data-t="1385"]')
  a.click('#last')
  def main():return [a.inner_text('#'+k) for k in ('reading','count','actual','verdict')]
  before=main()
  assert '13.86' in before[2]
  a.locator('#zoom summary').press('Enter')
  for s in ('20.12','20.13','20.12'):
   a.locator('[data-tau="'+s+'"]').press('Enter')
   def peak(x):return 4+4*(-D(x)/D(s)).exp()
   assert all(peak(D(i)/100)>=6 for i in range(1385,1395))
   assert a.inner_text('#sample')=='10 / 10 fire'
   assert a.inner_text('#continuous')==('All fire' if peak('13.95')>=6 else 'Either outcome')
   assert format(peak('13.949'),'.6f') in a.inner_text('#witness')
   assert ('falls short' in a.inner_text('#witness'))==(peak('13.949')<6)
   assert a.evaluate('document.documentElement.scrollWidth<=innerWidth')
   ratio=a.evaluate('green.getBoundingClientRect().width/tail.getBoundingClientRect().width')
   assert abs(ratio-min(1,float((D(s)*D(2).ln()-D('13.94'))*100)))<0.001
   assert before==main() and not errors
  a.click('#practice')
  assert a.inner_text('#report')=='14 ms'
  a.keyboard.press('Escape')
  assert main()==before
  print(width,'PASS')
 b.close()

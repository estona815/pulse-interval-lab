from decimal import Decimal as D
from playwright.sync_api import sync_playwright
from pathlib import Path
import sys
page=Path(sys.argv[1] if len(sys.argv)>1 else 'index.html').resolve()
with sync_playwright() as w:
 b=w.chromium.launch(channel='chrome')
 for width in [320,390,1280]:
  p=b.new_page(viewport=dict(width=width,height=740),offline=True)
  p.set_default_timeout(2500)
  errors=[];p.on('pageerror',lambda x:errors.append(str(x)))
  p.goto(page.as_uri())
  p.click('#practice')
  for i in range(3):
   for j,v in enumerate(['14','14.0','13.8','13.9']):
    assert p.inner_text('#report')==v+' ms' and p.is_hidden('#explain') and not p.inner_text('#explain')
    assert p.evaluate('quiz.scrollWidth<=quiz.clientWidth && !quiz.contains(document.querySelector("#actual")) && getComputedStyle(quiz,"::backdrop").backgroundColor==="rgb(16, 46, 52)"')
    p.locator('#choices button').nth(i).press('Enter')
    h=D('0.05' if '.' in v else '0.5')
    lo,hi=D(v)-h,D(v)+h
    fires=lambda x:D(4)+D(4)*(-x/D(20)).exp()>=6
    ans=0 if fires(hi) else 1 if not fires(lo) else 2
    msg=p.inner_text('#explain')
    assert msg.startswith('Correct.')==(ans==i) and f'{lo:.2f} ≤ gap < {hi:.2f}' in msg
    assert ('13.86 ms fires' in msg)==(ans==2)
    assert p.locator('#choices button:disabled').count()==3
    if '--capture' in sys.argv and width==390 and i==2 and j==3:p.screenshot(path='../prediction.png')
    p.locator('#more').press('Enter')
  p.keyboard.press('Escape');assert p.is_hidden('#quiz')
  p.click('#practice');p.locator('#choices button').first.click();p.click('#more')
  p.locator('#choices button').nth(1).click();p.click('#explore')
  assert p.inner_text('#verdict')=='Below threshold' and p.inner_text('#reading').lower().endswith('14.0 ms')
  assert not errors
  print(width,'12 choices, reset, return PASS')
  p.close()
 b.close()

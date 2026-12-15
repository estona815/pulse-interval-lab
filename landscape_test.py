from pathlib import Path
from playwright.sync_api import sync_playwright
import sys
with sync_playwright() as w:
 b=w.chromium.launch(channel='chrome')
 for x,y in [(568,320),(667,320),(844,390),(932,430),(1024,512)]:
  p=b.new_page(offline=True,viewport=dict(width=x,height=y))
  p.set_default_timeout(2500)
  p.goto(Path('index.html').resolve().as_uri())
  p.click('#practice')
  def visible(selector):
   return p.evaluate("""s=>{const d=quiz.getBoundingClientRect(),r=document.querySelector(s).getBoundingClientRect();return r.height>0 && r.top>=d.top && r.bottom<=d.bottom && r.left>=d.left && r.right<=d.right}""",selector)
  for i in range(4):
   if '--capture' in sys.argv and x==667 and i==1:Path('../screen.png').open('xb').write(p.screenshot())
   assert p.evaluate('quiz.scrollWidth<=quiz.clientWidth')
   for s in ['#instrument','#report','#choices','#rule']:
    assert visible(s),(x,i,s,p.evaluate('[quiz.scrollHeight,quiz.clientHeight]'))
   assert p.evaluate('document.activeElement===choices[0]')
   for _ in range(i%3):p.keyboard.press('Tab')
   p.keyboard.press('Enter')
   assert visible('#explain') and visible('#more') and visible('#explore'),(x,i,'feedback')
   p.keyboard.press('Enter')
  p.keyboard.press('Escape')
  assert p.is_hidden('#quiz')
  print(x,y,'PASS')
  p.close()
 b.close()

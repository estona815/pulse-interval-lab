"""Check whether precise gaps settle the outcome across a range of decay constants.
Independent endpoint voltages, using Decimal.exp. Synthetic model, no recordings.
Add --browser for a comparison using Playwright and Chromium. OpenAI Codex assisted. Run python3 -B parameter_check.py in the extracted directory.
"""
from decimal import Decimal as D, getcontext
from itertools import product
from collections import Counter
from pathlib import Path
import sys
getcontext().prec=45
def fires(gap,tau):return 4+4*(-gap/tau).exp()>=6
def classify(g,h,w):
    if fires(g+h,20-w):return 'Fires'
    if not fires(g-h,20+w):return 'Below threshold'
    return 'Could go either way'
def expected():
    for a,b,p,w in product(range(95,105),range(1475,1485),(2,3),(0,1,2,10)):
        g=D(b-a)/100
        yield [a,b,p,w,classify(g,D(0),D(w)/100),classify(g,D(5)/10**(p+1),D(w)/100)]
def check(p,rows):
 actual=p.evaluate("""cases=>cases.map(([a,b,d,w])=>{
  document.getElementById('timeA').value=a
  document.getElementById('timeB').value=b
  document.getElementById('tauWidth').value=w
  document.getElementById('timeB').dispatchEvent(new Event('input'))
  document.querySelector('[data-precision="'+d+'"]').click()
  return [a,b,d,w,...['knownDecision','shownDecision'].map(k=>document.getElementById(k).textContent)]
 })""",[r[:4] for r in rows])
 assert actual==rows
if __name__=='__main__':
    rows=list(expected())
    for p,w in product((2,3),(0,1,2,10)):
        c=Counter((x,y) for _,_,d,v,x,y in rows if p==d and w==v)
        print('Decimals',p,'tau half-width',w/100,'ms | ambiguous exact',sum(n for (a,b),n in c.items() if a.startswith('Could')),'display',sum(n for (a,b),n in c.items() if b.startswith('Could')))
    if '--browser' in sys.argv:
        from playwright.sync_api import sync_playwright
        with sync_playwright() as pw:
            b=pw.chromium.launch()
            p=b.new_page()
            p.goto(Path('index.html').resolve().as_uri())
            check(p,rows)
            b.close()

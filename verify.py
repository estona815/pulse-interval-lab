import subprocess,json
from decimal import Decimal as D, getcontext
from pathlib import Path
from playwright.sync_api import sync_playwright
getcontext().prec=45
def fires(g):
    return D(4)+D(4)*(-g/20).exp()>=6
for u in [100,10]:
    data=json.loads(subprocess.check_output(['node','-e',f"console.log(JSON.stringify(Array.from({{length:4001}},(_,i)=>require('./model.js').observe(i,{u}))))"]))
    scores=[]
    for i,r in enumerate(data):
        actual=4/(1+0.001/20)**(i*10)+4>=6
        assert actual==r['actual']==fires(D(i)/100)
        report=(D(i)/u).to_integral_value(rounding='ROUND_HALF_UP')*u/100
        assert D(str(r['report']))==report and fires(report)==r['point']
        lo=max(D(0),report-D(u)/200)
        hi=min(D(40),report+D(u)/200)
        assert (lo,hi)==(D(str(r['low'])),D(str(r['high'])))
        mixed=fires(lo)!=fires(hi)
        assert r['label']==('Could go either way' if mixed else 'Fires' if fires(lo) else 'Below threshold')
        scores.append((r['point']!=actual,mixed,not mixed and (r['label']=='Fires')!=actual))
    for step in [10,1]:
        print('resolution',u/100,'tested',len(scores[::step]),'point errors, uncertain, definite errors',list(map(sum,zip(*scores[::step]))))
with sync_playwright() as pw:
    b=pw.chromium.launch(channel='chrome')
    for w in [320,390,1280]:
        p=b.new_page(offline=True,viewport={'width':w,'height':900})
        errors=[]
        p.on('pageerror',lambda e:errors.append(str(e)))
        p.goto(Path('index.html').resolve().as_uri())
        for t,g,out,report in [(1360,'13.60','Fires','14'),(1440,'14.40','Below threshold','14'),(1385,'13.85','Fires','13.9'),(1394,'13.94','Below threshold','13.9')]:
            p.click(f'[data-t="{t}"]')
            assert p.inner_text('#actual')==g+' ms · '+out
            assert p.inner_text('#reading').lower()=='recorded gap · '+report+' ms'
            assert p.inner_text('#verdict')=='Could go either way'
            assert p.evaluate('document.body.scrollWidth<=innerWidth')
        p.click('[data-t="1385"]')
        p.locator('#gap').press('ArrowRight')
        assert 'Fires' in p.inner_text('#actual')
        p.locator('#gap').press('ArrowRight')
        assert 'Below threshold' in p.inner_text('#actual')
        for key,label in [('Home','Fires'),('End','Below threshold')]:
            p.locator('#gap').press(key)
            assert p.inner_text('#verdict')==label
        p.click('[data-t="1440"]')
        assert p.inner_text('#verdict')=='Below threshold'
        p.select_option('#unit','100')
        assert p.inner_text('#verdict')=='Could go either way'
        p.reload()
        assert p.locator('#gap').input_value()=='1360' and not errors
        print('offline OK',w)
    b.close()

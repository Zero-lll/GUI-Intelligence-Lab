"""Exercise the public five-model report without issuing any inference."""
from playwright.sync_api import sync_playwright
from pathlib import Path
import sys

with sync_playwright() as w:
    b=w.chromium.launch(channel='chrome')
    p=b.new_page(viewport={'width':1160,'height':1220},device_scale_factor=2)
    p.set_default_timeout(16000)
    errors=[]
    p.on('pageerror',lambda e:errors.append(str(e)))
    if len(sys.argv)>1:
        p.goto(sys.argv[1],wait_until='domcontentloaded')
        p.click('#demo11')
    else:
        p.goto(Path('dist/hosted/comparison.html').resolve().as_uri())
    p.wait_for_selector('.hero34')
    p.context.set_offline(True)
    assert '5 个模型 · 7 个场景 · 7 张网页 · 16 个目标' in p.inner_text('.hero34')
    assert p.locator('.miss34').count()==16
    assert p.locator('.heat34 button').count()==7
    assert '495.4' in p.inner_text('.eGrid') and '电商购物 #1' in p.inner_text('.eGrid')
    if '--capture' in sys.argv:
        folder=Path('docs/pro')
        def snap(name,y,end):
            p.screenshot(path=folder/(name+'.png'),clip=dict(x=8,y=y,width=1144,height=end-y))
        cards=p.locator('.eGrid .eCard')
        def top(i):return int(cards.nth(i).bounding_box()['y'])-7
        snap('scoreboard',5,top(1))
        p.set_viewport_size({'width':1160,'height':3100})
        snap('page-breakdown',top(1),top(4))
    for i in [0,9,15]:
        p.locator('.miss34').nth(i).click()
        assert p.eval_on_selector('.eCard img','img=>img.decode().then(()=>img.naturalWidth>0)')
        assert p.locator('.eCard img + svg circle').count()==(12 if i==0 else 15)
        if i==15 and '--capture' in sys.argv:
            p.locator('.eCard').first.screenshot(path=folder/'evidence.png')
        p.click('#back11')
    p.locator('.heat34 button').nth(1).click()
    assert '4 个目标' in p.inner_text('.hero34')
    p.click('#all34')
    p.select_option('[data-key=area]',label='小目标')
    assert '10 个目标' in p.inner_text('.hero34')
    assert '首轮交付率' not in p.inner_text('.eGrid')
    p.click('#reset9')
    p.set_viewport_size({'width':390,'height':844})
    assert p.evaluate('document.documentElement.scrollWidth<=innerWidth')
    assert not errors,errors
    b.close()
    print('PASS five models, scoring, offline evidence, filters and mobile')

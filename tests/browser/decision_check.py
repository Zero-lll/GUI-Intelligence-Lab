"""Regression against real experiment() in browser and downloaded decision JSON."""
import json
from pathlib import Path
import sys
import os
from playwright.sync_api import sync_playwright

root=Path.cwd()
sys.path.insert(0,str(root/'scripts/release'))
from replay_choice import replay

def capture(p,selector,path):
    p.locator(selector).screenshot(path=path)

def check(p,url,out):
    p.goto(url,wait_until='domcontentloaded')
    p.wait_for_selector('#decision36')
    p.context.set_offline(True)
    def export():
        with p.expect_download() as dl:p.click('#export36')
        r=json.loads(dl.value.path().read_bytes())
        replay(r)
        return r
    assert p.locator('#decision36').bounding_box()['y']<190
    assert p.evaluate('document.documentElement.scrollWidth<=innerWidth')
    first=export()
    assert first['picks']==['DeepSeek V4.1 Flash','Kimi K2.5']
    (out/'example.json').write_bytes((json.dumps(first,ensure_ascii=False,indent=2)+'\n').encode())
    capture(p,'#decision36',out/'desktop.png')
    p.click('#batch36')
    assert export()['mode']=='batch'
    p.locator('#form36 summary').click()
    p.fill('[name=s6]','20')
    assert export()['picks'][0]=='Kimi K2.5'
    p.fill('[name=budget]','999')
    assert export()['picks']==[] and '账单未知' in p.inner_text('#why36')
    p.fill('[name=budget]','')
    p.fill('[name=min]','101')
    assert p.is_disabled('#export36')
    p.click('#live36')
    p.fill('[name=wait]','0')
    assert not export()['picks']
    p.click('#live36')
    p.locator('summary').filter(has_text='记录入口').click()
    p.select_option('#status36',label='等价')
    assert export()['opinion']['approval']=='未审批'
    assert export()['rows']==first['rows']
    # A hosted document needs the network for a fresh navigation.
    # The file build must still reload entirely offline.
    if url.startswith(('http://','https://')):
        p.context.set_offline(False)
    p.reload()
    p.wait_for_selector('#decision36')
    p.set_viewport_size({'width':390,'height':844})
    assert p.evaluate('document.documentElement.scrollWidth<=innerWidth')
    assert p.locator('#decision36 table tbody tr').first.bounding_box()['height']<90
    capture(p,'#decision36',out/'mobile.png')
    p.locator('#leave36 summary').click()
    assert '13/15' in p.inner_text('#leave36')
    p.context.set_offline(False)
    print('PASS decision export, sensitivity, presets, unknown, no candidate, invalid, review, mobile')

if __name__=='__main__':
    out=Path(sys.argv[2]);out.mkdir(parents=True,exist_ok=True)
    with sync_playwright() as w:
        b=w.chromium.launch(channel=None if os.getenv('LAB_CHROMIUM') else 'chrome')
        p=b.new_page(viewport={'width':1250,'height':960})
        p.set_default_timeout(7000)
        p.on('pageerror',lambda e:print(e))
        check(p,sys.argv[1] if sys.argv[1].startswith('http') else Path(sys.argv[1]).resolve().as_uri(),out)
        b.close()

"""Run inside lab.py distribution after hosted.py, with no real gateway."""
from pathlib import Path
import json
import sys
import threading
import functools
import subprocess
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from playwright.sync_api import sync_playwright
from measure import rows_for


class Local(SimpleHTTPRequestHandler):
    def log_message(self,*args):pass


def compare(url):
    raw=json.loads(Path('docs/pro/requests35.json').read_bytes())
    initial=[p for p in raw['pages'] if p['ordinal']==1]
    calls={(m['id'],tuple(sorted(t['id'] for t in page['targets']))):page['results'][i]
           for i,m in enumerate(raw['models']) for page in initial}
    expected={q['id']:q for page in initial if all(r['data'] for r in page['results']) for q in rows_for(page)}
    with sync_playwright() as w:
        b=w.chromium.launch(channel='chrome')
        p=b.new_page(viewport={'width':1280,'height':880})
        errors=[]
        p.on('pageerror',lambda e:errors.append(str(e)))
        def mock(route):
            req=route.request.post_data_json
            if req.get('check'):
                route.fulfill(json=dict(costs=[3,1,25,8,25],remaining=900,enabled=True,states={}))
                return
            if mode=='empty':
                route.fulfill(json=dict(state='failed',cached=False,data={'code':'timeout'}))
            else:
                route.fulfill(json=calls[req['model'],tuple(sorted(req['ids']))])
        p.route('**/gui-lab-live',mock)
        for mode in ('archive','empty'):
            p.goto(url)
            if mode=='archive':
                for i in range(5):p.locator('#choices12 input').nth(i).check()
            p.click('#goData')
            if mode=='archive':p.click('#chip0')
            p.select_option('#scale','1')
            p.locator('#quote6').get_by_text('预计新请求',exact=False).wait_for()
            p.click('#launch6')
            p.wait_for_selector('#export36',timeout=60000)
            def exported():
                with p.expect_download() as dl:p.click('#export36')
                return json.loads(dl.value.path().read_bytes())
            record=exported()
            assert not errors,errors
            if mode=='empty':
                assert not record['picks'] and not record['rows']
                assert all(r['state']=='timeout' for r in record['ledger'][0]['requests'])
                assert '无共同完成页' in p.inner_text('body')
                p.screenshot(path='dist/empty36.png')
                print('PASS all failed, two timeouts, export and no winner')
                continue
            assert {q['id']:q for q in record['rows']}==expected
            assert [next(r for r in record['ranking'] if r['id']==m['id'])['primary']
                    for m in raw['models']]==[14,12,6,12,4]
            assert not record['picks'] and len(record['ledger'])==7
            with p.expect_download() as dl:p.click('#save6')
            output=Path('dist/roundtrip36.html')
            dl.value.save_as(output)
            p.context.set_offline(True)
            p.goto(output.resolve().as_uri())
            assert exported()==record
            p.context.set_offline(False)
            print('PASS online, offline HTML, JSON and Python: 35 archived attempts, 10 shared targets')
        b.close()


if __name__=='__main__':
    srv=ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Local,directory='dist/hosted'))
    threading.Thread(target=srv.serve_forever,daemon=True).start()
    url=f'http://127.0.0.1:{srv.server_port}/'
    try:
        for script in [['report_check.py'],['cloud_check.py'],['cloud_check.py','--failure']]:
            subprocess.run([sys.executable,*script,url],check=True)
        compare(url)
    finally:
        srv.shutdown()
        srv.server_close()

"""Boot only an isolated loopback service. Never use personal state or a model."""
from pathlib import Path
import os
import subprocess
import sys
import tempfile
import time
from playwright.sync_api import sync_playwright

with tempfile.TemporaryDirectory() as state:
    proc=subprocess.Popen([sys.executable,'-m','uvicorn','app:app','--host','127.0.0.1','--port','0'],
                         env={**os.environ,'LAB_STATE':state},stdout=subprocess.PIPE,stderr=subprocess.STDOUT)
    try:
        for line in proc.stdout:
            if b'Uvicorn running on' in line:
                url=line.decode().split('running on ')[1].split(' ')[0]
                break
        else:raise RuntimeError('startup failed')
        with sync_playwright() as w:
            b=w.chromium.launch(channel='chrome')
            p=b.new_page()
            p.set_default_timeout(12000)
            p.route('https://**',lambda r:r.abort())
            p.goto(url+'/#6')
            with p.expect_popup() as popup:p.click('[href="/review36"]')
            report=popup.value
            report.wait_for_selector('#export36')
            assert 'Kimi' in report.inner_text('.answer36')
            print('PASS local app -> archived review')
            b.close()
    finally:
        proc.terminate()
        proc.wait(timeout=15)

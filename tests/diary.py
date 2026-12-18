"""Check both PWA scopes, import and offline launch with disposable records."""
import json
import os
import threading
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from playwright.sync_api import sync_playwright

manifest = json.loads(Path('diary/app.webmanifest').read_text())
assert manifest['display'] == 'standalone'
assert manifest['scope'] == manifest['start_url'] == manifest['id'] == './'
server = ThreadingHTTPServer(('127.0.0.1', 0), SimpleHTTPRequestHandler)
threading.Thread(target=server.serve_forever, daemon=True).start()
url = f'http://127.0.0.1:{server.server_port}/'
with sync_playwright() as pw:
    ctx = pw.chromium.launch_persistent_context("", executable_path=os.getenv("CHROMIUM"), viewport={'width': 360, 'height': 780}, is_mobile=True)
    page = ctx.new_page()
    page.set_default_timeout(8000)
    page.on('dialog', lambda dialog: dialog.accept())
    page.on('pageerror', lambda err: print(err))
    page.goto(url)
    page.evaluate('navigator.serviceWorker.ready.then(() => true)')
    original = page.evaluate("localStorage.getItem('ielts365-v1')")
    page.goto(url + 'diary/')
    page.wait_for_function("document.querySelector('#network').innerText.includes('离线就绪')")
    page.wait_for_function("navigator.serviceWorker.controller?.scriptURL.endsWith('/diary/sw.js')")
    page.reload()
    assert page.evaluate("document.documentElement.scrollWidth <= 360")
    cdp = ctx.new_cdp_session(page)
    cdp.send('Page.enable')
    assert not cdp.send('Page.getAppManifest')['errors']
    errors = cdp.send('Page.getInstallabilityErrors')['installabilityErrors']
    print('Installability:', errors)
    assert not errors
    record = ['Sample', 'Review'] + [''] * 12
    backup = {'version': 1, 'days': {'2025-04-03': record}}
    page.set_input_files('#file', dict(name='old.json', mimeType='application/json',
                                       buffer=json.dumps(backup).encode()))
    page.click('#list button')
    assert page.input_value('#f1') == 'Review'
    page.fill('#f1', 'Updated')
    page.click('#save')
    page.close()
    ctx.set_offline(True)
    page = ctx.new_page()
    page.goto(url + 'diary/')
    page.click('#list button', timeout=5000)
    assert page.input_value('#f1') == 'Updated'
    page.goto(url)
    assert page.evaluate("localStorage.getItem('ielts365-v1')") == original
    assert page.evaluate("navigator.serviceWorker.controller.scriptURL") == url + 'sw.js'
    ctx.close()
server.shutdown()

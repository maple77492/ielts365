"""Run from the repository root. Use only disposable data and a temporary origin."""
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from shutil import copy
from tempfile import TemporaryDirectory
from threading import Thread
import os
from playwright.sync_api import sync_playwright

with TemporaryDirectory() as root, sync_playwright() as pw:
    site = Path(root) / 'ielts365'
    site.mkdir()
    for name in 'index.html courses.js updates.js manifest.json icon192.png icon512.png sw.js'.split():
        copy(name, site)
    server = ThreadingHTTPServer(('127.0.0.1', 0), partial(SimpleHTTPRequestHandler, directory=root))
    Thread(target=server.serve_forever, daemon=True).start()
    url = f'http://127.0.0.1:{server.server_port}/ielts365/'
    browser = pw.chromium.launch(executable_path=os.getenv('CHROMIUM'))
    context = browser.new_context()
    page = context.new_page()
    errors = []
    page.on('pageerror', lambda e: errors.append(str(e)))
    page.goto(url)
    page.evaluate('async () => { await navigator.serviceWorker.ready }')
    page.reload()
    assert page.evaluate('!!navigator.serviceWorker.controller')
    legacy = dict(day=2, done={'2-0': True}, answers={'0': 'sample'}, notes='fixture',
                  history=[dict(date='2025-01-01', score=3)], words={'0': dict(level=1, next=42)},
                  profile=dict(score='test', assessment='fixture'))
    page.evaluate("v => localStorage.setItem('ielts365-v1', JSON.stringify(v))", legacy)
    page.reload()
    assert page.evaluate('s') == legacy
    for tab in ['首页', '单词', '练习', '档案', '课程']:
        page.evaluate('t => go(t)', tab)
        assert page.locator('#view').inner_text().strip()
    page.click('#editCourse')
    page.fill('#courseTitle', 'Example')
    page.fill('#courseBody', 'Test lesson')
    worker = site / 'sw.js'
    # SimpleHTTPRequestHandler compares Last-Modified at whole-second resolution.
    next_mtime = int(worker.stat().st_mtime) + 1
    worker.write_text(worker.read_text().replace('prefix + ', "prefix + 'next-' + "))
    os.utime(worker, (next_mtime, next_mtime))
    page.evaluate('async () => { await (await navigator.serviceWorker.ready).update() }')
    page.wait_for_selector('#updateReady', state='attached')
    page.wait_for_function("!document.querySelector('#updateReady').hidden")
    assert page.input_value('#courseBody') == 'Test lesson'
    page.evaluate("document.querySelector('#courseEditor form').requestSubmit()")
    expected = dict(legacy, courses={'2': dict(title='Example', body='Test lesson')})
    assert page.evaluate('s') == expected
    page.close()
    context.set_offline(True)
    page = context.new_page()
    page.on('pageerror', lambda e: errors.append(str(e)))
    page.goto(url)
    page.wait_for_function("async () => (await caches.keys()).some(k => k.includes('next-')) && !(await navigator.serviceWorker.ready).waiting")
    page.reload()
    assert page.evaluate('s') == expected
    assert page.evaluate('courseFor(2).body') == 'Test lesson'
    assert not errors, errors
    browser.close()
    server.shutdown()
    print('PASS: navigation, legacy data, course edits, waiting update, offline restart')

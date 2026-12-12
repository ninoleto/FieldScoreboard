"""Verify local OBS addresses with unchanged loopback/LAN listeners and isolated data.

Usage: python scripts/test_output_urls.py <native-binary> [--ui]
HTTP checks bypass proxies and use only this test's local server. No network
adapter is disabled; this does not reproduce an operator's field environment.
"""
from pathlib import Path
import argparse
import json
import math
import os
import platform
import socket
import subprocess
import tempfile
import time
import urllib.request


def verify_ui(base, port, output):
    import base64
    import io
    from PIL import Image
    from playwright.sync_api import sync_playwright, expect
    from ui_touch_checks import navigate, no_overflow

    def check(page, label, touch=False):
        errors = []
        page.on('pageerror', lambda error: errors.append(str(error)))
        page.add_init_script("Object.defineProperty(navigator,'clipboard',{value:{writeText:async text=>{window.__copied=text}}});")
        # All application resources must work without requests to outside hosts.
        page.context.route('**/*', lambda route: route.continue_() if route.request.url.startswith((base + '/', f'http://localhost:{port}/')) else route.abort())
        page.goto(base)
        navigate(page, 'setup')
        local = f'http://localhost:{port}/overlay'
        alternative = f'http://127.0.0.1:{port}/overlay'
        expect(page.locator('#overlayUrl')).to_have_text(local)
        expect(page.locator('#overlayAlternativeUrl')).to_have_text(alternative)
        expect(page.locator('#localURL')).to_have_text(f'http://localhost:{port}')
        expect(page.locator('#localAlternativeURL')).to_have_text(f'http://127.0.0.1:{port}')
        expect(page.locator('#localOverlayHelp')).to_have_text('Both addresses work only on this computer. Neither requires internet or an active network connection. Keep Field Scoreboard running while using OBS.')
        assert page.locator('.obs-url-group code').evaluate_all('es=>es.map(e=>e.id)') == ['overlayUrl', 'overlayAlternativeUrl', 'networkOverlayUrl']
        for id, value in (('copyOverlay', local), ('copyOverlayAlternative', alternative), ('copyLocalURL', f'http://localhost:{port}'), ('copyLocalAlternativeURL', f'http://127.0.0.1:{port}')):
            button = page.locator('#' + id)
            assert button.bounding_box()['height'] >= 48
            if touch:
                button.tap()
            else:
                button.focus(); page.keyboard.press('Enter')
            expect(button).to_be_focused()
            page.wait_for_function('(value)=>window.__copied===value', arg=value)
            page.wait_for_timeout(300)
            expect(button).to_be_focused()
        page.locator('#copyOverlay').focus(); page.keyboard.press('Tab')
        expect(page.locator('#copyOverlayAlternative')).to_be_focused()
        if page.locator('#openOverlay').is_visible():
            with page.expect_popup() as opened:
                page.locator('#openOverlay').click()
            overlay = opened.value
            expect(overlay).to_have_url(local)
            expect(overlay.locator('#overlayStage [data-id="home_score"]')).to_have_text('0')
            overlay.close()
        from output_polish_checks import verify_output_polish
        verify_output_polish(page, port, touch)
        # Pending network edits and a saved restart-required port must not
        # replace the active port in either OBS address.
        pending = str(port + 1 if port < 65535 else port - 1)
        page.locator('#networkPort').fill(pending)
        page.wait_for_timeout(350)
        expect(page.locator('#networkPort')).to_have_value(pending)
        expect(page.locator('#overlayUrl')).to_have_text(local)
        expect(page.locator('#overlayAlternativeUrl')).to_have_text(alternative)
        expect(page.locator('#localURL')).to_have_text(f'http://localhost:{port}')
        expect(page.locator('#localAlternativeURL')).to_have_text(f'http://127.0.0.1:{port}')
        page.locator('#saveNetwork').click()
        expect(page.locator('#networkRestart')).to_be_visible()
        expect(page.locator('#overlayUrl')).to_have_text(local)
        expect(page.locator('#overlayAlternativeUrl')).to_have_text(alternative)
        expect(page.locator('#copyNetworkOverlay')).to_be_disabled()
        expect(page.locator('#localURL')).to_have_text(f'http://localhost:{port}')
        expect(page.locator('#localAlternativeURL')).to_have_text(f'http://127.0.0.1:{port}')
        no_overflow(page)
        assert not page.evaluate("(()=>{const ids=[...document.querySelectorAll('[id]')].map(e=>e.id);return ids.some((id,i)=>ids.indexOf(id)!==i)})()")
        # Native browser zoom can make document-offset screenshots blank.
        # Capture the actual viewport and reject blank evidence.
        session = page.context.new_cdp_session(page)
        for suffix, target in (('', '.obs-card'), ('-alternative', '#overlayAlternativeUrl'), ('-network', '.network-card'), ('-builder', '#companionBuilder'), ('-scoresight', '#scoreSightReference')):
            page.locator(target).evaluate("e=>e.scrollIntoView({block:'start'})")
            page.wait_for_timeout(100)
            capture = session.send('Page.captureScreenshot', {'format': 'png', 'captureBeyondViewport': False})
            screenshot = base64.b64decode(capture['data'])
            with Image.open(io.BytesIO(screenshot)) as picture:
                assert any(low != high for low, high in picture.convert('RGB').getextrema()), 'Blank OBS URL screenshot'
            (output / f'output-{label}{suffix}.png').write_bytes(screenshot)
        session.detach()
        assert not errors, errors
        print('OBS URLs:', label, 'order/copy/focus/active port/drafts/offline resources/overflow PASS', flush=True)

    with sync_playwright() as pw:
        executable = os.environ.get('CHROMIUM_PATH') or pw.chromium.executable_path
        browser = pw.chromium.launch(executable_path=executable)
        for width in (375, 500, 1000, 1440, 1920):
            context = browser.new_context(viewport={'width': width, 'height': 1080}, has_touch=width == 375)
            check(context.new_page(), str(width), touch=width == 375)
            context.close()
        for zoom in (2, 4):
            with tempfile.TemporaryDirectory(dir=output) as folder:
                profile = Path(folder) / 'Default'; profile.mkdir()
                (profile / 'Preferences').write_text(json.dumps({'partition': {'default_zoom_level': {'x': math.log(zoom) / math.log(1.2)}}}))
                context = pw.chromium.launch_persistent_context(folder, headless=True, executable_path=executable, viewport={'width': 1920, 'height': 1080})
                page = context.pages[0]
                check(page, f'zoom-{zoom * 100}')
                assert page.evaluate('innerWidth') == 1920 / zoom
                context.close()
        from output_polish_checks import verify_real_regex_clipboard
        verify_real_regex_clipboard(browser, base)
        browser.close()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('binary')
    parser.add_argument('--ui', action='store_true')
    parser.add_argument('--output', type=Path)
    args = parser.parse_args()
    binary = Path(args.binary).resolve()
    print('Native platform:', platform.system(), platform.release(), platform.version(), flush=True)
    output = args.output or Path(__file__).resolve().parents[1] / '.test/output-urls'
    output.mkdir(parents=True, exist_ok=True)
    direct = urllib.request.build_opener(urllib.request.ProxyHandler({}))
    for listen_host in ('127.0.0.1', '0.0.0.0'):
        with socket.socket() as sock:
            sock.bind(('127.0.0.1', 0)); port = sock.getsockname()[1]
        with tempfile.TemporaryDirectory(dir=output) as folder:
            config = Path(folder) / 'config.json'
            with (Path(folder) / 'server.log').open('wb') as log:
                proc = subprocess.Popen([str(binary), '--config', str(config), '--listen', f'{listen_host}:{port}', '--open=false'], stdout=log, stderr=log, creationflags=getattr(subprocess, 'CREATE_NO_WINDOW', 0))
                try:
                    def get(host, path):
                        with direct.open(f'http://{host}:{port}{path}', timeout=5) as response:
                            return response.read()
                    for _ in range(100):
                        if proc.poll() is not None: raise AssertionError('Test server exited during startup')
                        try: get('127.0.0.1', '/api/health'); break
                        except OSError: time.sleep(.05)
                    else: raise AssertionError('Test server startup timed out')
                    samples = {}
                    for host in ('localhost', '127.0.0.1'):
                        state = json.loads(get(host, '/api/state'))
                        assert state['active_listen'] == f'{listen_host}:{port}'
                        samples[host] = [get(host, path) for path in ('/overlay', '/overlay.js', '/overlay.css', '/render.js', '/api/overlay-state')]
                        public = json.loads(samples[host][-1])
                        for key in ('token', 'listen', 'active_listen', 'restart_required', 'ocr'):
                            assert key not in public, key
                        with direct.open(f'http://{host}:{port}/api/overlay-events', timeout=5) as response:
                            for _ in range(10):
                                line = response.readline()
                                if line.startswith(b'data:'):
                                    assert json.loads(line[5:]) == public
                                    break
                            else: raise AssertionError('Missing overlay event')
                    assert samples['localhost'] == samples['127.0.0.1']
                    print('Native OBS localhost/127.0.0.1:', listen_host, 'listener, identical assets/state, sanitized SSE PASS', flush=True)
                    if args.ui and listen_host == '127.0.0.1':
                        verify_ui(f'http://127.0.0.1:{port}', port, output)
                finally:
                    proc.terminate(); proc.wait(timeout=10)


if __name__ == '__main__':
    main()

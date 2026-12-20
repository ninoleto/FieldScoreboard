"""Editable shot presets and protection with an isolated, simulated ScoreSight source."""
import json
import math
import os
import shutil
import tempfile
from pathlib import Path

from playwright.sync_api import expect
from ui_touch_checks import choose, navigate, no_overflow


def check_dialog(page, output, label):
    edit = page.locator('#editShotPresets')
    dialog = page.locator('#shotPresetDialog')
    expect(dialog).to_be_visible()
    assert dialog.locator('input').count() == 3
    assert dialog.locator('input,button').evaluate_all(
        'es=>es.every(e=>e.getBoundingClientRect().height>=64 && e.getBoundingClientRect().width>=64)')
    assert dialog.evaluate('e=>e.getBoundingClientRect().top>=0 && e.getBoundingClientRect().bottom<=innerHeight+1')
    assert page.locator('.ocr-match-target .ocr-time-format + .ocr-protection #shotOCRProtection').count() == 1
    assert page.locator('#shotOCRProtection').count() == 1
    assert page.locator('.ocr-protection label').bounding_box()['height'] >= 64
    assert page.locator('.ocr-protection label').inner_text() == 'Keep shot clock hidden after Auto-hide'
    expect(page.locator('.ocr-protection h5')).to_have_text('Shot clock OCR protection')
    expect(page.locator('#shotProtectionHelp p')).to_have_text([
        'Prevents incorrect OCR readings from making the shot clock reappear when the physical scoreboard replaces numbers with text or symbols.',
        'Once automatically hidden, the shot clock remains hidden even if ScoreSight detects new numbers. Normal visibility resumes when the Match clock reset is confirmed or a new period begins.',
        'Requires Auto-hide and OCR control of both clocks.',
    ])
    assert page.locator('#shotProtectionHelp').evaluate('e=>parseFloat(getComputedStyle(e).rowGap)>=10')
    assert edit.bounding_box()['height'] >= 64
    no_overflow(page)
    page.screenshot(path=str(output / f'presets-{label}.png'))
    page.locator('#shotPreset3').fill('3600')
    page.locator('[data-number-step="shotPreset3:1"]').click()
    expect(page.locator('#shotPreset3')).to_have_value('3600')
    page.locator('#cancelShotPresets').click()
    expect(edit).to_be_focused()


def check_preset_edits(page, request, root, width):
    output = root / '.test'
    edit = page.locator('#editShotPresets')
    dialog = page.locator('#shotPresetDialog')
    inputs = dialog.locator('input')
    buttons = page.locator('[data-shot-preset]')
    save = page.locator('#saveShotPresets')
    touch = width == 375
    page.mouse.move(0, 0)
    for button in buttons.all():
        expect(button).to_have_css('background-color', 'rgb(152, 69, 0)')
        expect(button).to_have_css('color', 'rgb(255, 255, 255)')
    assert edit.evaluate("e=>getComputedStyle(e).backgroundColor!=='rgb(152, 69, 0)'")
    page.locator('.shot-duration-presets').screenshot(path=str(output / f'buttons-{width}.png'))
    if width == 1920:
        edit.focus()
        page.keyboard.press('Tab')
        expect(buttons.first).to_be_focused()
        expect(buttons.first).to_have_css('outline-width', '3px')
        buttons.first.hover()
        expect(buttons.first).to_have_css('background-color', 'rgb(174, 82, 5)')
        page.mouse.down()
        expect(buttons.first).to_have_css('background-color', 'rgb(117, 51, 0)')
        page.mouse.move(0, 0)
        page.mouse.up()
    edit.tap() if touch else edit.click()
    check_dialog(page, output, width)
    page.locator('.ocr-protection').screenshot(path=str(output / f'protection-{width}.png'))
    expect(buttons).to_have_text(['14s', '25s', '28s'])
    edit.press('Enter')
    page.locator('[data-number-step="shotPreset1:1"]').click()
    page.locator('[data-number-step="shotPreset2:-1"]').click()
    page.wait_for_timeout(550)
    assert inputs.evaluate_all('es=>es.map(e=>e.valueAsNumber)') == [15, 24, 28]
    page.keyboard.press('Escape')
    expect(edit).to_be_focused()
    page.locator('#shotSeconds').fill('37')
    edit.click()
    for bad in ('', '0', '3601', '1.5'):
        inputs.first.fill(bad)
        save.click()
        expect(dialog).to_be_visible()
        assert not inputs.first.evaluate('e=>e.validity.valid')
    assert request('/api/state')['shot_presets'] == [14, 25, 28]
    for i, seconds in enumerate([1, 18, 3600]):
        inputs.nth(i).fill(str(seconds))
    before = request('/api/state')
    with page.expect_response('**/api/shot-presets') as event:
        save.tap() if touch else save.press('Enter')
    after = event.value.json()
    assert event.value.ok and after['shot_presets'] == [1, 18, 3600]
    for key in ('shot', 'main', 'layout'):
        assert before[key] == after[key]
    expect(edit).to_be_focused()
    expect(buttons).to_have_text(['1s', '18s', '3600s'])
    expect(page.locator('#shotSeconds')).to_have_value('37')
    assert '18s / 3600s' in page.locator('.clock-follow-note').inner_text()
    no_overflow(page)
    with page.expect_response('**/api/clock/shot/set') as event:
        buttons.nth(1).click()
    assert event.value.request.post_data_json == {'seconds': 18, 'direction': 'down'}
    assert event.value.json()['shot']['state'] == 'ready'
    request('/api/clock/both/start', {})
    edit.click()
    page.locator('#restoreShotPresets').click()
    assert inputs.evaluate_all('es=>es.map(e=>e.valueAsNumber)') == [14, 25, 28]
    before = request('/api/state')
    assert before['shot_presets'] == [1, 18, 3600]
    with page.expect_response('**/api/shot-presets') as event:
        save.click()
    after = event.value.json()
    for key in ('main', 'shot'):
        assert after[key]['state'] == 'running'
        assert after[key]['duration_seconds'] == before[key]['duration_seconds']
        assert 0 < after[key]['remaining_seconds'] <= before[key]['remaining_seconds']
    expect(buttons).to_have_text(['14s', '25s', '28s'])
    request('/api/clock/both/pause', {})
    print('Preset dialog, validation, cancel, paused/running, drafts and restore:', width, 'PASS', flush=True)


def check_combined_buttons(page, request):
    start = page.locator('[data-clock-action="both:start"]')
    pause = page.locator('[data-clock-action="both:pause"]')

    def check(main, shot):
        for target, state in [('main', main), ('shot', shot)]:
            expect(page.locator('#' + target + 'State')).to_have_text(state.upper())
        expect(start).to_have_js_property('disabled', main == shot == 'running')
        expect(pause).to_have_js_property('disabled', 'running' not in (main, shot))

    check('ready', 'ready')
    start.click()
    check('running', 'running')
    page.locator('[data-clock-action="main:pause"]').click()
    check('paused', 'running')
    pause.click()
    check('paused', 'paused')
    page.locator('[data-clock-action="main:start"]').click()
    check('running', 'paused')
    start.click()
    check('running', 'running')
    # The same HTTP actions are available from Bitfocus Companion.
    request('/api/clock/shot/pause', {})
    check('running', 'paused')
    request('/api/clock/both/pause', {})
    check('paused', 'paused')
    request('/api/clock/shot/set', {'seconds': 1, 'direction': 'down'})
    request('/api/clock/both/start', {})
    check('running', 'completed')
    pause.click()
    check('paused', 'completed')
    start.click()
    check('running', 'running')
    request('/api/clock/both/reset', {})
    check('ready', 'ready')
    print('Combined feedback, mixed states, external commands and expiration PASS', flush=True)


def check_shot_zoom(browser, base, root):
    for zoom in (2, 4):
        with tempfile.TemporaryDirectory(dir=root / '.test') as folder:
            profile = Path(folder) / 'Default'
            profile.mkdir()
            level = math.log(zoom) / math.log(1.2)
            (profile / 'Preferences').write_text(json.dumps({'partition': {'default_zoom_level': {'x': level}}}))
            executable = (os.environ.get('CHROMIUM_PATH') or shutil.which('chromium')
                          or shutil.which('google-chrome') or browser.browser_type.executable_path)
            context = browser.browser_type.launch_persistent_context(
                folder, headless=True, executable_path=executable,
                viewport={'width': 1920, 'height': 1080})
            try:
                page = context.pages[0]
                page.goto(base)
                assert page.evaluate('innerWidth') == 1920 / zoom
                page.locator('#editShotPresets').click()
                page.evaluate('window.scrollTo(0,0)')
                check_dialog(page, root / '.test', f'zoom-{zoom}')
            finally:
                context.close()
    print('Shot preset editor at native 200% and 400% browser zoom PASS', flush=True)


def check_protection(browser, base, request, wait, source):
    live = browser.new_page(viewport={'width': 1920, 'height': 1080})
    editor = browser.new_page()
    overlay = browser.new_page()
    live.goto(base)
    editor.goto(base)
    navigate(editor, 'editor')
    overlay.goto(base + '/overlay')
    switch = live.locator('#shotOCRProtection')
    expect(switch).not_to_be_checked()
    switch.press('Space')
    wait(lambda s: s['shot_ocr_protection'])
    expect(switch).to_be_focused()
    expect(live.locator('#ocr-main-auto-format')).not_to_be_checked()
    live.locator('label.floating-preference:visible').click()
    live.evaluate('scrollTo(0,document.body.scrollHeight)')
    expect(live.locator('#floatingPreview')).to_be_visible()
    for target in ('main', 'shot'):
        request('/api/ocr/follow', {'target': target})
    expect(live.locator('[data-shot-preset]').first).to_be_disabled()
    stages = [(live, 'previewStage'), (live, 'floatingStage'), (editor, 'editorStage'), (overlay, 'overlayStage')]

    def check(main, shot, visible, latched):
        source.update(main=main, shot=shot)
        state = wait(lambda s: s['ocr']['last_accepted'] == main and s['ocr']['targets']['shot']['last_accepted'] == shot
                     and s['shot_visible'] == visible and s['shot_ocr_latched'] == latched)
        assert state['shot']['remaining_seconds'] == int(shot)
        public = request('/api/overlay-state')
        assert public['shot_visible'] == visible and public['shot'] == state['shot']
        assert not {'shot_ocr_protection', 'shot_ocr_latched', 'shot_presets', 'ocr'}.intersection(public)
        for page, stage in stages:
            node = page.locator(f'#{stage} [data-id="shot_clock"]')
            expect(node).to_have_text(state['shot']['display'])
            if visible:
                expect(node).to_be_visible()
            else:
                expect(node).to_have_css('display', 'none')

    check('30.01', '30', True, False)
    check('30.00', '30', False, True)
    check('29.99', '5', False, True)
    live.reload()
    expect(switch).to_be_checked()
    live.evaluate('scrollTo(0,document.body.scrollHeight)')
    expect(live.locator('#floatingPreview')).to_be_visible()
    source['status'] = 503
    assert wait(lambda s: s['ocr']['connection'] == 'error')['shot_ocr_latched']
    source['status'] = 200
    check('23.45', '2', False, True)
    check('0', '0', False, True)
    check('8:00', '24', True, False)
    check('22', '24', False, True)
    check('21', '1', False, True)
    switch.press('Space')
    check('21', '1', True, False)
    check('20', '24', False, False)
    check('19', '1', True, False)
    switch.press('Space')
    check('18', '24', False, True)
    check('17', '1', False, True)
    request('/api/ocr/manual', {'target': 'shot'})
    check('17', '1', True, False)
    request('/api/ocr/follow', {'target': 'shot'})
    check('16', '2', True, False)
    check('15', '24', False, True)
    check('14', '1', False, True)
    live.locator('#floatingClose').click()
    live.locator('#editShotPresets').click()
    live.locator('#shotPreset2').fill('17')
    live.locator('#saveShotPresets').click()
    expect(live.locator('[data-shot-preset="17"]')).to_be_disabled()
    assert request('/api/state')['shot_ocr_latched']
    request('/api/ocr/disconnect', {})
    expect(live.locator('[data-shot-preset="17"]')).to_be_enabled()
    navigate(live, 'setup')
    choose(live, 'builderAction', 'shot:set')
    live.locator('#builderMinutes').fill('0')
    live.locator('#builderSeconds').fill('24')
    expect(live.locator('#builderBody')).to_have_text('{"seconds":24,"direction":"down"}')
    for page in (live, editor, overlay):
        page.close()
    print('Shot OCR protection, source loss, takeover, Live/floating/editor/OBS visibility and Bitfocus Companion PASS', flush=True)

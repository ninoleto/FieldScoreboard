"""v0.1.4 production countdown, presentation matrix and shared-renderer checks."""
import copy
import itertools
import re
import time

SEQUENCE = [('8:00', 48000), ('08:00', 48000), ('01:01', 6100), ('1:00', 6000),
            ('59.99', 5999), ('59.98', 5998), ('59.9', 5990), ('30.65', 3065),
            ('10.01', 1001), ('10.00', 1000), ('9.99', 999), ('9.85', 985), ('9.8', 980), ('9', 900), ('09.05', 905), ('9.04', 904), ('00.01', 1), ('00.00', 0), ('0', 0), ('10', 1000), ('1:00', 6000), ('8:00', 48000)]
# ScoreSight's custom format for ordinary one/two-minute-digit scoreboards.
SCORESIGHT_REGEX = r'^(?:[0-9]{1,2}:[0-5][0-9]|[0-5]?[0-9](?:\.[0-9]{1,2})?)$'


def expected(cs, enabled, precision, zero, style, output):
    if not enabled:
        seconds = (cs + 99) // 100
        minute = str(seconds // 60) if output == 'M:SS' else f'{seconds // 60:02}'
        return f'{minute}:{seconds % 60:02}'
    minute = str(cs // 6000) if output == 'M:SS' else f'{cs // 6000:02}'
    if cs >= 6000:
        return f'{minute}:{cs // 100 % 60:02}'
    text = str(cs // 100) if zero == 'hide' else f'{cs // 100:02}'
    if precision == 'SS.t': text += f'.{cs // 10 % 10}'
    if precision == 'SS.tt': text += f'.{cs % 100:02}'
    return {'visible': minute + ':', 'invisible': ':', 'clean': ''}[style] + text


def verify_hundredths(request, wait_for, fixture):
    for raw, _ in SEQUENCE:
        assert re.fullmatch(SCORESIGHT_REGEX, raw), raw
    for raw in ('60', '60.00', '59.999', '00:60', '-9.75', ' 9.75', '9.75\n', '00:30.65'):
        assert not re.fullmatch(SCORESIGHT_REGEX, raw), raw
    request('/api/ocr/manual', {'target': 'main'})
    request('/api/display', {'field': 'main_clock_format', 'value': 'MM:SS'})
    address = request('/api/state')['ocr']['address']
    cases = []
    for output, enabled, precision, zero, style in itertools.product(('MM:SS', 'M:SS'), (False, True), ('SS', 'SS.t', 'SS.tt'), ('show', 'hide'), ('visible', 'invisible', 'clean')):
        request('/api/display', {'field': 'main_clock_format', 'value': output})
        setting = {'enabled': enabled, 'final_minute_format': precision, 'second_leading_zero': zero, 'final_minute_style': style}
        request('/api/ocr/time-format', setting)
        fixture.update(text='8:00', state='Success', status=200, missing=False, delay=0, home='7')
        wait_for(lambda s: s['ocr']['can_follow'] and s['ocr']['last_accepted'] == '8:00')
        request('/api/ocr/follow', {'target': 'main'})
        request('/api/ocr/follow', {'target': 'home_score'})
        before = request('/api/state')
        samples = []
        for raw, cs in SEQUENCE:
            fixture['text'] = raw
            s = wait_for(lambda s: s['ocr']['last_accepted'] == raw)
            assert s['main']['remaining_seconds'] == cs / 100 and s['main']['state'] == 'ocr', s['main']
            assert s['main']['display'] == expected(cs, enabled, precision, zero, style, output), (setting, raw, s['main'])
            assert request('/api/overlay-state')['main'] == s['main']
            for key in ('layout', 'shot', 'away_score', 'home_fouls', 'away_fouls', 'period'):
                assert s[key] == before[key], key
            samples.append(copy.deepcopy(s))
        cases.append({'setting': setting, 'samples': samples})
        fixture['text'] = '30.65'
        held = wait_for(lambda s: s['main']['remaining_seconds'] == 30.65)['main']
        fixture.update(text='59.999', home='8')
        s = wait_for(lambda s: s['ocr']['reading'] == 'malformed' and s['home_score'] == 8)
        assert s['main'] == held and s['ocr']['last_accepted'] == '30.65'
        fixture.update(status=503)
        s = wait_for(lambda s: s['ocr']['connection'] == 'error')
        assert s['main'] == held and s['ocr']['following']
        fixture.update(status=200, text='30.64')
        wait_for(lambda s: s['main']['remaining_seconds'] == 30.64)
        s = request('/api/ocr/manual', {'target': 'main'})
        assert s['main']['remaining_seconds'] == 30.64 and s['main']['display'] == ('0:31' if output == 'M:SS' else '00:31') and s['main']['state'] == 'paused'
        request('/api/ocr/disconnect', {})
        request('/api/ocr/connect', {'address': address})
        fixture['text'] = '8:00'
        s = wait_for(lambda s: s['ocr']['last_accepted'] == '8:00')
        assert not s['ocr']['following'] and s['main']['remaining_seconds'] == 30.64
        assert s['ocr']['main_time_format'] == setting
    request('/api/ocr/follow', {'target': 'main'})
    # Toggle padding on the same held reading: 10–59.99 must be identical,
    # while below 10 it changes only padding, preserving precision and style.
    for output, precision, style in itertools.product(('MM:SS', 'M:SS'), ('SS', 'SS.t', 'SS.tt'), ('visible', 'invisible', 'clean')):
        request('/api/display', {'field': 'main_clock_format', 'value': output})
        for raw, cs in [('10.00', 1000), ('10.01', 1001), ('29', 2900), ('29.85', 2985), ('30.65', 3065), ('59', 5900), ('59.9', 5990), ('59.99', 5999), ('9.85', 985)]:
            fixture['text'] = raw
            wait_for(lambda s: s['ocr']['last_accepted'] == raw)
            settings = {'enabled': True, 'final_minute_format': precision, 'final_minute_style': style}
            shown = request('/api/ocr/time-format', {**settings, 'second_leading_zero': 'show'})
            hidden = request('/api/ocr/time-format', {**settings, 'second_leading_zero': 'hide'})
            assert hidden['ocr']['main_time_format'] == {**settings, 'second_leading_zero': 'hide'}
            assert hidden['main']['remaining_seconds'] == shown['main']['remaining_seconds'] == cs / 100
            if cs >= 1000:
                assert hidden['main'] == shown['main'], (output, precision, style, raw)
            else:
                assert hidden['main']['display'] == expected(cs, True, precision, 'hide', style, output)
                assert shown['main']['display'] == expected(cs, True, precision, 'show', style, output)
            assert request('/api/overlay-state')['main'] == hidden['main']
    print('SIMULATED leading-zero independence: 162 same-reading toggles across both Output formats, all precisions/styles, 10–59.99 unchanged and below-10 padding only PASS', flush=True)
    fixture['text'] = '00.01'
    wait_for(lambda s: s['main']['remaining_seconds'] == .01)
    time.sleep(1.2)
    assert request('/api/state')['main']['remaining_seconds'] == .01, 'independent OCR tick'
    request('/api/ocr/manual', {'target': 'main'})
    request('/api/ocr/time-format', {'enabled': False, 'final_minute_format': 'SS', 'final_minute_style': 'clean', 'second_leading_zero': 'show'})
    request('/api/display', {'field': 'main_clock_format', 'value': 'MM:SS'})
    print('SIMULATED hundredths: 72 combinations x complete 22-reading countdown/reset, rejection isolation, loss, takeover/reconnect, exact hold and regex PASS', flush=True)
    return cases


def verify_hundredths_ui(base, request, wait_for, fixture, root, cases):
    import os
    import shutil
    from playwright.sync_api import sync_playwright, expect
    from ui_touch_checks import navigate
    # Replay every actual backend snapshot through every shared stage class.
    # Compare natural clean text, reserved prefix/fraction widths and anchors.
    matrix = r'''cases=>{
      const host=document.createElement('div');host.style.cssText='position:relative;width:1920px;height:1080px';document.body.append(host);
      const stage=document.createElement('div');host.append(stage);let checked=0;const failures=[];
      for(const kind of ['stage-preview','stage-editor','stage-floating','stage-overlay']){
       stage.className='stage '+kind;
       for(const align of ['left','center','right'])for(const font of ['sans','mono','serif','heavy'])for(const transform of [null,{scale_x:1.4,scale_y:.8,lock_aspect:false}])for(const c of cases){
        let baseline=null;
        for(const s of c.samples){
         const layout=structuredClone(s.layout);Object.assign(layout.elements.main_clock,{x:960,y:80,align,font,size:70,transform});
         FieldStage.paint(stage,s,layout,null);const node=stage.querySelector('[data-id="main_clock"]'),r=node.getBoundingClientRect();
         const anchor=align==='left'?0:align==='center'?.5:1;
         if(Math.abs(r.left+r.width*anchor-host.getBoundingClientRect().left-960)>.05)failures.push('anchor shifted');
         if(node.textContent!==s.main.display)failures.push('text differs');
         const plain=!c.setting.enabled||(c.setting.final_minute_style==='clean'&&c.setting.final_minute_format!=='SS');
         if(plain){
          const clone=node.cloneNode(false);clone.textContent=s.main.display;stage.append(clone);const b=clone.getBoundingClientRect();
          if(node.querySelector('.clock-run')||['left','top','width','height'].some(k=>Math.abs(r[k]-b[k])>.05))failures.push('natural text differs');
          clone.remove();
         }else{
          const sec=node.querySelector('.clock-seconds').getBoundingClientRect();const geometry=[r.width,sec.left,sec.width];
          if(baseline&&geometry.some((v,i)=>Math.abs(v-baseline[i])>.05))failures.push('reserved columns shifted');
          baseline=geometry;
          const minutes=node.querySelector('.clock-minutes'),fraction=node.querySelector('.clock-tenths');
          if(minutes.dataset.reserve!==(s.layout.main_clock_format==='M:SS'?'0':'00'))failures.push('minute reserve');
          const digits={'SS':0,'SS.t':1,'SS.tt':2}[c.setting.final_minute_format];
          if(digits&&fraction.dataset.reserve!=='.'+'0'.repeat(digits))failures.push('fraction reserve');
          if(s.main.remaining_seconds<60&&c.setting.final_minute_style!=='visible'&&minutes.textContent)failures.push('hidden zeros visible');
         }
         checked++;
        }
       }
      }
      host.remove();return {checked,failures:failures.slice(0,5)};
    }'''
    with sync_playwright() as pw:
        browser = pw.chromium.launch(executable_path=os.environ.get('CHROMIUM_PATH') or shutil.which('chromium') or shutil.which('google-chrome'))
        context = browser.new_context(viewport={'width': 1920, 'height': 1080})
        page = context.new_page(); page.goto(base)
        overlay = context.new_page(); overlay.goto(base + '/overlay')
        for target, label in ((page, 'operator'), (overlay, 'OBS')):
            result = target.evaluate(matrix, cases)
            assert not result['failures'], (label, result)
            print('Hundredths renderer:', label, result['checked'], 'snapshots/stages/fonts/anchors/transforms PASS', flush=True)
        fixture.update(text='9.85', state='Success', status=200, missing=False, delay=0)
        request('/api/ocr/manual', {'target': 'main'})
        wait_for(lambda s: s['ocr']['can_follow'] and s['ocr']['last_accepted'] == '9.85')
        request('/api/ocr/follow', {'target': 'main'})
        page.locator('label:has(#floating-control-enabled)').click()
        page.locator('#ocr-main-heading').scroll_into_view_if_needed()
        for zero, style, text in [('show', 'visible', '00:09.85'), ('hide', 'visible', '00:9.85'), ('hide', 'invisible', ':9.85'), ('hide', 'clean', '9.85')]:
            request('/api/ocr/time-format', {'enabled': True, 'final_minute_format': 'SS.tt', 'second_leading_zero': zero, 'final_minute_style': style})
            for target, selector in ((page, '#previewStage'), (page, '#floatingStage'), (overlay, '#overlayStage')):
                expect(target.locator(selector + ' [data-id="main_clock"]')).to_have_text(text)
            overlay.evaluate("document.body.style.setProperty('background-color','#101c2c','important')")
            overlay.screenshot(path=str(root / '.test/release-v0.1.4-seconds' / f'hundredths-{zero}-{style}.png'))
        navigate(page, 'editor')
        expect(page.locator('#editorStage [data-id="main_clock"]')).to_have_text('9.85')
        page.locator('label:has(#floating-editor-enabled)').click()
        page.locator('#elementColor').scroll_into_view_if_needed()
        expect(page.locator('#floatingStage [data-id="main_clock"]')).to_have_text('9.85')
        page.locator('#elementX').fill('777'); page.locator('#elementX').blur()
        navigate(page, 'control')
        request('/api/ocr/time-format', {'enabled': True, 'final_minute_format': 'SS.tt', 'second_leading_zero': 'show', 'final_minute_style': 'visible'})
        navigate(page, 'editor'); assert page.locator('#elementX').input_value() == '777'
        page.locator('#discardLayout').click()
        assert request('/api/state')['ocr']['main_time_format']['final_minute_format'] == 'SS.tt'
        request('/api/ocr/manual', {'target': 'main'})
        expect(overlay.locator('[data-id="main_clock"]')).to_have_text('00:10')
        assert request('/api/state')['main']['remaining_seconds'] == 9.85
        context.close(); browser.close()
    print('Hundredths live/floating/editor/OBS, layout drafts, manual restoration and persisted preference PASS', flush=True)

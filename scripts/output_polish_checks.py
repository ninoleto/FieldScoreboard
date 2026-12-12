"""Focused Output & API layout, reference and clipboard checks; no OCR source I/O."""
import re
from playwright.sync_api import expect
from ui_touch_checks import choose

MATCH_REGEX = r'^(?:\d{1,3}:[0-5]\d|[0-5]?\d(?:\.\d{1,2})?)$'


def verify_output_polish(page, port, touch=False):
    expect(page.locator('#companionBuilder h3')).to_have_text('Bitfocus Companion HTTP Builder')
    expect(page.locator('label', has_text='Selected LAN address for Bitfocus Companion')).to_have_count(1)
    expect(page.locator('.builder-result-header strong')).to_have_text('Generated Bitfocus Companion action')
    assert not re.search(r'(?<!Bitfocus )\bCompanion\b', page.locator('#tab-setup').inner_text())
    assert page.locator('#tab-setup').evaluate("e=>e.lastElementChild.id==='scoreSightReference' && e.lastElementChild.previousElementSibling.id==='companionBuilder'")
    assert page.locator('#ocrHeading').evaluate("e=>!!e.closest('#tab-control')")
    cards = page.locator('.setup-grid>.card').evaluate_all('''es=>es.map(e=>{
      const r=e.getBoundingClientRect(),h=e.querySelector('h3').getBoundingClientRect(),s=getComputedStyle(e);
      return {x:r.x,y:r.y,width:r.width,bottom:r.bottom,headingY:h.y,padding:s.padding};
    })''')
    if page.evaluate('innerWidth') > 1100:
        assert abs(cards[0]['width'] - cards[1]['width']) < 1, cards
        for key in ('y', 'bottom', 'headingY'):
            assert abs(cards[0][key] - cards[1][key]) < 1, (key, cards)
        assert cards[0]['padding'] == cards[1]['padding']
    else:
        assert cards[1]['y'] >= cards[0]['bottom'], cards
    width = page.locator('.setup-grid').bounding_box()['width']
    for selector in ('#companionBuilder', '#scoreSightReference'):
        assert abs(page.locator(selector).bounding_box()['width'] - width) < 1
    for panel in ('.obs-card', '.network-card'):
        rows = page.locator(panel + ' .copy-url').evaluate_all('''es=>es.map(e=>{
          const b=e.querySelector('button').getBoundingClientRect(),c=e.querySelector('code').getBoundingClientRect();
          return {buttonWidth:b.width,buttonHeight:b.height,codeWidth:c.width,codeHeight:c.height};
        })''')
        for row in rows:
            assert row['buttonHeight'] >= 64 and row['codeHeight'] >= 64, row
            assert abs(row['buttonHeight'] - row['codeHeight']) < 1, row
            assert abs(row['buttonWidth'] - rows[0]['buttonWidth']) < 1, rows
            assert abs(row['codeWidth'] - rows[0]['codeWidth']) < 1, rows
    expect(page.locator('.obs-instructions li')).to_have_text([
        'Create a 1920×1080 scoreboard scene in OBS.',
        'Add one Browser Source with this URL (1920 × 1080).',
        'Import your graphics and position elements in Layout editor.',
        'Nest the scoreboard scene in your production scene.',
    ])
    assert page.locator('.obs-instructions li').evaluate_all('es=>es.every(e=>parseFloat(getComputedStyle(e).marginTop)<=6)')
    choose(page, 'builderAction', 'score:home:+1')
    expect(page.locator('#builderActionChoice')).to_have_attribute('aria-label', 'Bitfocus Companion action: Home score +1')
    expect(page.locator('#builderMethod')).to_have_text('POST')
    expect(page.locator('#builderBody')).to_have_text('{"field":"home_score","delta":1}')
    choose(page, 'builderAction', 'state:get')
    expect(page.locator('#builderMethod')).to_have_text('GET')
    expect(page.locator('.companion-guide summary')).to_have_text('Beginner guide — setup Bitfocus Companion')
    field = page.locator('#matchClockRegex')
    expect(field).to_have_value(MATCH_REGEX)
    assert field.evaluate('e=>e.readOnly')
    expect(page.locator('#scoreSightReference h3')).to_have_text('Optional ScoreSight connection')
    expect(page.locator('#scoreSightReference>p')).to_have_text('Connect ScoreSight under Live control → ScoreSight OCR. Map clocks, scores, fouls and numeric period independently at the bottom of Live control. Automatic sport rules are not implemented.')
    expect(page.locator('.scoresight-filters h4')).to_have_text('Recommended ScoreSight recognition filters')
    expect(page.locator('.recognition-instructions li')).to_have_text([
        'Select the Time detection box in ScoreSight.', 'Open Box settings.',
        'Replace the regex field below Format with the copied pattern.', 'Verify that readings are accepted.',
    ])
    for value in ('08:00', '8:00', '59', '59.9', '59.99', '09.10', '9.10', '999:59'):
        assert re.fullmatch(MATCH_REGEX, value), value
    assert not re.fullmatch(MATCH_REGEX, '1000:00')
    button = page.locator('#copyMatchClockRegex')
    assert button.bounding_box()['height'] >= 64
    mutations = []
    page.on('request', lambda request: mutations.append(request.url) if request.method != 'GET' else None)
    if touch: button.tap()
    else: button.focus(); page.keyboard.press('Enter')
    page.wait_for_function('(value)=>window.__copied===value', arg=MATCH_REGEX)
    expect(button).to_be_focused()
    # Exercise the existing clipboard fallback without touching the OS clipboard.
    page.evaluate("""() => {
      window.__clipboardWrite=navigator.clipboard.writeText;
      navigator.clipboard.writeText=async()=>{throw Error('Simulated unavailable clipboard API')};
      window.__originalCopy=document.execCommand;
      document.execCommand=command=>{if(command!=='copy')return false;window.__fallbackCopy=document.activeElement.value;return true};
    }""")
    button.click()
    page.wait_for_function('(value)=>window.__fallbackCopy===value', arg=MATCH_REGEX)
    page.evaluate('() => {navigator.clipboard.writeText=window.__clipboardWrite;document.execCommand=window.__originalCopy;}')
    assert not mutations, 'Copying reference unexpectedly wrote to the server'


def verify_real_regex_clipboard(browser, base):
    from ui_touch_checks import navigate
    context = browser.new_context(permissions=['clipboard-read', 'clipboard-write'])
    page = context.new_page()
    # Connection states are simulated in the operator response; no ScoreSight
    # request or ownership/settings mutation occurs in this reference test.
    connection = {'value': 'disconnected'}
    def state(route):
        response = route.fetch(); body = response.json()
        body['ocr']['connection'] = connection['value']
        route.fulfill(response=response, json=body)
    context.route(base + '/api/state', state)
    mutations = []
    page.on('request', lambda request: mutations.append(request.url) if request.method != 'GET' else None)
    page.goto(base); navigate(page, 'setup')
    for value in ('disconnected', 'connected', 'error'):
        connection['value'] = value
        page.wait_for_timeout(350)
        expect(page.locator('#copyMatchClockRegex')).to_be_enabled()
        page.locator('#copyMatchClockRegex').click()
        assert page.evaluate('navigator.clipboard.readText()') == MATCH_REGEX
    assert not mutations
    context.close()
    print('ScoreSight reference: exact real browser clipboard, API/fallback capture, offline/static availability and simulated connection states PASS', flush=True)

"""Operator wording and dynamic examples in the existing OCR choice dialog."""
import base64
import io
from PIL import Image
from playwright.sync_api import expect
from ui_touch_checks import choose, no_overflow


def verify_format_choices(page, request, wait_for, output, label, touch=False, keyboard=False):
    precision = page.locator('#ocr-main-final-formatChoice')
    appearance = page.locator('#ocr-main-final-styleChoice')
    expect(page.locator('label[for="ocr-main-auto-format"]')).to_have_text('Automatically change clock format in the final minute')
    expect(page.locator('#ocr-main-switch-help')).to_have_text('When enabled, the clock switches from minutes and seconds to seconds only below 1 minute.')
    expect(page.locator('#ocr-main-format-help')).to_have_text('ScoreSight controls the clock while Follow OCR is active. These settings only change how time is displayed. Your normal Match Clock format returns when you take manual control.')
    expect(page.locator('#ocr-main-format-off')).to_be_hidden()
    expect(page.locator('#ocr-main-second-zero-help')).to_have_text('Hiding the leading zero only affects values below 10 seconds. Values from 10 to 59.99 seconds stay unchanged.')
    assert page.locator('.ocr-time-format select').evaluate_all('es=>es.map(e=>e.id)') == ['ocr-main-final-format', 'ocr-main-final-style', 'ocr-main-second-zero']
    assert page.locator('#ocr-main-second-zero').get_attribute('aria-describedby').split()[0] == 'ocr-main-second-zero-help'
    styles = ('visible', 'invisible', 'clean')
    descriptions = ['Standard minutes-and-seconds appearance.', 'Hide the leading zeros while keeping the seconds in their original position.', 'Display seconds without the minutes prefix.']

    def pick(index):
        option = page.locator(f'#touchChoiceList [data-index="{index}"]')
        assert option.bounding_box()['height'] >= 64
        if keyboard:
            page.keyboard.press('Home')
            for _ in range(index): page.keyboard.press('ArrowDown')
            expect(option).to_be_focused()
            page.keyboard.press('Enter')
        elif touch:
            # Tap the far lower-right of the whole option, outside its label.
            box = option.bounding_box()
            option.tap(position={'x': box['width'] - 12, 'y': box['height'] - 12})
        else:
            option.click()
        expect(page.locator('#touchChoiceDialog')).not_to_be_visible()

    for mode_index, (mode, caption, example) in enumerate((('SS', 'Whole seconds — 30', '29'), ('SS.t', 'Tenths of a second — 30.6', '29.8'), ('SS.tt', 'Hundredths of a second — 30.65', '29.85'))):
        expect(precision).to_be_enabled()
        precision.click()
        expect(page.locator('#touchChoiceHeading')).to_have_text('Time precision')
        expect(page.locator('#touchChoiceList button')).to_have_text(['Whole seconds — 30', 'Tenths of a second — 30.6', 'Hundredths of a second — 30.65'])
        assert all(b['height'] >= 64 for b in page.locator('#touchChoiceList button').evaluate_all('es=>es.map(e=>({height:e.getBoundingClientRect().height}))'))
        pick(mode_index)
        expect(precision).to_be_enabled(); expect(precision).to_be_focused()
        expect(precision).to_have_attribute('aria-label', 'Time precision: ' + caption)
        labels = ['Show zeros — 00:' + example, 'Hide zeros — :' + example, 'Seconds only — ' + example]
        for index, style in enumerate(styles):
            expect(appearance).to_be_enabled(); appearance.click()
            expect(page.locator('#touchChoiceHeading')).to_have_text('Final-minute appearance')
            for i, text in enumerate(labels):
                option = page.locator(f'#touchChoiceList [data-index="{i}"]')
                expect(option).to_contain_text(text)
                expect(option.locator('.touch-choice-description')).to_have_text(descriptions[i])
                assert option.bounding_box()['height'] >= 64
            selected = page.locator('#touchChoiceList [aria-selected="true"]')
            assert 'selected' in selected.get_attribute('class')
            assert selected.evaluate('e=>getComputedStyle(e).backgroundColor') != page.locator('#touchChoiceList [aria-selected="false"]').first.evaluate('e=>getComputedStyle(e).backgroundColor')
            no_overflow(page)
            if index == 2:
                # Capture the visible viewport directly at real browser zoom;
                # document-offset screenshots can otherwise be blank after scrolling.
                session = page.context.new_cdp_session(page)
                capture = session.send('Page.captureScreenshot', {'format': 'png', 'captureBeyondViewport': False})
                screenshot = base64.b64decode(capture['data'])
                with Image.open(io.BytesIO(screenshot)) as picture:
                    assert any(low != high for low, high in picture.convert('RGB').getextrema()), 'Blank appearance screenshot'
                (output / f'appearance-{label}-{mode}-verified.png').write_bytes(screenshot)
                session.detach()
            pick(index)
            expect(appearance).to_be_enabled(); expect(appearance).to_be_focused()
            expect(appearance).to_have_attribute('aria-label', 'Final-minute appearance: ' + labels[index])
            state = wait_for(lambda s: s['ocr']['main_time_format'] == {'enabled': True, 'final_minute_format': mode, 'final_minute_style': style, 'second_leading_zero': 'show'})
            assert state['ocr']['main_time_format']['final_minute_format'] in ('SS', 'SS.t', 'SS.tt')

    leading = page.locator('#ocr-main-second-zeroChoice')
    assert leading.bounding_box()['height'] >= 64
    assert page.locator('#ocr-main-second-zero').get_attribute('tabindex') == '-1'
    for mode, example in [('SS', ''), ('SS.t', '.8'), ('SS.tt', '.85')]:
        choose(page, 'ocr-main-final-format', mode)
        expect(precision).to_be_enabled()
        for index, zero in enumerate(('show', 'hide')):
            expect(leading).to_be_enabled(); leading.click()
            expect(page.locator('#touchChoiceHeading')).to_have_text('Leading zero below 10 seconds')
            expect(page.locator('#touchChoiceList button')).to_have_text(['Show leading zero — 09' + example, 'Hide leading zero — 9' + example])
            pick(index)
            expect(leading).to_be_enabled(); expect(leading).to_be_focused()
            wait_for(lambda s: s['ocr']['main_time_format']['second_leading_zero'] == zero)
            appearance.click()
            prefix = '00:'
            sample = '29' + example
            expect(page.locator('#touchChoiceList [data-index="0"]')).to_contain_text('Show zeros — ' + prefix + sample)
            expect(page.locator('#touchChoiceList [data-index="1"]')).to_contain_text('Hide zeros — :' + sample)
            expect(page.locator('#touchChoiceList [data-index="2"]')).to_contain_text('Seconds only — ' + sample)
            page.keyboard.press('Escape'); expect(appearance).to_be_focused()
    choose(page, 'ocr-main-second-zero', 'show'); expect(leading).to_be_enabled()

    # An external setting update while open refreshes examples without losing
    # the selected row or keyboard focus. It does not acquire OCR ownership.
    following = request('/api/state')['ocr']['following']
    appearance.click()
    request('/api/ocr/time-format', {'enabled': True, 'final_minute_format': 'SS', 'final_minute_style': 'clean'})
    expect(page.locator('#touchChoiceList [data-index="2"]')).to_contain_text('Seconds only — 29')
    expect(page.locator('#touchChoiceList [data-index="2"]')).not_to_contain_text('29.8')
    expect(page.locator('#touchChoiceList [data-index="2"]')).to_be_focused()
    page.keyboard.press('Escape'); expect(appearance).to_be_focused()
    assert request('/api/state')['ocr']['following'] == following
    choose(page, 'ocr-main-final-style', 'visible'); expect(appearance).to_be_enabled()
    appearance.click()
    request('/api/ocr/time-format', {'enabled': True, 'final_minute_format': 'SS.tt', 'final_minute_style': 'visible', 'second_leading_zero': 'hide'})
    expect(page.locator('#touchChoiceList [data-index="0"]')).to_contain_text('Show zeros — 00:29.85')
    expect(page.locator('#touchChoiceList [data-index="0"]')).to_be_focused()
    page.keyboard.press('Escape'); expect(appearance).to_be_focused()
    # Appearance examples always use 00:29, independent of Output format.
    appearance.click()
    request('/api/display', {'field': 'main_clock_format', 'value': 'M:SS'})
    expect(page.locator('#touchChoiceList [data-index="0"]')).to_contain_text('Show zeros — 00:29.85')
    expect(page.locator('#touchChoiceList [data-index="0"]')).to_be_focused()
    request('/api/display', {'field': 'main_clock_format', 'value': 'MM:SS'})
    expect(page.locator('#touchChoiceList [data-index="0"]')).to_contain_text('Show zeros — 00:29.85')
    page.keyboard.press('Escape'); expect(appearance).to_be_focused()
    # Leading-zero examples follow precision while retaining focus and style.
    leading.click()
    request('/api/ocr/time-format', {'enabled': True, 'final_minute_format': 'SS.t', 'final_minute_style': 'visible', 'second_leading_zero': 'hide'})
    expect(page.locator('#touchChoiceList button')).to_have_text(['Show leading zero — 09.8', 'Hide leading zero — 9.8'])
    expect(page.locator('#touchChoiceList [data-index="1"]')).to_be_focused()
    page.keyboard.press('Escape'); expect(leading).to_be_focused()
    assert request('/api/state')['ocr']['main_time_format']['final_minute_style'] == 'visible'
    choose(page, 'ocr-main-second-zero', 'show'); expect(leading).to_be_enabled()
    choose(page, 'ocr-main-final-style', 'clean'); expect(appearance).to_be_enabled()
    # Keep the existing downstream format tests in their expected clean mode.
    choose(page, 'ocr-main-final-format', 'SS.t')
    expect(precision).to_be_enabled(); expect(precision).to_be_focused()
    print('OCR operator choices:', label, 'labels/examples, persisted values, 64px options, full-row selection, focus and live synchronization PASS', flush=True)

"""Real-server background regression, with an isolated config and generated art.

Usage: python scripts/test_background_ui.py /path/to/native/fieldscoreboard
Requires Playwright and Pillow for test fixtures/pixel inspection only.
"""
from pathlib import Path
from io import BytesIO
import hashlib,json,math,os,shutil,socket,subprocess,sys,tempfile,time
import urllib.request
from PIL import Image,ImageDraw
from playwright.sync_api import sync_playwright
from ui_touch_checks import choose,navigate,no_overflow

root=Path(__file__).resolve().parents[1]
(root/'.test').mkdir(exist_ok=True)
binary=Path(sys.argv[1]).resolve()
with socket.socket() as sock:sock.bind(('127.0.0.1',0));port=sock.getsockname()[1]
base=f'http://127.0.0.1:{port}'

def request(path,method='GET',body=None):
    data=None if body is None else json.dumps(body).encode()
    with urllib.request.urlopen(urllib.request.Request(base+path,data=data,method=method,headers={'Content-Type':'application/json'}),timeout=5) as r:return json.load(r)

def fixture(w,h,ext):
    img=Image.new('RGBA',(w,h),(0,0,0,0))
    draw=ImageDraw.Draw(img);draw.rectangle((w//8,h//8,w*7//8,h*7//8),fill=(32,160,100,255))
    draw.rectangle((w//3,h//3,w*2//3,h*2//3),fill=(220,80,40,128))
    data=BytesIO()
    if ext=='jpg':img=img.convert('RGB')
    img.save(data,format={'png':'PNG','jpg':'JPEG','webp':'WEBP'}[ext])
    return {'name':f'generated-{w}x{h}.{ext}','mimeType':{'png':'image/png','jpg':'image/jpeg','webp':'image/webp'}[ext],'buffer':data.getvalue()}

def rect(page,stage='editorStage'):
    return page.locator('#'+stage+' .stage-bg').evaluate('e=>({x:parseFloat(e.style.left),y:parseFloat(e.style.top),width:parseFloat(e.style.width),height:parseFloat(e.style.height)})')

def close_rect(actual,expected,tolerance=.05):
    for key in ['x','y','width','height']:assert abs(actual[key]-expected[key])<tolerance,(key,actual,expected)

def expected(mode,w,h):
    factor=min(1920/w,1080/h) if mode=='fit' else max(1920/w,1080/h) if mode=='fill' else 1
    width,height=(1920,1080) if mode=='stretch' else (w*factor,h*factor)
    return {'width':width,'height':height,'x':(1920-width)/2,'y':(1080-height)/2}

def sizing_state(page,mode):
    buttons=page.locator('[data-background-preset]')
    selected=page.locator('[data-background-preset][aria-pressed="true"]')
    assert buttons.count()==4 and page.locator('#backgroundSizing,#backgroundSizingChoice').count()==0
    if mode=='custom':
        assert selected.count()==0
        assert page.locator('#backgroundSizingStatus').is_visible()
        assert page.locator('#backgroundSizingStatus').inner_text()=='Custom sizing'
        # Custom is a normal blue status, not an amber warning. It uses the
        # application's existing primary colors without changing sizing state.
        assert page.locator('#backgroundSizingStatus').evaluate('e=>{const s=getComputedStyle(e);return [s.backgroundColor,s.borderTopColor,s.color]}')==['rgb(33, 108, 186)','rgb(52, 132, 208)','rgb(255, 255, 255)']
        page.wait_for_function('()=>[...document.querySelectorAll("[data-background-preset]")].every(e=>getComputedStyle(e).borderTopColor==="rgb(97, 123, 150)"&&getComputedStyle(e.querySelector("strong"),"::before").visibility==="hidden")')
    else:
        assert selected.count()==1 and selected.get_attribute('data-background-preset')==mode
        assert page.locator('#backgroundSizingStatus').is_hidden()
        page.wait_for_function('()=>{const e=document.querySelector("[data-background-preset][aria-pressed=true]");return e&&getComputedStyle(e).backgroundColor==="rgb(23, 101, 83)"}')
        assert selected.locator('strong').evaluate('e=>getComputedStyle(e,"::before").visibility')=='visible'

def select_sizing(page,mode):
    page.locator(f'[data-background-preset="{mode}"]').click()
    sizing_state(page,mode)


def capture_custom_status(page,label):
    import base64
    output=root/'.test/release-v0.1.4-seconds';output.mkdir(exist_ok=True)
    sizing_state(page,'custom')
    page.locator('#backgroundSizingStatus').scroll_into_view_if_needed()
    # Use a viewport capture so real browser zoom does not produce blank images.
    session=page.context.new_cdp_session(page)
    data=base64.b64decode(session.send('Page.captureScreenshot',{'format':'png','captureBeyondViewport':False})['data'])
    with Image.open(BytesIO(data)) as picture:
        assert any(low!=high for low,high in picture.convert('RGB').getextrema())
    (output/f'custom-sizing-{label}.png').write_bytes(data);session.detach()
    print('Custom sizing blue status, dark presets and unchanged geometry:',label,'PASS',flush=True)

def saved_rendering(page,overlay,layout):
    transform=layout['background_transform']
    for target,stage in [(page,'previewStage'),(overlay,'overlayStage')]:
        target.wait_for_function('([stage,t,ref])=>{const e=document.querySelector(`#${stage} .stage-bg`);return e&&e.dataset.path.endsWith(ref)&&["x","y","width","height"].every(k=>Math.abs(parseFloat(e.style[{x:"left",y:"top"}[k]||k])-t[k])<.05)}',arg=[stage,transform,layout['background']])
        close_rect(rect(target,stage),transform)

def save(page):
    page.locator('#saveLayout').click()
    page.wait_for_function("()=>!document.getElementById('saveLayout').disabled && document.getElementById('unsavedBadge').classList.contains('hidden')")

def set_number(page,id,value):
    page.locator('#'+id).fill(str(value));page.locator('#'+id).blur()

def wait_state(page):
    page.wait_for_function("()=>document.getElementById('connected').classList.contains('ok')")

with tempfile.TemporaryDirectory() as folder,sync_playwright() as p:
    config=Path(folder)/'config.json';log=(Path(folder)/'server.log').open('wb')
    def start():
        proc=subprocess.Popen([str(binary),'--config',str(config),'--listen',f'127.0.0.1:{port}','--open=false'],stdout=log,stderr=log)
        for _ in range(100):
            try:request('/api/state');return proc
            except OSError:time.sleep(.1)
        raise RuntimeError('Test server startup failed')
    proc=start()
    executable=os.environ.get('CHROMIUM_PATH') or shutil.which('chromium') or shutil.which('google-chrome')
    browser=p.chromium.launch(headless=True,executable_path=executable)
    try:
        page=browser.new_page(viewport={'width':1440,'height':1000});errors=[]
        page.on('pageerror',lambda e:errors.append(str(e)));page.goto(base);wait_state(page);navigate(page,'editor')
        overlay=browser.new_page(viewport={'width':1920,'height':1080});overlay.goto(base+'/overlay')
        originals=request('/api/state')['layout']['elements']
        assert page.locator('[data-background-preset]:disabled').count()==4
        assert page.locator('[data-background-preset][aria-pressed="true"]').count()==0
        assert page.locator('#backgroundSizingStatus').is_hidden()
        for w,h in [(400,400),(400,800),(1600,200),(1920,1080)]:
            for ext in ['png','jpg','webp']:
                art=fixture(w,h,ext);old=request('/api/state')['layout']
                page.locator('#backgroundFile').set_input_files(art)
                page.wait_for_function('(size)=>document.getElementById("backgroundOriginal").textContent===`Original: ${size[0]} × ${size[1]} px`',arg=[w,h])
                page.wait_for_function("()=>!document.getElementById('importBackground').disabled")
                assert request('/api/state')['layout']==old,'draft import went live'
                assert page.locator('#backgroundLock').is_checked()
                sizing_state(page,'fit')
                close_rect(rect(page),expected('fit',w,h))
                for mode in ['fill','original','stretch','fit']:
                    saved_before=request('/api/state')['layout']
                    select_sizing(page,mode);close_rect(rect(page),expected(mode,w,h))
                    assert request('/api/state')['layout']==saved_before,'preset draft changed saved layout'
                    if saved_before['background']:
                        saved_rendering(page,overlay,saved_before)
                    save(page)
                    saved_mode=request('/api/state')['layout']
                    assert saved_mode['background_transform']['mode']==mode
                    saved_rendering(page,overlay,saved_mode)
                    if ext=='png' and (w,h) in [(400,800),(1600,200)]:
                        # Restore each portrait/landscape preset from a profile,
                        # then Discard a Custom draft without touching OBS.
                        name=f'Sizing {w}x{h} {mode}'
                        request('/api/profiles','POST',{'name':name,'action':'save'})
                        select_sizing(page,'fit' if mode!='fit' else 'fill');save(page)
                        request('/api/profiles','POST',{'name':name,'action':'load'})
                        page.reload();wait_state(page);navigate(page,'editor')
                        sizing_state(page,mode);close_rect(rect(page),expected(mode,w,h))
                        set_number(page,'backgroundWidth',800)
                        assert abs(float(page.locator('#backgroundHeight').input_value())-800*h/w)<.002
                        sizing_state(page,'custom')
                        page.locator('.background-lock').click();set_number(page,'backgroundWidth',900)
                        assert abs(float(page.locator('#backgroundHeight').input_value())-800*h/w)<.002
                        page.once('dialog',lambda d:d.accept());page.locator('#discardLayout').click()
                        sizing_state(page,mode);assert page.locator('#backgroundLock').is_checked()
                        set_number(page,'backgroundX',expected(mode,w,h)['x']+1)
                        sizing_state(page,'custom');saved_rendering(page,overlay,saved_mode)
                        page.once('dialog',lambda d:d.accept());page.locator('#discardLayout').click()
                        sizing_state(page,mode);close_rect(rect(page),expected(mode,w,h))
                save(page)
                layout=request('/api/state')['layout'];transform=layout['background_transform']
                assert transform['original_width']==w and transform['original_height']==h
                with urllib.request.urlopen(base+'/background/'+layout['background']) as response:assert response.read()==art['buffer'],'image file modified'
                assert hashlib.sha256(art['buffer']).hexdigest() in layout['background']
                page.wait_for_function('(t)=>parseFloat(document.querySelector("#previewStage .stage-bg").style.width)===t.width',arg=transform)
                overlay.wait_for_function('(ref)=>document.querySelector(".stage-bg").dataset.path.endsWith(ref)',arg=layout['background'])
                close_rect(rect(page,'previewStage'),transform);close_rect(rect(overlay,'overlayStage'),transform)
                assert overlay.locator('.background-resize-handle,.background-selection-border').count()==0
                if w==400 and h==400 and ext=='png':
                    overlay.locator('.stage-bg').evaluate('e=>e.decode()')
                    screenshot=Image.open(BytesIO(overlay.screenshot(omit_background=True)))
                    assert screenshot.getpixel((100,700))[3]==0,'uncovered OBS canvas opaque'
                    assert screenshot.getpixel((960,540))[3] in range(125,132),'PNG alpha lost'
                    overlay.screenshot(path=str(root/'.test/background-transparent-overlay.png'),omit_background=True)
                    # A taller output viewport exposes overflow beyond the logical
                    # canvas: Fill must clip there, leaving letterboxes transparent.
                    select_sizing(page,'fill');save(page)
                    overlay.wait_for_function('()=>parseFloat(document.querySelector(".stage-bg").style.height)===1920')
                    overlay.set_viewport_size({'width':1920,'height':1400});overlay.wait_for_timeout(100)
                    clipped=Image.open(BytesIO(overlay.screenshot(omit_background=True)))
                    assert clipped.getpixel((960,100))[3]==0 and clipped.getpixel((960,1300))[3]==0,'Fill escaped the logical canvas'
                    overlay.set_viewport_size({'width':1920,'height':1080});select_sizing(page,'fit');save(page)
                print('Import/defaults/modes/original bytes/editor-preview-overlay:',w,h,ext,'PASS',flush=True)

        # Dedicated square fixture for predictable resize and drag geometry.
        art=fixture(400,400,'png');page.locator('#backgroundFile').set_input_files(art)
        page.wait_for_function("()=>document.getElementById('backgroundOriginal').textContent==='Original: 400 × 400 px' && !document.getElementById('importBackground').disabled")
        select_sizing(page,'original');save(page)
        set_number(page,'backgroundWidth',800)
        assert page.locator('#backgroundHeight').input_value()=='800'
        sizing_state(page,'custom')
        set_number(page,'backgroundHeight',500)
        assert page.locator('#backgroundWidth').input_value()=='500'
        page.locator('.background-lock').click();set_number(page,'backgroundWidth',700)
        assert page.locator('#backgroundHeight').input_value()=='500'
        set_number(page,'backgroundX',-60);set_number(page,'backgroundY',125)
        close_rect(rect(page),{'x':-60,'y':125,'width':700,'height':500})
        page.locator('#centerBackground').click();sizing_state(page,'custom');close_rect(rect(page),{'x':610,'y':290,'width':700,'height':500})
        page.locator('#fitBackground').click();assert page.locator('#backgroundLock').is_checked();sizing_state(page,'fit')
        close_rect(rect(page),expected('fit',400,400))
        # Polling and navigation must retain unfinished numeric edits.
        page.locator('#backgroundWidth').fill('');navigate(page,'control');page.wait_for_timeout(650);navigate(page,'editor')
        assert page.locator('#backgroundWidth').input_value()==''
        previous=request('/api/state')['layout'];page.locator('#saveLayout').click()
        assert request('/api/state')['layout']==previous
        page.once('dialog',lambda d:d.accept());page.locator('#discardLayout').click()
        close_rect(rect(page),previous['background_transform'])
        select_sizing(page,'original');page.locator('#selectBackground').click()
        assert page.locator('.background-resize-handle:visible').count()==4
        assert page.locator('.background-resize-handle').first.bounding_box()['width']==56
        page.locator('.background-drag-surface').scroll_into_view_if_needed()
        before=rect(page);surface=page.locator('.background-drag-surface').bounding_box()
        scale=page.locator('#editorStage').bounding_box()['width']/1920
        page.mouse.move(surface['x']+surface['width']/2,surface['y']+surface['height']/2);page.mouse.down();page.mouse.move(surface['x']+surface['width']/2+45,surface['y']+surface['height']/2+30,steps=5);page.mouse.up()
        sizing_state(page,'custom');after=rect(page);assert abs(after['x']-before['x']-45/scale)<.1;assert abs(after['y']-before['y']-30/scale)<.1
        before=after;handle=page.locator('[data-corner="se"]').bounding_box()
        page.mouse.move(handle['x']+28,handle['y']+28);page.mouse.down();page.mouse.move(handle['x']+68,handle['y']+48,steps=5);page.mouse.up()
        after=rect(page);assert abs(after['width']/after['height']-1)<.0001;assert after['width']>before['width']
        close_rect({'x':after['x'],'y':after['y'],'width':before['width'],'height':before['height']},before)
        page.locator('.background-lock').click();page.locator('[data-corner="se"]').scroll_into_view_if_needed();handle=page.locator('[data-corner="se"]').bounding_box()
        page.mouse.move(handle['x']+28,handle['y']+28);page.mouse.down();page.mouse.move(handle['x']+68,handle['y']+28,steps=5);page.mouse.up()
        assert rect(page)['width']>rect(page)['height']+20
        save(page);assert request('/api/state')['layout']['elements']==originals,'background gesture moved scoreboard elements'
        # Every axis has usable one-pixel controls; keyboard selection/resize
        # stays isolated from the scoreboard and requires explicit selection.
        for id,key in [('backgroundWidth','width'),('backgroundHeight','height'),('backgroundX','x'),('backgroundY','y')]:
            before=rect(page)[key]
            page.locator(f'[data-background-step="{id}:1"]').click()
            assert abs(rect(page)[key]-before-1)<.002
            page.locator(f'[data-background-step="{id}:-1"]').click()
            assert abs(rect(page)[key]-before)<.002
        page.locator('.background-drag-surface').focus();before=rect(page)
        page.keyboard.press('Shift+ArrowRight');assert abs(rect(page)['x']-before['x']-10)<.01
        page.locator('[data-corner="se"]').focus();before=rect(page)
        page.keyboard.press('ArrowRight');assert abs(rect(page)['width']-before['width']-1)<.01
        page.keyboard.press('Escape');assert page.locator('.background-resize-handle:visible').count()==0
        save(page)
        saved=request('/api/state')['layout']
        page.once('dialog',lambda d:d.accept());page.locator('#removeBackground').click()
        assert request('/api/state')['layout']==saved
        assert page.locator('#editorStage .stage-bg').is_hidden()
        assert page.locator('[data-background-preset]:disabled').count()==4
        assert page.locator('[data-background-preset][aria-pressed="true"]').count()==0
        assert page.locator('#backgroundSizingStatus').is_hidden()
        page.once('dialog',lambda d:d.accept());page.locator('#discardLayout').click()
        close_rect(rect(page),saved['background_transform'])
        page.locator('#backgroundFile').set_input_files(fixture(400,800,'jpg'))
        page.wait_for_function("()=>document.getElementById('backgroundOriginal').textContent==='Original: 400 × 800 px' && !document.getElementById('importBackground').disabled")
        page.once('dialog',lambda d:d.accept());page.locator('#discardLayout').click()
        close_rect(rect(page),saved['background_transform'])
        assert request('/api/state')['layout']==saved
        page.locator('#profileName').fill('Background placement');page.locator('#saveProfile').click()
        page.wait_for_function("()=>document.getElementById('profileSelect').value==='Background placement'")
        stored=request('/api/state')['layout']['background_transform']
        page.locator('#fitBackground').click();save(page);choose(page,'profileSelect','Background placement');page.locator('#loadProfile').click()
        page.wait_for_function('(x)=>parseFloat(document.getElementById("backgroundX").value)===Math.round(x*1000)/1000',arg=stored['x'])
        close_rect(rect(page),stored);sizing_state(page,'custom')
        # New edits while a layout PUT is in flight survive its response.
        set_number(page,'backgroundWidth',650)
        def slow_save(route):
            if route.request.method=='PUT':time.sleep(.3)
            route.continue_()
        page.route('**/api/layout',slow_save)
        page.evaluate('''()=>{document.getElementById('saveLayout').click();setTimeout(()=>{const e=document.getElementById('backgroundWidth');e.value='750';e.dispatchEvent(new Event('input',{bubbles:true}))},50)}''')
        page.wait_for_function("()=>!document.getElementById('saveLayout').disabled && document.getElementById('backgroundWidth').value==='750'")
        assert page.locator('#unsavedBadge').is_visible()
        assert request('/api/state')['layout']['background_transform']['width']==650
        page.unroute('**/api/layout',slow_save);save(page)
        # Existing legacy layouts remain stretched until explicitly edited.
        legacy=request('/api/state')['layout'];legacy.pop('background_transform')
        request('/api/layout','PUT',legacy);page.reload();wait_state(page);navigate(page,'editor')
        page.wait_for_function("()=>document.querySelector('[data-background-preset=stretch]').getAttribute('aria-pressed')==='true'");sizing_state(page,'stretch')
        close_rect(rect(page),{'x':0,'y':0,'width':1920,'height':1080})
        assert 'background_transform' not in request('/api/state')['layout']
        page.locator('#saveLayout').click();page.wait_for_timeout(350)
        assert 'background_transform' not in request('/api/state')['layout']
        set_number(page,'backgroundWidth',900);assert page.locator('#backgroundHeight').input_value()=='900'
        save(page)
        # Always-visible sizing actions retain readable text and full targets.
        final=request('/api/state')['layout']['background_transform']
        for width in [375,500,1000,1440,1920]:
            page.set_viewport_size({'width':width,'height':1080});page.wait_for_timeout(100)
            no_overflow(page);close_rect(rect(page),final);sizing_state(page,'custom')
            capture_custom_status(page,str(width))
            assert request('/api/state')['layout']['background_transform']==final
            for id in ['backgroundWidth','backgroundHeight','backgroundX','backgroundY']:assert page.locator('#'+id).bounding_box()['height']==64
            buttons=page.locator('[data-background-preset]')
            boxes=[b.bounding_box() for b in buttons.all()]
            for b in buttons.all():
                assert b.is_visible() and b.bounding_box()['height']>=124
                assert b.locator('strong').evaluate('e=>parseFloat(getComputedStyle(e).fontSize)')>=20
                assert b.locator('span').evaluate('e=>parseFloat(getComputedStyle(e).fontSize)')>=16
            if width>650:
                assert abs(boxes[0]['y']-boxes[1]['y'])<1 and abs(boxes[2]['y']-boxes[3]['y'])<1
                assert boxes[2]['y']>=boxes[0]['y']+boxes[0]['height']+15
                assert max(b['height'] for b in boxes)-min(b['height'] for b in boxes)<1
            else:
                for a,b in zip(boxes,boxes[1:]):assert b['y']>=a['y']+a['height']+15
            assert page.locator('.background-lock').bounding_box()['y']>=boxes[-1]['y']+boxes[-1]['height']
            buttons.first.focus()
            for mode in ('fit','fill','original','stretch'):
                assert page.evaluate('document.activeElement.dataset.backgroundPreset')==mode
                page.keyboard.press('Space');sizing_state(page,mode)
                assert page.locator('#touchChoiceDialog').is_hidden()
                page.keyboard.press('Tab')
            page.once('dialog',lambda d:d.accept());page.locator('#discardLayout').click();sizing_state(page,'custom')
            # Includes the optional OCR final-minute precision and style choices.
            assert page.locator('select').count()==21
            assert page.evaluate('()=>{const ids=[...document.querySelectorAll("[id]")].map(e=>e.id);return new Set(ids).size===ids.length}')
            left=page.locator('.editor-card').bounding_box();right=page.locator('.inspector').bounding_box();profiles=page.locator('.layout-profiles').bounding_box()
            if width>=1440:
                assert abs(left['y']-right['y'])<1 and abs(left['y']+left['height']-right['y']-right['height'])<1
            assert profiles['y']>max(left['y']+left['height'],right['y']+right['height'])
            page.screenshot(path=str(root/f'.test/background-editor-{width}px.png'),full_page=True)
        # Real browser touch events move the selected graphic, not the score.
        touch=browser.new_page(viewport={'width':1000,'height':900},has_touch=True);touch.goto(base);wait_state(touch);navigate(touch,'editor')
        for mode in ('fill','original','stretch','fit'):
            touch.locator(f'[data-background-preset="{mode}"]').tap();sizing_state(touch,mode)
        touch.once('dialog',lambda d:d.accept());touch.locator('#discardLayout').click();sizing_state(touch,'custom')
        touch.locator('#selectBackground').tap();surface=touch.locator('.background-drag-surface');surface.scroll_into_view_if_needed();b=surface.bounding_box()
        x=b['x']+b['width']/2;y=b['y']+b['height']/2;before=rect(touch);scale=touch.locator('#editorStage').bounding_box()['width']/1920
        cdp=touch.context.new_cdp_session(touch);cdp.send('Input.dispatchTouchEvent',{'type':'touchStart','touchPoints':[{'x':x,'y':y}]})
        for i in range(1,6):cdp.send('Input.dispatchTouchEvent',{'type':'touchMove','touchPoints':[{'x':x+10*i,'y':y+4*i}]});touch.wait_for_timeout(25)
        cdp.send('Input.dispatchTouchEvent',{'type':'touchEnd','touchPoints':[]})
        assert abs(rect(touch)['x']-before['x']-50/scale)<.3
        assert request('/api/state')['layout']['elements']==originals
        touch.wait_for_timeout(300)
        image_box=touch.locator('#editorStage .stage-bg').bounding_box()
        border_box=touch.locator('.background-selection-border').bounding_box()
        print('Selected graphic bounds:',image_box,'selection:',border_box,flush=True)
        for key in ['x','y','width','height']:assert abs(image_box[key]-border_box[key])<2,(key,image_box,border_box)
        touch.screenshot(path=str(root/'.test/background-touch-selection.png'),full_page=True);touch.close()
        for zoom in [2,4]:
            with tempfile.TemporaryDirectory(dir=root/'.test') as zoom_folder:
                profile=Path(zoom_folder)/'Default';profile.mkdir()
                (profile/'Preferences').write_text(json.dumps({'partition':{'default_zoom_level':{'x':math.log(zoom)/math.log(1.2)}}}),encoding='utf-8')
                context=p.chromium.launch_persistent_context(zoom_folder,headless=True,executable_path=executable,viewport={'width':1920,'height':1080})
                zoom_page=context.pages[0];zoom_page.goto(base);wait_state(zoom_page);navigate(zoom_page,'editor')
                assert zoom_page.evaluate('innerWidth')==1920/zoom
                no_overflow(zoom_page);close_rect(rect(zoom_page),final)
                for mode in ('fill','original','stretch','fit'):
                    select_sizing(zoom_page,mode);no_overflow(zoom_page)
                zoom_page.once('dialog',lambda d:d.accept());zoom_page.locator('#discardLayout').click();sizing_state(zoom_page,'custom')
                capture_custom_status(zoom_page,f'zoom-{zoom*100}')
                zoom_page.evaluate('scrollTo(0,0)');zoom_page.screenshot(path=str(root/f'.test/background-zoom-{zoom*100}.png'),full_page=True)
                assert request('/api/state')['layout']['background_transform']==final
                context.close()
        # Restart reads the exact saved transform and keeps clocks Ready.
        final=request('/api/state')['layout']['background_transform'];proc.terminate();proc.wait(timeout=5);proc=start()
        restored=request('/api/state');assert restored['layout']['background_transform']==final
        assert restored['main']['state']=='ready' and restored['shot']['state']=='ready'
        assert not errors,errors
        print('Background controls, mouse/touch gestures, clipping/alpha, drafts, Save/Discard, presets, legacy, restart, all five widths: PASS',flush=True)
    finally:
        browser.close();proc.terminate();proc.wait(timeout=5);log.close()

"""Smallest phone: counters above their keys, every place of the world tour loads, version in the menu."""
import os
from playwright.sync_api import sync_playwright
from helpers.daily_reward import collect_daily

with sync_playwright() as pw:
    browser = pw.chromium.launch(executable_path=os.getenv('KING_RICO_CHROMIUM','/usr/bin/chromium'),args=['--no-sandbox'])
    page = browser.new_page(viewport={'width':320,'height':568})
    errors=[]
    page.on('pageerror',lambda e: errors.append(str(e)))
    page.goto(os.getenv('KING_RICO_TEST_URL','http://127.0.0.1:4178')+'/circus?demo=off')
    page.wait_for_function('!!window.__fc?._parkHook')
    collect_daily(page)
    page.wait_for_function('!__fc.cloudBusy()&&!__fc.state.balPending')
    page.wait_for_timeout(900)
    assert not page.evaluate('performance.getEntriesByType("resource").some(r=>r.name.includes("/runtime/babel.js"))')
    page.wait_for_function('!__fc.state.balPending && !__fc.cloudBusy()')
    page.screenshot(path='work/review-small.png')
    for kind,step in [('shield','minus'),('wheel','plus')]:
        counter=page.locator('.park-key-count-'+kind).bounding_box()
        key=page.locator('.park-bet-'+step).bounding_box()
        assert counter['y']+counter['height']<key['y']+1
        assert abs(counter['x']+counter['width']/2-key['x']-key['width']/2)<12
    assert page.locator('.kr-hud-ad').is_visible()
    # Volta ao mundo: o nível 1 é o circo, e cada lugar do seletor entra na tela com a sua imagem.
    scene=page.locator('.park-circus-scene')
    assert scene.get_attribute('data-place') in (None,'circus')
    for name,place in [('Egito','egypt'),('Paris','paris'),('Nova York','new-york'),('Monte Fuji','fuji'),('Muralha','great-wall'),
                       ('Taj Mahal','taj-mahal'),('Londres','london'),('Moscou','moscow'),('Circo Real','circus')]:
        page.evaluate('KingRicoPreviewPicker()')
        page.get_by_role('button',name=name,exact=True).click()
        page.wait_for_function('p=>document.querySelector(".park-circus-scene").dataset.place===p',arg=place)
        art=scene.locator('.park-circus-ambient').evaluate('e=>getComputedStyle(e,"::before").backgroundImage')
        assert 'royal-'+place in art,art
        # O movimento do lugar, e só o do lugar que está na tela.
        page.wait_for_function('p=>{const l=[...document.querySelectorAll(".kr-life")];return l.length===1&&l[0].dataset.life===p}',arg=place)
        moving=page.locator('.kr-life').evaluate('e=>e.getAnimations({subtree:true}).filter(a=>a.playState==="running").length')
        assert moving or (place=='new-york' and page.locator('.kr-life canvas').count()==1),place
        if place in ('circus','egypt','paris','london','moscow'):
            # Uma peça discreta se mexe no alto à esquerda, embaixo do saldo (dono, 24/12).
            assert page.evaluate('''()=>{const s=document.querySelector('.park-circus-ambient').getBoundingClientRect();return document.querySelector('.kr-life').getAnimations({subtree:true}).some(a=>{const r=a.effect.target.getBoundingClientRect(),x=(r.x+r.width/2-s.x)/s.width,y=(r.y+r.height/2-s.y)/s.height;return r.width&&x>.05&&x<.27&&y>.1&&y<.19;});}'''),place
        if place=='fuji':
            # Janelas e lanternas apagam e acendem uma de cada vez (dono, 24/12), nunca todas acesas.
            changes=page.evaluate('''()=>new Promise(done=>{const root=document.querySelector('.kr-life'),log=[];new MutationObserver(r=>{log.push(r.length);if(log.length===2)done(log);}).observe(root,{subtree:true,attributes:true,attributeFilter:['style']});setTimeout(()=>done(log),14000);})''')
            assert changes==[1,1],changes
            lit=page.locator('.kr-life').evaluate('e=>[...e.querySelectorAll("i")].filter(i=>i.style.transition).map(i=>i.style.opacity!=="0")')
            assert True in lit and False in lit
    page.locator('.kr-menu-button').first.click()
    version=page.locator('.kr-preview-version').inner_text()
    assert version.startswith('V-') and version[2:].isdigit()
    page.get_by_label('Fechar menu').click()
    page.evaluate('KingRicoPreviewPicker()')
    # Ninguém passa mais no fundo (dono, 23/12): nem na tela, nem no seletor.
    assert page.locator('[data-cameo-test],.park-aaa-cameo-canvas').count()==0
    # Quem pede menos movimento no celular vê a mesma cena, parada.
    page.emulate_media(reduced_motion='reduce')
    page.get_by_role('button',name='Moscou',exact=True).click()
    page.wait_for_function('document.querySelector(".kr-life:last-child")?.dataset.life==="moscow"')
    assert page.locator('.kr-life:last-child').evaluate('e=>e.getAnimations({subtree:true}).every(a=>a.playState==="paused")')
    assert not errors,errors
    browser.close()

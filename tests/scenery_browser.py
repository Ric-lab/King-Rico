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
    # O botão de fundo (dono, 25/12) fica colado na engrenagem e não encosta no saldo, nem no maior deles.
    beside='''()=>{const r=s=>document.querySelector(s).getBoundingClientRect(),v=document.querySelector('.kr-hud-balance [data-kr-wallet-value]'),old=v.textContent;
      const b=r('.kr-place-button'),m=r('.kr-menu-button');v.textContent='100.000.000,65';const w=r('.kr-hud-balance');v.textContent=old;
      return b.width>43.9&&b.height>43.9&&Math.abs(b.y-m.y)<1&&b.right<=m.x+.1&&m.x-b.right<8&&b.x>w.right}'''
    for width in (360,390,320):
        page.set_viewport_size({'width':width,'height':568 if width==320 else 740})
        page.wait_for_function(beside,timeout=5000)
    chosen='localStorage.getItem("kingRico.fundo.v1")'
    def pick(name):
        page.get_by_label('Escolher o fundo').first.click()
        panel=page.locator('dialog.kr-places')
        assert panel.locator('img').count()==9 and panel.locator('[aria-pressed=true]').count()==1
        page.wait_for_function('[...document.querySelectorAll(".kr-places img")].every(i=>i.complete&&i.naturalWidth)')
        box=panel.bounding_box();size=page.viewport_size
        assert box['x']>=0 and box['y']>=0 and box['x']+box['width']<=size['width'] and box['y']+box['height']<=size['height'],box
        panel.get_by_role('button',name=name,exact=True).click()
        panel.wait_for(state='detached')
    # Volta ao mundo: o nível 1 é o circo, e cada lugar escolhido entra na tela com a sua imagem.
    scene=page.locator('.park-circus-scene')
    assert scene.get_attribute('data-place') in (None,'circus')
    for name,place in [('Egito','egypt'),('Paris','paris'),('Nova York','new-york'),('Monte Fuji','fuji'),('Muralha','great-wall'),
                       ('Taj Mahal','taj-mahal'),('Londres','london'),('Moscou','moscow'),('Circo Real','circus')]:
        pick(name)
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
    # O lugar do próprio nível volta a seguir a viagem; outro qualquer fica guardado, mesmo depois de fechar o jogo.
    assert page.evaluate(chosen) is None
    pick('Londres')
    assert page.evaluate(chosen)=='london'
    page.get_by_label('Escolher o fundo').first.click()
    assert page.locator('.kr-places [aria-pressed=true]').get_attribute('aria-label')=='Londres'
    page.keyboard.press('Escape')
    page.locator('dialog.kr-places').wait_for(state='detached')
    page.reload()
    page.wait_for_function('document.querySelector(".park-circus-scene")?.dataset.place==="london"&&!!window.__fc?._parkHook&&!document.querySelector("#kr-boot-screen")')
    collect_daily(page)
    page.locator('.kr-menu-button').first.click()
    version=page.locator('.kr-preview-version').inner_text()
    assert version.startswith('V-') and version[2:].isdigit()
    page.get_by_label('Fechar menu').click()
    page.evaluate('KingRicoPreviewPicker()')
    # Ninguém passa mais no fundo (dono, 23/12): nem na tela, nem no seletor.
    assert page.locator('[data-cameo-test],.park-aaa-cameo-canvas').count()==0
    # Escolhas (dono, 26/12) troca o fundo pela mesma escolha do botão da engrenagem.
    places=page.locator('#kr-preview-picker .fundo')
    assert places.count()==9 and page.locator('#kr-preview-picker .fundo[aria-pressed=true]').get_attribute('aria-label')=='Londres'
    page.locator('#kr-preview-picker').get_by_role('button',name='Paris',exact=True).click()
    page.wait_for_function('document.querySelector(".park-circus-scene").dataset.place==="paris"&&!document.querySelector("#kr-preview-picker")')
    assert page.evaluate(chosen)=='paris'
    # Quem pede menos movimento no celular vê a mesma cena, parada.
    page.emulate_media(reduced_motion='reduce')
    pick('Moscou')
    page.wait_for_function('document.querySelector(".kr-life:last-child")?.dataset.life==="moscow"')
    assert page.locator('.kr-life:last-child').evaluate('e=>e.getAnimations({subtree:true}).every(a=>a.playState==="paused")')
    assert not errors,errors
    browser.close()

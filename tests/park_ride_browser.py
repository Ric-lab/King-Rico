"""Preview-only attraction and interruptible scenery."""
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
        assert counter['y']+counter['height']<key['y']
        assert abs(counter['x']+counter['width']/2-key['x']-key['width']/2)<2
    snapshot='[KingRicoCloud.player.balance,__fc.state.grid,document.querySelector(".park-spin-label").textContent]'
    saved=page.evaluate(snapshot)
    for area in ('factory','park','slot'):
        tab=page.locator('[data-area='+area+']')
        tab.click()
        assert tab.get_attribute('aria-current')=='page'
    assert page.evaluate(snapshot)==saved
    for kind in ('tony','ray','tucker'):
        page.evaluate('KingRicoPreviewPicker()')
        page.locator(f'[data-cameo-test={kind}]').click()
        page.wait_for_selector(f'canvas[data-cameo={kind}]',state='attached',timeout=3000)
        page.emulate_media(reduced_motion='reduce')
        page.wait_for_selector('canvas[data-cameo]',state='detached',timeout=3000)
        page.emulate_media(reduced_motion='no-preference')
        page.wait_for_timeout(120)
    page.evaluate('KingRicoPreviewPicker()')
    page.get_by_text('Abrir parque',exact=False).click()
    before=page.evaluate('KingRicoCloud.player.balance')
    page.get_by_text('Comprar por',exact=False).click()
    page.get_by_text('A roda-gigante é sua!',exact=True).wait_for(timeout=4000)
    assert page.evaluate('KingRicoCloud.player.balance')==before-1000
    page.screenshot(path='work/review-ride.png')
    page.get_by_text('Voltar',exact=True).last.click()
    assert not errors,errors
    browser.close()

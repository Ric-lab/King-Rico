"""Preview actor, independent socket, cache and skin replacement."""
import os
from pathlib import Path
from playwright.sync_api import sync_playwright
from helpers.daily_reward import collect_daily

with sync_playwright() as pw:
    browser = pw.chromium.launch(executable_path=os.getenv('KING_RICO_CHROMIUM','/usr/bin/chromium'),args=['--no-sandbox'])
    page = browser.new_page(viewport={'width':390,'height':844})
    page.set_default_timeout(90000)
    errors = []
    page.on('pageerror', lambda e: errors.append(str(e)))
    page.goto(os.getenv('KING_RICO_TEST_URL','http://127.0.0.1:4178')+'/Preview/?demo=off')
    collect_daily(page)
    page.wait_for_function('window.__fc?._parkHook && !__fc.state.introLit && window.KingRico?.rig')
    page.evaluate("KingRico.play('idle')")
    page.wait_for_function("document.querySelector('[data-rig-pose=master]')?.style.opacity==='1'")
    page.wait_for_function("!__fc.state.balPending && !document.querySelector('.kr-wallet-coin')")
    page.wait_for_timeout(1800)
    Path('work').mkdir(exist_ok=True)
    page.screenshot(path='work/king-socket.png')
    page.evaluate("""async()=>{
      const rig=KingRico.rig, canvas=document.querySelector('[data-rig-pose=master]');
      const shot=()=>canvas.toDataURL(), start=shot();
      const check=(ok,msg)=>{if(!ok)throw Error(msg)};
      rig.pose({arm:3,wrist:-2,scepter:7});
      check(start!==shot(),'joint did not move');
      rig.reset();check(start===shot(),'reset drift');
      const keys=[];
      rig.setSkin({body(){keys.push('body')},arm(){keys.push('arm')},fingers(){keys.push('fingers')}});
      check(keys.slice(0,3).join()==='body,arm,fingers','skin order');
      rig.setSkin();check(start===shot(),'skin reset');
      await rig.equip(null);check(start!==shot(),'socket still equipped');
      await rig.equip({src:performance.getEntriesByType('resource').find(r=>r.name.endsWith('scepter-swap-emerald-v1.webp')).name,grip:[.245,.772],size:168,angle:-43});
      check(start===shot(),'accessory drift');
    }""")
    assert not errors, errors
    browser.close()
    print('King socket OK')

"""Visible third-reel cues on the public preview route, including the desktop frame."""
import os
from playwright.sync_api import sync_playwright
from helpers.daily_reward import collect_daily

base = os.environ.get('KING_RICO_TEST_URL', 'http://127.0.0.1:4178').rstrip('/')
with sync_playwright() as pw:
    browser = pw.chromium.launch(executable_path=os.environ.get('KING_RICO_CHROMIUM', '/usr/bin/chromium'),
                                 args=['--no-sandbox', '--enable-unsafe-swiftshader'])
    for desktop in (False, True):
        for mode, mark in [('tony', '✕'), ('bigwin', '✦')]:
            page = browser.new_page(viewport={'width':1366,'height':768} if desktop else {'width':390,'height':844},
                                    is_mobile=not desktop,has_touch=not desktop,
                                    reduced_motion='no-preference' if desktop else 'reduce')
            page.goto(base+'/Preview/?demo='+mode)
            frame = page.locator('iframe').element_handle().content_frame() if desktop else page.main_frame
            collect_daily(frame)
            frame.wait_for_function('window.__fc?._parkHook && !__fc.state.introLit')
            frame.locator('[data-spin-btn]').first.click()
            frame.wait_for_function('''mark=>{
              const el=document.querySelector('.park-antic-fx canvas');
              if(!el)return false;
              const pixels=el.getContext('2d').getImageData(0,0,el.width,el.height).data;
              let count=0;
              for(let i=0;i<pixels.length;i+=4){
                if(pixels[i+3]>140 && pixels[i]>180 && (mark==='✕'?pixels[i+1]<100:pixels[i+1]>130))count++;
              }
              return count>100
            }''',arg=mark,timeout=10000)
            cue = frame.locator('.park-antic-fx')
            a,b = frame.evaluate("""()=>['.park-antic-fx','.park-reel-frame'].map(s=>document.querySelector(s).getBoundingClientRect().toJSON())""")
            assert abs(a['height']-b['height'])<1 and abs(a['y']-b['y'])<1,(a,b)
            assert abs(a['width']-b['width']/3)<4 and abs(a['x']+a['width']-b['x']-b['width'])<4,(a,b)
            cue.wait_for(state='detached',timeout=6000)
            print(desktop,mark,'OK',flush=True)
            page.close()
    browser.close()

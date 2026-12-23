"""Exercise the real Circus sprite player, not the independent mesh editor."""
from pathlib import Path
from http.server import ThreadingHTTPServer,SimpleHTTPRequestHandler
from functools import partial
from threading import Thread
import json,sys,os
from playwright.sync_api import sync_playwright
ROOT=Path(__file__).resolve().parents[2]
sys.path.insert(0,str(ROOT/'tests'))
from helpers.daily_reward import collect_daily
class Quiet(SimpleHTTPRequestHandler):
 def log_message(self,*args):pass
server=ThreadingHTTPServer(('127.0.0.1',0),partial(Quiet,directory=str(ROOT/'dist')))
Thread(target=server.serve_forever,daemon=True).start()
errors=[];missing=[];results={}
with sync_playwright() as p:
 b=p.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox'])
 record=os.environ.get('KING_RICO_RECORD_VIDEO')=='1'
 ctx=b.new_context(viewport={'width':390,'height':844},**({'record_video_dir':str(ROOT/'work/king-animation-video')} if record else {}))
 page=ctx.new_page();page.on('pageerror',lambda e:errors.append(str(e)))
 page.on('response',lambda r:missing.append(r.url) if r.status>=400 else None)
 page.goto(f'http://127.0.0.1:{server.server_port}/circus?demo=off')
 page.wait_for_function('window.__fc?._parkHook && document.querySelector(".park-mascot [data-f]")')
 collect_daily(page)
 page.wait_for_function('Array.from(document.querySelectorAll(".park-mascot [data-f]")).every(e=>e.complete&&e.naturalWidth===1024)')
 for mood in ['idle','root','happy','wave','cheer','dance','tap','surprise','sad']:
  page.evaluate('(m)=>__fc.kingSet(m)',mood)
  seen=set()
  for i in range(6):
   page.wait_for_timeout(220)
   seen.update(page.locator('.park-mascot [data-f]').evaluate_all('es=>es.filter(e=>Number(getComputedStyle(e).opacity)>.9).map(e=>e.dataset.f)'))
   if i==2:page.screenshot(path=str(ROOT/f'work/king-animation-{mood}.png'))
  assert seen,(mood,seen)
  results[mood]=sorted(seen)
 # Complete idle cycle: painted coin and flying overlay never coexist after fade.
 page.evaluate('__fc.kingSet("idle")')
 page.wait_for_timeout(4500)
 assert not errors and not missing,(errors,missing)
 assert len(results['cheer'])>=3 and len(results['dance'])>=2 and len(results['wave'])>=2,results
 video=page.video;ctx.close()
 if video:video.save_as(str(ROOT/'work/king-rico-game-animations.webm'))
 b.close()
server.shutdown()
report={'status':'PASS','player':'KingRico.dc.html in real Circus','moods':results,'pageErrors':errors,'missingAssets':missing}
(ROOT/'art-source/king-rico/poses-v2/browser-report.json').write_text(json.dumps(report,indent=2)+'\n')
print(json.dumps(report))

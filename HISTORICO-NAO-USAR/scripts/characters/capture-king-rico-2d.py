"""Capture the approved 2D demo as 36 PNG frames under work/.
Run package-king-rico-2d.py and local HTTP server :4182 first.
Encode with the ffmpeg command documented in rig2d/README.md.
"""
from pathlib import Path
from playwright.sync_api import sync_playwright
root=Path(__file__).resolve().parents[2];frames=root/'work/king-rico-2d-motion';frames.mkdir(exist_ok=True)
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from functools import partial
from threading import Thread
class QuietHandler(SimpleHTTPRequestHandler):
 def log_message(self,*args): pass
server=ThreadingHTTPServer(('127.0.0.1',0),partial(QuietHandler,directory=str(root)))
Thread(target=server.serve_forever,daemon=True).start()
url=f'http://127.0.0.1:{server.server_port}/work/king-rico-2d-demo.html'
with sync_playwright() as p:
 b=p.chromium.launch(executable_path='/usr/bin/chromium',headless=True,args=['--no-sandbox','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader'])
 page=b.new_page(viewport={'width':680,'height':920},device_scale_factor=1)
 page.goto(url,wait_until='networkidle');page.wait_for_function('window.kingRig && kingRig.loaded');page.evaluate('kingRig.stop();kingRig.setMode("jump")')
 for i in range(36):
  page.evaluate('(t)=>kingRig.draw(t)',i*1.8/36)
  page.locator('canvas').screenshot(path=str(frames/f'{i:03d}.png'))
 b.close()

server.shutdown()

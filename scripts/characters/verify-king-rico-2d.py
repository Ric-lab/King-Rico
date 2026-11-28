import json
from pathlib import Path
from playwright.sync_api import sync_playwright
root=Path(__file__).resolve().parents[2]
from http.server import ThreadingHTTPServer, SimpleHTTPRequestHandler
from functools import partial
from threading import Thread
class QuietHandler(SimpleHTTPRequestHandler):
 def log_message(self,*args): pass
server=ThreadingHTTPServer(('127.0.0.1',0),partial(QuietHandler,directory=str(root)))
Thread(target=server.serve_forever,daemon=True).start()
url=f'http://127.0.0.1:{server.server_port}/work/king-rico-2d-demo.html'
with sync_playwright() as p:
 browser=p.chromium.launch(executable_path='/usr/bin/chromium',headless=True,args=['--no-sandbox','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader'])
 page=browser.new_page(viewport={'width':1080,'height':960},device_scale_factor=1)
 errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
 page.goto(url,wait_until='networkidle');page.wait_for_function('window.kingRig && window.kingRig.loaded')
 page.evaluate('kingRig.stop(); kingRig.setMode("still")')
 page.screenshot(path=str(root/'work/king-rico-rig2d-desktop.png'))
 result=page.evaluate('''() => {
  const r=kingRig;r.padding=0;r.setMode('still');r.draw(0);
  const actual=r.pixelData(),c=document.createElement('canvas');c.width=r.image.naturalWidth;c.height=r.image.naturalHeight;const x=c.getContext('2d');x.drawImage(r.image,0,0);const expected=x.getImageData(0,0,c.width,c.height).data;
  let max=0,count=0,opaque=0;for(let y=0;y<c.height;y++)for(let z=0;z<c.width;z++){const a=((c.height-1-y)*c.width+z)*4,b=(y*c.width+z)*4;if(expected[b+3]===255){opaque++;for(let k=0;k<4;k++){const d=Math.abs(actual[a+k]-expected[b+k]);max=Math.max(max,d);if(d>1)count++;}}}
  r.amplitude=1;let minArea=1;for(const mode of ['idle','jump','celebrate','blink'])for(let tick=0;tick<24;tick++){r.pose(tick/12,mode);for(let i=0;i<r.indices.length;i+=3){const ia=r.indices[i]*2,ib=r.indices[i+1]*2,ic=r.indices[i+2]*2;const q=r.positions;const area=(q[ib]-q[ia])*(q[ic+1]-q[ia+1])-(q[ib+1]-q[ia+1])*(q[ic]-q[ia]);minArea=Math.min(minArea,area);}}
  r.setMode('still');r.pose(0);const restIdentity=r.positions.every((v,i)=>v===r.rest[i]);r.padding=.065;r.setMode('idle');r.draw(0);return {restIdentity,maxOpaquePixelError:max,opaqueChannelErrors:count,opaquePixels:opaque,minTriangleArea:minArea,texture:[r.image.naturalWidth,r.image.naturalHeight],webglError:r.gl.getError()};
 }''')
 assert not errors, errors
 assert result['restIdentity'], result
 assert result['opaquePixels'] > 100, result
 assert result['maxOpaquePixelError'] <= 4, result
 assert result['minTriangleArea'] > 0, result
 assert result['webglError'] == 0, result
 report={'pixelAndMesh':result,'errors':errors,'selfContainedDemoServedLocally':True}
 print(json.dumps(report))
 page.click('[data-mode="jump"]');page.wait_for_timeout(250);page.evaluate('kingRig.stop();kingRig.draw(.9)');page.screenshot(path=str(root/'work/king-rico-rig2d-jump.png'))
 page.select_option('#art','legacy');page.wait_for_function('kingRig.loaded && document.querySelector("#tag").textContent.includes("histórico")');page.evaluate('kingRig.stop();kingRig.setMode("still")');page.screenshot(path=str(root/'work/king-rico-rig2d-glossy.png'))
 page.set_viewport_size({'width':390,'height':844});page.screenshot(path=str(root/'work/king-rico-rig2d-mobile.png'))
 assert not page.evaluate('document.documentElement.scrollWidth > innerWidth')
 page.click('[data-mode="idle"]');page.click('#pause');frames=page.evaluate('kingRig.frameCount');page.wait_for_timeout(100);assert page.evaluate('kingRig.frameCount')==frames
 page.click('#pause');page.wait_for_timeout(100);assert page.evaluate('kingRig.frameCount')>frames
 report.update({'status':'PASS','mobileOverflow':False,'pauseResume':True})
 (root/'art-source/king-rico/rig2d/browser-report.json').write_text(json.dumps(report,indent=2)+'\n')
 print('Mobile layout and pause/resume: PASS')
 browser.close()

server.shutdown()

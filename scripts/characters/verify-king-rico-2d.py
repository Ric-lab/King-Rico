"""Focused tests for the standalone pose editor; no game/economy tests."""
import json,sys
from pathlib import Path
from http.server import ThreadingHTTPServer,SimpleHTTPRequestHandler
from functools import partial
from threading import Thread
from playwright.sync_api import sync_playwright
from PIL import Image
root=Path(__file__).resolve().parents[2]
built='--built' in sys.argv
class Quiet(SimpleHTTPRequestHandler):
 def log_message(self,*args):pass
 def do_GET(self):
  if built and self.path.startswith('/King-Rico/'):
   self.path=self.path[len('/King-Rico'):]
  return super().do_GET()
server=ThreadingHTTPServer(('127.0.0.1',0),partial(Quiet,directory=str(root/'dist' if built else root)));Thread(target=server.serve_forever,daemon=True).start()
route='/King-Rico/king-rico-2d/' if built else '/work/king-rico-2d-demo.html'
url=f'http://127.0.0.1:{server.server_port}'+route
report={}
with sync_playwright() as p:
 browser=p.chromium.launch(executable_path='/usr/bin/chromium',headless=True,args=['--no-sandbox','--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader'])
 context=browser.new_context(viewport={'width':1100,'height':1000},accept_downloads=True)
 page=context.new_page();errors=[];page.on('pageerror',lambda e:errors.append(str(e)))
 page.goto(url,wait_until='networkidle');page.wait_for_function('window.kingRig?.loaded && document.querySelectorAll(".handle").length===8')
 page.screenshot(path=str(root/'work/king-rico-pose-editor-desktop.png'))
 page.locator('.handle[data-part="head"]').press('ArrowRight');assert page.evaluate('kingRig.manual.head')>.1
 page.click('#undo');assert page.evaluate('kingRig.manual.head')==0
 page.click('#redo');assert page.evaluate('kingRig.manual.head')>.1
 page.click('#reset');assert page.evaluate('kingRig.manual.head')==0
 handle=page.locator('.handle[data-part="armR"]').bounding_box();x=handle['x']+handle['width']/2;y=handle['y']+handle['height']/2
 page.mouse.move(x,y);page.mouse.down();page.mouse.move(x+14,y-6,steps=6);page.mouse.up();assert abs(page.evaluate('kingRig.manual.armR'))>.01
 page.screenshot(path=str(root/'work/king-rico-pose-editor-posed.png'))
 with page.expect_download() as dl:page.click('#png')
 png=root/'work/king-rico-editor-export.png';dl.value.save_as(png)
 with Image.open(png) as im:assert im.size==(1189,1323) and im.mode=='RGBA';assert im.getchannel('A').getextrema()[0]==0;assert im.getbbox()
 with page.expect_download() as dl:page.click('#save')
 data_path=root/'work/king-rico-editor-export.json';dl.value.save_as(data_path);data=json.loads(data_path.read_text());assert data['schema']=='king-rico-pose-v1';assert len(data['pose'])==11
 page.click('#reset');page.locator('#pose-file').set_input_files(data_path);page.wait_for_function('document.querySelector("#status").textContent==="Pose importada."');assert page.evaluate('kingRig.manual.armR')==data['pose']['armR']
 before=page.evaluate('JSON.stringify(kingRig.manual)');bad={**data,'sourceSha256':'wrong'}
 page.locator('#pose-file').set_input_files({'name':'bad.json','mimeType':'application/json','buffer':json.dumps(bad).encode()});page.wait_for_function('document.querySelector("#status").textContent.includes("não pertence")');assert page.evaluate('JSON.stringify(kingRig.manual)')==before
 bad={**data,'pose':{**data['pose'],'head':9000}}
 page.locator('#pose-file').set_input_files({'name':'bad.json','mimeType':'application/json','buffer':json.dumps(bad).encode()});page.wait_for_function('document.querySelector("#status").textContent.includes("fora do limite")');assert page.evaluate('JSON.stringify(kingRig.manual)')==before
 page.click('#animate');frames=page.evaluate('kingRig.frameCount');page.wait_for_timeout(200);assert page.evaluate('kingRig.frameCount')>frames
 page.click('#animate');frames=page.evaluate('kingRig.frameCount');page.wait_for_timeout(120);assert page.evaluate('kingRig.frameCount')==frames
 page.click('#reset')
 geometry=page.evaluate('''()=>{const r=kingRig;r.setMode('still');r.pose(0);return {restIdentity:r.positions.every((v,i)=>v===r.rest[i]),valid:r.validMesh(),webglError:r.gl.getError(),texture:[r.image.naturalWidth,r.image.naturalHeight]}}''')
 assert geometry['restIdentity'] and geometry['valid'] and geometry['webglError']==0,geometry
 mobile=browser.new_context(viewport={'width':390,'height':844},is_mobile=True,has_touch=True,device_scale_factor=1)
 phone=mobile.new_page();phone.on('pageerror',lambda e:errors.append(str(e)));phone.goto(url,wait_until='networkidle');phone.wait_for_function('window.kingRig?.loaded && document.querySelectorAll(".handle").length===8');assert not phone.evaluate('document.documentElement.scrollWidth>innerWidth')
 handle=phone.locator('.handle[data-part="body"]').bounding_box();x=handle['x']+15;y=handle['y']+15;cdp=mobile.new_cdp_session(phone)
 cdp.send('Input.dispatchTouchEvent',{'type':'touchStart','touchPoints':[{'x':x,'y':y}]})
 for i in range(1,6):cdp.send('Input.dispatchTouchEvent',{'type':'touchMove','touchPoints':[{'x':x+i*2,'y':y-i}]})
 cdp.send('Input.dispatchTouchEvent',{'type':'touchEnd','touchPoints':[]});assert phone.evaluate('Math.abs(kingRig.manual.x)+Math.abs(kingRig.manual.y)')>.005
 phone.screenshot(path=str(root/'work/king-rico-pose-editor-mobile.png'),full_page=True)
 assert not errors,errors
 report={'status':'PASS','geometry':geometry,'keyboardControl':True,'pointerDrag':True,'touchDrag':True,'undoRedoReset':True,'pngExport':True,'poseDownloadImport':True,'wrongSourceRejected':True,'outOfRangeRejected':True,'animationPause':True,'mobileOverflow':False,'pageErrors':errors,'selfContainedHTML':True,'builtPagesRoute':built}
 browser.close()
server.shutdown()
(root/'art-source/king-rico/rig2d/browser-report.json').write_text(json.dumps(report,indent=2)+'\n')
print(json.dumps(report))

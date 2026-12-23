"""Real pointer/touch, persistence and source-safe exports in the face editor."""
from pathlib import Path
from http.server import ThreadingHTTPServer,SimpleHTTPRequestHandler
from functools import partial
from threading import Thread
import json,sys
from playwright.sync_api import sync_playwright
from PIL import Image
ROOT=Path(__file__).resolve().parents[2]
built='--built' in sys.argv
class Quiet(SimpleHTTPRequestHandler):
 def log_message(self,*args):pass
server=ThreadingHTTPServer(('127.0.0.1',0),partial(Quiet,directory=str(ROOT/'dist' if built else ROOT)))
Thread(target=server.serve_forever,daemon=True).start()
url=f'http://127.0.0.1:{server.server_port}'+('/king-rico-2d/rosto/' if built else '/work/king-rico-face.html')
errors=[]
with sync_playwright() as p:
 b=p.chromium.launch(executable_path='/usr/bin/chromium',args=['--no-sandbox'])
 ctx=b.new_context(viewport={'width':1150,'height':1000},accept_downloads=True)
 page=ctx.new_page();page.on('pageerror',lambda e:errors.append(str(e)));page.goto(url);page.wait_for_function('window.faceEditor?.ready')
 # Zero adjustment really is the original image, not a repainted surrogate.
 original=page.evaluate('''()=>{const a=document.createElement('canvas'),b=document.createElement('canvas');a.width=b.width=1189;a.height=b.height=1323;faceEditor.render(a.getContext('2d'));b.getContext('2d').drawImage(faceEditor.source,0,0);const x=a.getContext('2d').getImageData(0,0,1189,1323).data,y=b.getContext('2d').getImageData(0,0,1189,1323).data;return x.every((v,i)=>v===y[i]);}''')
 assert original
 h=page.locator('.handle[data-part="pair"]').bounding_box();x=h['x']+h['width']/2;y=h['y']+h['height']/2
 page.mouse.move(x,y);page.mouse.down();page.mouse.move(x+20,y-12,steps=6);page.mouse.up()
 moved=page.evaluate('faceEditor.state');assert moved['left']['x']>0 and moved['left']['y']<0 and moved['left']==moved['right']
 page.click('#undo');assert page.evaluate('faceEditor.state.left.x')==0
 page.click('[data-select="mouth"]');page.locator('#y').fill('');page.locator('#y').press_sequentially('-12');assert page.evaluate('faceEditor.state.mouth.y')==-12
 page.click('#reset')
 page.locator('.handle[data-part="mouth"]').press('ArrowDown');assert page.evaluate('faceEditor.state.mouth.y')==1
 page.check('#separate');assert page.locator('.handle').count()==3
 page.locator('.handle[data-part="right"]').press('ArrowRight');assert page.evaluate('faceEditor.state.right.x')==1 and page.evaluate('faceEditor.state.left.x')==0
 page.click('[data-select="pair"]');page.locator('#gap').fill('20');page.locator('#gap').dispatch_event('input');assert page.evaluate('faceEditor.state.gap')==20
 # Save and reload then round-trip the downloaded version.
 with page.expect_download() as dl:page.click('#save')
 file=ROOT/'work/king-rico-face-adjustment.json';dl.value.save_as(file)
 saved=page.evaluate('JSON.stringify(faceEditor.state)');page.reload();page.wait_for_function('window.faceEditor?.ready');assert page.evaluate('JSON.stringify(faceEditor.state)')==saved
 page.click('#reset');page.locator('#file').set_input_files(file);page.wait_for_function('document.querySelector("#status").textContent==="Ajuste importado."');assert page.evaluate('JSON.stringify(faceEditor.state)')==saved
 with page.expect_download() as dl:page.click('#png')
 png=ROOT/'work/king-rico-face-export.png';dl.value.save_as(png)
 with Image.open(png) as im:assert im.size==(1189,1323) and im.mode=='RGBA' and im.getchannel('A').getextrema()[0]==0
 bad=json.loads(file.read_text());bad['sourceSha256']='other';(ROOT/'work/king-face-bad.json').write_text(json.dumps(bad));page.locator('#file').set_input_files(ROOT/'work/king-face-bad.json');page.wait_for_function('document.querySelector("#status").textContent==="Este arquivo usa outra arte."');assert page.evaluate('JSON.stringify(faceEditor.state)')==saved
 page.screenshot(path=str(ROOT/'work/king-rico-face-desktop.png'))
 # Large reposition for inspecting old footprints, trunk occlusion and cutout edges.
 page.evaluate('''()=>{const d=faceEditor.exportData();d.positions.left.x=45;d.positions.right.x=-45;d.positions.mouth.y=25;d.positions.gap=0;faceEditor.loadData(d);}''')
 page.screenshot(path=str(ROOT/'work/king-rico-face-repositioned.png'))
 phone_ctx=b.new_context(viewport={'width':390,'height':844},is_mobile=True,has_touch=True)
 phone=phone_ctx.new_page();phone.on('pageerror',lambda e:errors.append(str(e)));phone.goto(url);phone.wait_for_function('window.faceEditor?.ready')
 h=phone.locator('.handle[data-part="mouth"]').bounding_box();x=h['x']+h['width']/2;y=h['y']+h['height']/2
 cdp=phone_ctx.new_cdp_session(phone);cdp.send('Input.dispatchTouchEvent',{'type':'touchStart','touchPoints':[{'x':x,'y':y}]})
 for i in range(1,6):cdp.send('Input.dispatchTouchEvent',{'type':'touchMove','touchPoints':[{'x':x+2*i,'y':y+2*i}]})
 cdp.send('Input.dispatchTouchEvent',{'type':'touchEnd','touchPoints':[]});assert phone.evaluate('faceEditor.state.mouth.y')>0
 assert phone.evaluate('document.documentElement.scrollWidth<=innerWidth')
 phone.screenshot(path=str(ROOT/'work/king-rico-face-mobile.png'),full_page=True)
 assert not errors,errors
 b.close()
server.shutdown()
report={'status':'PASS','zeroPosePixelIdentical':original,'mouseAndTouch':True,'keyboardPixelNudge':True,'independentTusks':True,'undo':True,'persistence':True,'jsonRoundTrip':True,'wrongSourceRejected':True,'transparentPNG':True,'mobileOverflow':False,'pageErrors':errors,'builtRoute':built}
(ROOT/'art-source/king-rico/face-position/browser-report.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report))

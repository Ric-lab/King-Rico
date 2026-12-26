// Miniaturas do botão de fundo: fotografa o próprio cenário do teste, com o que se mexe nele. Refez um cenário? Rode de novo e monte outra vez. Com o site servido:
//   node testes/slot-na-roleta/minis.cjs http://127.0.0.1:4181/site/ [lugar,lugar]      grava arte/minis/roda-mini-<lugar>.webp
const {chromium}=require('playwright'),fs=require('fs'),path=require('path');const [,,url='http://127.0.0.1:4181/site/',so,prova]=process.argv;
// Meio, topo e lado do recorte, em pontos da tela de 390 x 844: o monumento fica no centro.
const CORTE={circus:[284,10,186],egypt:[282,0,196],paris:[296,8,180],'new-york':[286,0,186],fuji:[258,10,200],'great-wall':[292,8,186],'taj-mahal':[195,2,238],london:[288,0,186],moscow:[195,2,238],rio:[290,74,170],mediterranean:[306,62,150],dubai:[290,14,186],sydney:[268,40,196],moon:[300,76,126],space:[160,14,250]},TAM=400; // o visto do passaporte usa a mesma foto, em 160 pontos de lado
const lugares=so&&so!=='todos'?so.split(','):Object.keys(CORTE),fila=[...lugares];
(async()=>{const b=await chromium.launch(),pasta=path.join(__dirname,'arte/minis');fs.mkdirSync(pasta,{recursive:true});
 await Promise.all([0,1,2,3].map(async()=>{for(let id;id=fila.shift();){
  const c=await b.newContext({viewport:{width:390,height:844},deviceScaleFactor:3}),p=await c.newPage();
  await p.addInitScript(id=>localStorage.setItem('kingRico.teste.fundo.v1',id),id);
  await p.goto(url);await p.waitForFunction('window.__fc?._parkHook');
  await p.locator('.park-daily-button').click({force:true});await p.locator('.park-daily-button.is-primary').click();
  await p.addStyleTag({content:'body *{visibility:hidden!important}.park-circus-ambient,.park-circus-ambient *{visibility:visible!important}'});
  await p.waitForFunction(id=>document.querySelector('.kr-life')?.dataset.life===id,id,{timeout:15000});await p.waitForTimeout(id==='new-york'?2600:1200);
  if(prova){await p.screenshot({path:`${prova}-${id}.png`,clip:{x:0,y:0,width:390,height:330}});await c.close();continue;}
  const [x,y,l]=CORTE[id],foto=await p.screenshot({clip:{x:Math.max(0,Math.min(390-l,x-l/2)),y,width:l,height:l}});
  // O próprio navegador reduz e grava em webp.
  const dado=await p.evaluate(async([s,t])=>{const i=new Image();i.src=s;await i.decode();const q=Object.assign(document.createElement('canvas'),{width:t,height:t}),g=q.getContext('2d');g.imageSmoothingQuality='high';g.drawImage(i,0,0,t,t);return q.toDataURL('image/webp',.8);},['data:image/png;base64,'+foto.toString('base64'),TAM]);
  const f=path.join(pasta,`roda-mini-${id}.webp`);fs.writeFileSync(f,Buffer.from(dado.split(',')[1],'base64'));console.log(id,(fs.statSync(f).size/1024).toFixed(1)+' KB');await c.close();
 }}));await b.close();})().catch(e=>{console.log(e.message);process.exit(1);});

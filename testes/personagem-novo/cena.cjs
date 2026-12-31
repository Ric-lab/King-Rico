// node cena.cjs saida nome:arquivo:largura(css do quadro):dx:dy ... corpo atrás da roda, dedos na frente dela
const {chromium}=require('playwright'),fs=require('fs');const [,,saida,...lista]=process.argv;(async()=>{const b=await chromium.launch(),p=await (await b.newContext({viewport:{width:390,height:844},deviceScaleFactor:3,hasTouch:true,isMobile:true,serviceWorkers:'block'})).newPage();
await p.addInitScript(()=>{try{localStorage.setItem('fc_seen','1');}catch{}});await p.goto('https://ric-lab.github.io/King-Rico-teste-roleta/?x='+Date.now());await p.waitForFunction('window.__fc?._parkHook&&!document.querySelector("#kr-boot-screen")',null,{timeout:35000});await p.waitForTimeout(500);
await p.locator('.park-daily-button').tap({timeout:3000}).catch(()=>{});await p.locator('.park-daily-button.is-primary').tap({timeout:3000}).catch(()=>{});await p.waitForTimeout(3000);
const d=f=>'data:image/png;base64,'+fs.readFileSync(f).toString('base64');
for(const x of lista){const [n,f,larg,dx,dy]=x.split(':');
await p.evaluate(async([corpo,patas,larg,dx,dy])=>{document.querySelectorAll('.novo').forEach(e=>e.remove());const c=document.querySelector('.tr-king');c.style.opacity=0;const poe=async(src,pai,k,x,y)=>{const i=new Image();i.className='novo';i.src=src;await i.decode();i.style.cssText=`position:absolute;left:${x}px;top:${y}px;width:${larg*k}px;height:auto;max-width:none;z-index:9999;pointer-events:none`;pai.append(i);return i;};
 const l=c.parentElement,a=await poe(corpo,l,1,0,0),r=a.getBoundingClientRect(),k=larg/r.width,X=195-larg/2+ +dx,Y=+dy;a.style.width=larg*k+'px';a.style.left=(X-r.x)*k+'px';a.style.top=(Y-r.y)*k+'px';
 const g=await poe(patas,document.body,1,X,Y);g.style.position='fixed';},[d(f+'-corpo.png'),d(f+'-patas.png'),+larg,dx,dy]);
await p.waitForTimeout(250);await p.screenshot({path:`${saida}/tela-${n}.png`,clip:{x:0,y:0,width:390,height:520}});}
await b.close();})().catch(e=>{console.error(e.message.slice(0,300));process.exit(1);});

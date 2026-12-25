// Só a arte (fundo e vida), sem King, placar e roda, na medida do quadro (863 x 1823), para medir com arte/medir.py. Com o site servido:
//   node testes/slot-na-roleta/so-a-arte.cjs /tmp/arte paris,fuji,circus 4000 http://127.0.0.1:4181/site/
const {chromium}=require('playwright');const [,,saida,lugs,t='4000',url='http://127.0.0.1:4181/site/']=process.argv;
(async()=>{const b=await chromium.launch();
 await Promise.all(lugs.split(',').map(async id=>{const p=await (await b.newContext({viewport:{width:863,height:1823},deviceScaleFactor:1,hasTouch:true,isMobile:true})).newPage();
  await p.goto(url);await p.waitForFunction('window.__fc&&document.querySelector(".tr-espia")');await p.waitForTimeout(700);await p.locator('.park-daily-button').click({force:true});await p.locator('.park-daily-button.is-primary').click();await p.waitForTimeout(1800);
  await p.evaluate(id=>{const s=document.querySelector('.park-circus-scene');s.dataset.testScene=id;s.dispatchEvent(new Event('kr-scenery'));},id);await p.waitForTimeout(3000);
  const r=await p.evaluate(t=>{const l=[...document.querySelectorAll('.kr-life')].pop();for(const a of l.getAnimations({subtree:true})){if(a.effect.getTiming().iterations!==Infinity)continue;a.pause();a.currentTime=t;}
   const cadeia=[];for(let n=l;n;n=n.parentElement)cadeia.push(n);
   const st=document.createElement('style');st.textContent='body *{visibility:hidden!important}.kr-life,.kr-life *{visibility:visible!important}';document.head.append(st);
   const amb=l.parentElement;amb.style.setProperty('visibility','visible','important');for(const n of amb.children)if(!n.classList.contains('kr-life'))n.style.setProperty('visibility','visible','important');
   const s=getComputedStyle(amb);return [amb.className,s.backgroundImage.slice(0,120),[...amb.children].map(n=>n.className+' '+n.tagName).join(','),JSON.stringify(amb.getBoundingClientRect())];},+t);
  await p.waitForTimeout(300);await p.screenshot({path:`${saida}-${id}.png`});console.log(id,r.join(' | '));}));
 await b.close();})();

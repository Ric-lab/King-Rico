const {chromium}=require('playwright');const[,,k,n,modo]=process.argv;(async()=>{const b=await chromium.launch({args:['--enable-unsafe-swiftshader','--allow-file-access-from-files']}),p=await b.newPage({viewport:{width:390,height:564},deviceScaleFactor:modo?2:2.7692308});p.on('pageerror',e=>console.log('ERRO',e.message));await p.goto('file://'+__dirname+'/filme.html');await p.evaluate('pronto');
if(modo){for(const T of modo.split(',')){await p.evaluate(t=>quadro(t),+T);await p.screenshot({path:`c-${T}.png`});}}
else{const F=Math.round(16.8*30);for(let i=+k;i<F;i+=+n){await p.evaluate(t=>quadro(t),i/30);await p.screenshot({path:`q/${String(i).padStart(4,'0')}.jpg`,type:'jpeg',quality:95});}}
await b.close();})().catch(e=>{console.error(e.message.slice(0,400));process.exit(1);});

// TESTE · regras dos efeitos (dono, 29/12: "tem tanto efeito visual, acho que tem uns meio ?? Organiza isso tipo com regras claras, se algum sobrar tudo bem a gente tira").
// As sete regras e a tabela de cada momento estão em LEIA-ME.md, "Regras dos efeitos". Aqui fica o que saiu ou mudou no código que vem da base; montar.mjs aplica por último, depois de desempenho.patch.
// O que é só do teste (festa.mjs, festa.css, roda.css) já foi arrumado no próprio arquivo.

// Toque no SPIN: um desenho só, a onda dourada que sai do botão; quem responde é a slot, que salta (roda.css). Saíram duas bolas de luz que passeavam por cima das peças, oito estrelinhas escondidas atrás da onda e um brilho na moldura que não aparecia.
export const ONDA_DO_SPIN=`  spinFx(late) {
    const layer = this.fxRef.current, button = this.effectBox(document.querySelector('.park-circus-stage .park-spin-face'));
    if (!layer || !button) return;
    if (!this._pulse?.wave.isConnected) {
      const c = document.createElement('canvas'), x = c.getContext('2d'); c.width = c.height = 256;
      const g = x.createRadialGradient(128, 128, 0, 128, 128, 128);
      for (const [at, color] of [[0,'rgba(255,252,216,0)'],[.24,'rgba(255,248,196,0)'],[.34,'rgba(255,255,240,.92)'],[.43,'rgba(255,212,64,.55)'],[.52,'rgba(255,255,240,1)'],[.64,'rgba(255,204,48,1)'],[.80,'rgba(255,164,20,.58)'],[.94,'rgba(255,164,20,0)'],[1,'rgba(255,164,20,0)']]) g.addColorStop(at, color);
      x.fillStyle = g; x.fillRect(0, 0, 256, 256);
      const wave = new Image(); wave.src = c.toDataURL('image/png'); wave.alt = ''; wave.decoding = 'sync';
      wave.style.cssText = 'position:absolute;left:0;top:0;width:60px;height:60px;z-index:4;pointer-events:none;opacity:0;will-change:transform,opacity;backface-visibility:hidden;transform:translateZ(0)';
      layer.append(wave); this._pulse = { wave };
    }
    if (late === 'prebuild') { this.buildLights(); return; } // desenhada na abertura, para o primeiro giro não travar
    this.lightsPulse(late ? 0 : 280);
    if (late || matchMedia('(prefers-reduced-motion: reduce)').matches) return;
    const { wave } = this._pulse, X = button.x + button.width/2 - 30, Y = button.y + button.height/2 - 30, at = s => 'translate3d(' + X + 'px,' + Y + 'px,0) scale(' + s + ')';
    wave.getAnimations().forEach(a => a.cancel());
    wave.animate([{ transform: at(.4), opacity: 0 }, { transform: at(2.4), opacity: 1, offset: .18 }, { transform: at(9.8), opacity: 1, offset: .78 }, { transform: at(11.8), opacity: 0 }], { duration: 500, easing: 'cubic-bezier(.25,.5,.35,1)', fill: 'forwards' });
  }
`;

const P='prototypes/circus-preview/';
export const TROCAS={
 // Prêmio grande: a slot tremia 3 px e oito bolinhas lisas, de um desenho antigo, saíam de trás do visor. O dono já tinha recusado tremida, e as moedas de verdade já voam dali.
 'Fortune Circus.dc.html':[["coins: big, shake: big ? 'fcShake .5s ease-in-out 2' : 'none',","coins: false, shake: 'none',"]],
 // Trinca: quem fala é o medalhão com a peça, e o risco que liga as três. O papel picado ficou só para SUPER, MEGA e MAX; a faísca que corria sem fim dentro do risco saiu.
 [P+'royal-trio.mjs']:[
  ["  // O confete entra antes da camada das peças: voa por trás delas, sem tapar a trinca (V-106).\n  fit();if(!still)confetti(winners);\n","  // Papel picado é só de SUPER, MEGA e MAX (explode).\n  fit();\n"],
  ["   const pulse=document.createElement('b');beam.append(pulse);\n",''],
  ["   run(pulse,[{transform:'translateX(-90px)'},{transform:'translateX('+(length+20)+'px)',offset:.66},{transform:'translateX('+(length+20)+'px)'}],620,{iterations:Infinity,easing:'linear'});\n",'']],
 // Fogos: abrem todos no céu, em volta do King. Quatro abriam por cima dos números da roda.
 [P+'royal-fest.mjs']:[['[.08,.1,420],[.93,.04,560]','[.06,-.52,420],[.95,-.54,560]'],['[.1,-.3,1240],[.9,-.34,1400]','[.1,-.74,1240],[.9,-.58,1400]']],
 // Raio do King: passava direto pelas fitas e acabava apontando para a coluna errada. Agora chega de lado, para em cima das peças que vão mudar e acaba nelas.
 [P+'royal-beam.mjs']:[
  ["// Os dois são a mesma luz: um clarão na joia e um facho que varre os rolos, preso nela enquanto o King se mexe.\n// Onde fica cada joia no desenho do King, nas poses em pé, e o giro do facho em graus: 180 é para baixo.\n// O cetro fica no canto e varre para um lado; a coroa fica no meio e varre de ponta a ponta.\n",
   "// Os dois são a mesma luz: um clarão na joia e um facho preso nela, que chega de lado, para em cima das peças que vão mudar e termina ali.\n// Onde fica cada joia no desenho do King, nas poses em pé.\n"],
  ['{at:[.2200,.3312],turn:[188,176,126,112]}','{at:[.2200,.3312]}'],['{at:[.5016,.1618],turn:[232,220,140,126]}','{at:[.5016,.1618]}'],
  [' function shine(tone){\n',' function shine(tone,alvos){\n'],
  ["beam.style.setProperty('--k',520*scale/180);",
   "\n  // O meio das peças, visto da joia: para onde o facho aponta (180 graus é para baixo) e até onde ele vai.\n  const meio=alvos.map(n=>n.getBoundingClientRect()).reduce(([x,y],r)=>[x+(r.x+r.width/2)/alvos.length,y+(r.y+r.height/2)/alvos.length],[0,0]),dx=meio[0]-at[0],dy=meio[1]-at[1],mira=Math.atan2(dx,-dy)*180/Math.PI;\n  beam.style.setProperty('--k',(Math.hypot(dx,dy)+58*scale)/180);"],
  ["beam.animate(JEWEL[tone].turn.map((r,i)=>({rotate:r+'deg',opacity:i%3?1:0,offset:[0,.12,.78,1][i]})),{duration:430,easing:'cubic-bezier(.35,0,.5,1)',fill:'both'})",
   "beam.animate([[18,0,0],[14,1,.1],[0,1,.3],[0,1,.7],[0,0,1]].map(([r,opacity,offset])=>({rotate:(mira+360+r)%360+'deg',opacity,offset})),{duration:430,fill:'both'})"]],
 [P+'royal-power.mjs']:[['beam.shine(tone);','beam.shine(tone,parts.map(p=>cells[p.i]));'],["// e o facho varre os rolos.","// e o facho para nas peças que vão mudar."]]
};

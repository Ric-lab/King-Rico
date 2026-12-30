// Coordenadas da prancheta original (863 × 1823), antes da escala da tela.
// Início da faixa, fim da paisagem, base do pilar, largura da coluna
// e degraus do contorno interno [altura, nova largura].
(() => {
  const cortes = {
    'london': [646,895.92,1322,55,[[1001,58],[1029,56],[1255,61],[1263,70],[1278,69],[1306,70]]],
    'new-york': [554,895.92,1322,56,[[1262,70],[1269,67]]],
    'egypt': [645,895.92,1325,53,[[791,59],[809,70],[866,65],[899,53],[1024,59],[1040,66],[1077,53],[1209,60],[1222,72],[1251,68],[1267,74],[1292,77]]],
    'circus': [805,944,1335,43,[[1228,50],[1261,48],[1312,52]]],
    'paris': [614,896,1322,50,[[715,59],[736,50],[829,49],[869,50],[911,59],[932,50],[1108,59],[1129,50],[1262,61],[1286,65]]],
    'fuji': [541,896,1322,52,[[940,54],[967,52],[1195,58],[1282,66],[1300,76]]],
    'great-wall': [559,896,1322,50,[[1172,61],[1190,58],[1290,66]]],
    'taj-mahal': [550,896,1322,51,[[1206,57],[1223,54],[1232,62],[1244,69],[1276,75]]],
    'moscow': [711,896,1322,51,[[822,62],[844,51],[1026,62],[1050,51],[1246,65],[1290,68]]],
    'rio': [622,994,1322,58,[[1252,70],[1264,66]]],
    'mediterranean': [549,896,1322,50,[[1220,56],[1240,60],[1267,78]]],
    'dubai': [599,896,1322,62,[[1252,74],[1263,70]]],
    'sydney': [636,896,1322,47,[[1258,53],[1272,60]]],
    'moon': [669,896,1322,55,[[1112,70],[1180,79],[1262,68],[1296,76]]],
    'space': [552,896,1322,53,[[798,59],[832,53],[987,59],[1020,53],[1185,64],[1201,61],[1301,67]]]
  };
  window.kingSceneFloor = (palco,id,arte) => {
    if(!cortes[id]) return;
    const [inicio,fim,base,largura,perfil] = cortes[id];
    // A mesma curva define a paisagem, os dois pés e a iluminação noturna.
    const limite=x=>{
      const t=1-x/431.5;
      return 1370+40*t*t+2*t**4;
    };
    // O centro luminoso do terceiro aro fica 2 unidades abaixo da borda.
    const centroAro=x=>limite(x)+2;
    const apoio=centroAro(0);
    const alongamento=(apoio-fim)/(base-fim);
    const altura=1415-inicio;
    let borda=largura;
    const pts=[[borda,0]];
    for(const [y,w] of perfil){
      const h=(y<fim ? y : fim+(y-fim)*alongamento)-inicio;
      pts.push([borda,h],[w,h]);
      borda=w;
    }
    // O piso começa na terceira luz. A paisagem cobre todo o quarto aro.
    for(let i=0;i<=16;i++){
      const x=borda+(431.5-borda)*i/16;
      pts.push([x,limite(x)-inicio]);
    }
    const lados=pts.concat(pts.slice(0,-1).reverse().map(([x,y])=>[863-x,y]));
    const escala=altura/(fim-inicio);
    const style=palco.style;
    style.setProperty('--paisagem','url("' + new URL(arte,document.baseURI).href + '")');
    style.setProperty('--corte','polygon('+lados.map(([x,y])=>x+'px '+y+'px').join(',')+')');
    style.setProperty('--inicio',inicio+'px');
    style.setProperty('--altura',altura+'px');
    style.setProperty('--topo-colunas',fim+'px');
    style.setProperty('--escala-colunas',alongamento);
    style.setProperty('--arte-colunas',(-fim)+'px');
    style.setProperty('--largura-pe',borda+'px');
    const interno=centroAro(borda);
    style.setProperty('--fim-interno',((interno-fim)/alongamento)+'px');
    style.setProperty('--origem',(-inicio*escala)+'px');
    style.setProperty('--diurna',1823*escala+'px');
    style.setProperty('--hora',fim*escala+'px');
    // O rodapé do sprite pode ser mais estreito que o restante da coluna.
    style.setProperty('--fim-pe',(base-fim)+'px');
    style.setProperty('--corte-aros',`polygon(${borda}px 0,${863-borda}px 0,${863-borda}px ${interno-1300}px,100% ${apoio-1300}px,100% 100%,0 100%,0 ${apoio-1300}px,${borda}px ${interno-1300}px)`);
    palco.classList.add('kr-profundidade');
    const colunas=document.createElement('div');
    colunas.className='kr-colunas';
    const paisagem=document.createElement('div');
    paisagem.className='kr-paisagem';
    palco.append(colunas,paisagem);
  };
})();

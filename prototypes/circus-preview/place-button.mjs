import {PLACES} from './places.mjs';
// Botão de fundo, ao lado da engrenagem (dono, 25/12): abre só as nove imagens, um toque troca o lugar.
// A escolha fica no aparelho e vale até o jogador trocar. Escolher o lugar do próprio nível volta a seguir a viagem.
const KEY='kingRico.fundo.v1';
const read=()=>{try{return localStorage.getItem(KEY)}catch{return null}};
const write=id=>{try{id?localStorage.setItem(KEY,id):localStorage.removeItem(KEY)}catch{}};
const el=(tag,props,...kids)=>{const n=Object.assign(document.createElement(tag),props);n.append(...kids);return n;};
export function installPlaceButton(fc,scene,own,change){
 let picked=PLACES.find(p=>p.id===read())||null;
 const place=()=>picked||own();
 const pick=p=>{picked=p===own()?null:p;write(picked?.id);change();};
 fc._fundos={lista:PLACES,atual:place,escolhe:pick};          // a aba Escolhas da prévia usa a mesma escolha
 const button=el('button',{type:'button',className:'kr-place-button',ariaLabel:'Escolher o fundo',onclick:open});
 button.setAttribute('aria-haspopup','dialog');
 scene.querySelector('.kr-hud-row').append(button);
 function open(){
  fc.sfxClick();
  const box=el('dialog',{className:'kr-places',ariaLabel:'Escolher o fundo'});
  const grid=el('div',{},...PLACES.map(p=>{
   const b=el('button',{type:'button',ariaLabel:p.name,onclick(){fc.sfxClick();box.close();pick(p);}},el('img',{src:p.mini,alt:'',draggable:false}));
   b.setAttribute('aria-pressed',String(p===place()));return b;
  }));
  box.append(el('button',{type:'button',className:'close',ariaLabel:'Fechar',textContent:'✕',onclick:()=>box.close()}),grid);
  box.onclick=e=>{if(e.target===box)box.close();};
  box.onclose=()=>{box.remove();button.focus({preventScroll:true});};
  document.body.append(box);box.showModal();
  grid.querySelector('[aria-pressed=true]').focus();
 }
 return place;
}

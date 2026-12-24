import {LIFE,installLife} from './place-life.mjs';
// Volta ao mundo: cada nível abre um lugar. Depois do último, a viagem recomeça no circo.
// Caminhos por extenso: o empacotador do Pages e a busca por arte órfã leem estes textos.
export const PLACES=[
 {id:'circus',name:'Circo Real',art:'/assets/scenes/royal-circus-v4.webp'},
 {id:'egypt',name:'Egito',art:'/assets/scenes/royal-egypt-v4.webp'},
 {id:'paris',name:'Paris',art:'/assets/scenes/royal-paris.webp'},
 {id:'new-york',name:'Nova York',art:'/assets/scenes/royal-new-york-v2.webp'},
 {id:'fuji',name:'Monte Fuji',art:'/assets/scenes/royal-fuji-v2.webp'},
 {id:'great-wall',name:'Muralha',art:'/assets/scenes/royal-great-wall-v3.webp'},
 {id:'taj-mahal',name:'Taj Mahal',art:'/assets/scenes/royal-taj-mahal-v5.webp'},
 {id:'london',name:'Londres',art:'/assets/scenes/royal-london-v3.webp'},
 {id:'machu-picchu',name:'Machu Picchu',art:'/assets/scenes/royal-machu-picchu.webp'}];
export const placeAt=level=>PLACES[(Math.max(1,Math.floor(level)||1)-1)%PLACES.length];

// Troca com a imagem já carregada: o lugar novo aparece por cima do antigo, sem piscar.
export function installPlaces(scene){
 const ambient=scene.querySelector('.park-circus-ambient');
 const live=installLife(ambient);
 let shown=PLACES[0],asked=PLACES[0];
 live(shown.id);
 const ready=async src=>{const image=new Image();image.src=src;try{await image.decode();return true;}catch{return false;}};
 const load=async place=>(await Promise.all([place.art,...LIFE[place.id].art].map(ready)))[0];
 async function show(place){
  if(place===asked)return;
  asked=place;
  const loaded=place===PLACES[0]||await load(place);
  if(asked!==place)return;
  if(!loaded){asked=shown;return;}                          // sem internet: fica no lugar atual e tenta no próximo nível
  ambient.style.setProperty('--kr-place-old',`url("${shown.art}")`);
  ambient.style.setProperty('--kr-place',`url("${place.art}")`);
  shown=place;scene.dataset.place=place.id;live(place.id);
  ambient.removeAttribute('data-enter');void ambient.offsetWidth;ambient.setAttribute('data-enter','');
 }
 return {show,warm:place=>{if(place!==shown)load(place);}};
}

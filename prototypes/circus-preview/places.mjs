// Volta ao mundo: cada nível abre um lugar. Depois do último, a viagem recomeça no circo.
// Caminhos por extenso: o empacotador do Pages e a busca por arte órfã leem estes textos.
export const PLACES=[
 {id:'circus',name:'Circo Real',art:'/assets/scenes/royal-circus-v2.webp'},
 {id:'egypt',name:'Egito',art:'/assets/scenes/royal-egypt-v2.webp'},
 {id:'paris',name:'Paris',art:'/assets/scenes/royal-paris.webp'},
 {id:'new-york',name:'Nova York',art:'/assets/scenes/royal-new-york.webp'},
 {id:'fuji',name:'Monte Fuji',art:'/assets/scenes/royal-fuji.webp'},
 {id:'great-wall',name:'Muralha',art:'/assets/scenes/royal-great-wall-v2.webp'},
 {id:'taj-mahal',name:'Taj Mahal',art:'/assets/scenes/royal-taj-mahal-v3.webp'},
 {id:'london',name:'Londres',art:'/assets/scenes/royal-london.webp'},
 {id:'rio',name:'Rio',art:'/assets/scenes/royal-rio.webp'}];
export const placeAt=level=>PLACES[(Math.max(1,Math.floor(level)||1)-1)%PLACES.length];

// Troca com a imagem já carregada: o lugar novo aparece por cima do antigo, sem piscar.
export function installPlaces(scene){
 const ambient=scene.querySelector('.park-circus-ambient');
 let shown=PLACES[0],asked=PLACES[0];
 const load=async place=>{const image=new Image();image.src=place.art;try{await image.decode();return true;}catch{return false;}};
 async function show(place){
  if(place===asked)return;
  asked=place;
  const ready=place===PLACES[0]||await load(place);
  if(asked!==place)return;
  if(!ready){asked=shown;return;}                          // sem internet: fica no lugar atual e tenta no próximo nível
  ambient.style.setProperty('--kr-place-old',`url("${shown.art}")`);
  ambient.style.setProperty('--kr-place',`url("${place.art}")`);
  shown=place;scene.dataset.place=place.id;
  ambient.removeAttribute('data-enter');void ambient.offsetWidth;ambient.setAttribute('data-enter','');
 }
 return {show,warm:place=>{if(place!==shown)load(place);}};
}

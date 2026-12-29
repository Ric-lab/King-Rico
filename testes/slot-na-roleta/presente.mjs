// Presente do dia (dono, 29/12): cresce a cada dia seguido, quem falta um dia recomeça do primeiro, e ninguém sabe o valor de amanhã, só que é maior.
// O valor é sorteado pela data dentro da faixa do dia. Cada faixa começa acima do fim da anterior, então amanhã é sempre mais que hoje, e a segunda volta não repete a primeira.
// Sobe em média 250 por dia (dono, 29/12), sem fim: 400 a 600 no primeiro, 650 a 850 no segundo.
const PASSO=50;
export const faixa=dia=>[400+250*(dia-1),600+250*(dia-1)];
export function valor(dia,data){
 let h=2166136261;for(const c of data+'·'+dia)h=Math.imul(h^c.codePointAt(0),16777619);
 h=Math.imul(h^h>>>15,2246822507);h=(h^h>>>13)>>>0;
 const [de,ate]=faixa(dia);return de+PASSO*(h%((ate-de)/PASSO+1));
}
const DIA=86400000,conta=data=>Math.round(Date.parse(data)/DIA);
export const novo=()=>({day:null,dayIndex:-1,streak:0});
// O presente de hoje, ou nada se já saiu. Data guardada no futuro é relógio que voltou: também não há presente.
export function deHoje(bonus,hoje){
 const vao=bonus.day?conta(hoje)-conta(bonus.day):Infinity;
 if(vao<=0)return null;
 const dia=vao===1?bonus.streak+1:1;
 return {today:hoje,day:dia,amount:valor(dia,hoje)};
}
export function recebe(p,hoje){
 const x=deHoje(p.bonus,hoje);if(!x)return {amount:0};
 p.balanceUnits+=x.amount*100;p.bonus={day:hoje,dayIndex:conta(hoje),streak:x.day};
 return {amount:x.amount};
}
// Ao abrir: se o relógio do aparelho voltou, o dia guardado ainda não chegou e travaria o presente e o passaporte. Recomeça.
export const confere=(bonus,hoje)=>bonus.day&&conta(bonus.day)>conta(hoje)?novo():bonus;
// Aba Escolhas: deixa pronto o presente do dia pedido. Zero é quem faltou um dia, depois de quatro seguidos.
export function prepara(dia,hoje){
 if(!Number.isInteger(dia)||dia<0||dia>999)throw Error('Dia inválido.');
 if(dia===1)return novo();
 const antes=conta(hoje)-(dia?1:2);return {day:new Date(antes*DIA).toISOString().slice(0,10),dayIndex:antes,streak:dia?dia-1:4};
}

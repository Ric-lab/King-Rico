// O site pede algum arquivo que não existe? Em 27/12 uma publicação feita à mão trocou o nome de três imagens e esqueceu a lista da tela de carregamento: o jogo parou de abrir para todo mundo.
// Uso: node testes/slot-na-roleta/inteiro.mjs <pasta do site>. montar.mjs roda sozinho; quem mexe direto no gh-pages roda antes de publicar.
import {readFile,readdir} from 'node:fs/promises';
import path from 'node:path';
import {pathToFileURL} from 'node:url';

export async function faltam(site){
 const tem=new Set((await readdir(site,{recursive:true})).map(f=>f.split(path.sep).join('/'))),falta=[];
 for(const f of [...tem].filter(f=>/^(index\.html|cloud\/client\.js|ui\/.*\.css)$/.test(f)))
  for(const [arte] of (await readFile(path.join(site,f),'utf8')).matchAll(/assets\/[\w./-]+\.(?:webp|png|jpg|svg|mp3|ogg|woff2)\b/g))if(!tem.has(arte)&&!falta.includes(f+' pede '+arte))falta.push(f+' pede '+arte);
 return falta;
}
if(process.argv[1]&&import.meta.url===pathToFileURL(process.argv[1]).href){
 const falta=await faltam(process.argv[2]||'.');
 console.log(falta.length?falta.join('\n')+'\nNÃO PUBLICAR':'Nenhum arquivo faltando');process.exitCode=falta.length?1:0;
}

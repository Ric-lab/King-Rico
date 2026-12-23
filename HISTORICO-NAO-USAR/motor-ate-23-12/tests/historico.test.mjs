// O que é antigo mora em HISTORICO-NAO-USAR/ e não pode voltar ao jogo sem ninguém ver.
import {test} from 'node:test';
import assert from 'node:assert/strict';
import {readdir,readFile} from 'node:fs/promises';
import path from 'node:path';
const PASTA='HISTORICO-NAO-USAR';
const FORA=new Set([PASTA,'node_modules','dist','runtime','work','.git','.firebase-cache','docs','antigravity-edition']);
const CODIGO=/\.(?:js|mjs|cjs|jsx|html|css|json|py|yml|sh)$/;
async function lista(dir='.'){
 const saida=[];
 for(const e of await readdir(dir,{withFileTypes:true})){
  const p=path.join(dir,e.name);
  if(e.isDirectory()){if(!FORA.has(p))saida.push(...await lista(p));}
  else if(CODIGO.test(e.name))saida.push(p);
 }
 return saida;
}
test('o jogo, a montagem e os testes não leem nada do histórico',async()=>{
 const livres=new Set(['tests/historico.test.mjs','tests/build.test.mjs','cloud/client.js']);
 for(const file of await lista())if(!livres.has(file))
  assert.ok(!(await readFile(file,'utf8')).includes(PASTA),`${file} cita ${PASTA}`);
});
test('a pasta avisa em todas as entradas que não é referência',async()=>{
 for(const nome of ['README.md','AGENTS.md','CLAUDE.md','GEMINI.md'])
  assert.match(await readFile(`${PASTA}/${nome}`,'utf8'),/histórico/i,nome);
 for(const nome of ['AGENTS.md','CLAUDE.md','GEMINI.md','README.md','docs/skills/00-sempre.md'])
  assert.ok((await readFile(nome,'utf8')).includes(PASTA),`${nome} não avisa sobre ${PASTA}`);
 for(const nome of ['.ignore','.cursorignore','.geminiignore'])
  assert.ok((await readFile(nome,'utf8')).includes(PASTA+'/'),nome);
});

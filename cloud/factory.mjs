// ANTIGO, AINDA LIGADO (docs/JOGO-ATUAL.md). Não é referência do jogo e não deve crescer.
import {doc,getDoc,runTransaction,serverTimestamp} from 'firebase/firestore';
import {freshForge,runForge} from '../prototypes/circus-preview/forge.mjs';

const refFor=(db,uid)=>doc(db,'players',uid,'factory','state');
export async function loadForge(db,uid){
 return (await getDoc(refFor(db,uid))).data()?.forge??freshForge();
}
// The machine runs locally. Checkpoint production in batches, never charge per tap.
export async function saveForge(db,uid,base,progress,command=null,id=null){
 const state=refFor(db,uid),player=doc(db,'players',uid);
 try{return await runTransaction(db,async tx=>{
  const previous=(await tx.get(state)).data();
  const current=previous?.forge??freshForge();
  const receipt=command?doc(db,'players',uid,'factoryPurchases',id):null;
  if(receipt&&(await tx.get(receipt)).exists())return current;
  if(['turn','total','power','speed','auto'].some(k=>base[k]!==current[k]))
   throw Error('A Factory mudou em outro aparelho. Abra novamente.');
  const forge=structuredClone(progress);
  const data={forge,updatedAt:serverTimestamp(),purchase:id};
  if(command){
   const account=(await tx.get(player)).data();
   const before=account.balanceUnits;
   runForge({forge},account,command);
   tx.update(player,{balanceUnits:account.balanceUnits,revision:account.revision+1,lastOperationId:id,updatedAt:serverTimestamp()});
   tx.set(receipt,{command,units:before-account.balanceUnits,createdAt:serverTimestamp()});
  }
  tx.set(state,data);
  return forge;
 });}catch(error){
  // Concurrent retry may see permission-denied after the other commit wins.
  if(command && (await getDoc(doc(db,'players',uid,'factoryPurchases',id))).data()?.command===command)
   return loadForge(db,uid);
  throw error;
 }
}

export function factorySession(db,uid,initial,onError){
 let saved=initial,forge=initial,queue=Promise.resolve();
 function submit(command,mask){
  const work=async()=>{
   if(command==='press'){
    const park={forge:structuredClone(forge)};
    const result=runForge(park,null,command,mask);
    forge=park.forge;
    if(forge.turn-saved.turn>=12)saved=await saveForge(db,uid,saved,forge);
    return {...result,park};
   }
   if(command)forge=saved=await saveForge(db,uid,saved,forge,command,'forge-'+crypto.randomUUID());
   else if(saved.turn!==forge.turn)saved=await saveForge(db,uid,saved,forge);
   return {park:{forge}};
  };
  const result=queue.then(work);
  queue=result.catch(()=>{});
  return result;
 }
 return {submit,flush:()=>submit(null).catch(onError)};
}

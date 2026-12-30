import {scan} from './scan.mjs';
import {DurableObject} from 'cloudflare:workers';
export class ApplicationLog extends DurableObject {
 async search(batch){return scan(batch)}
 async reserve(key){
  return this.ctx.storage.transaction(async tx=>{
   if(await tx.get(key))return false;
   await tx.put(key,{state:'reserved',time:Date.now()});
   return true;
  });
 }
 async finish(key,state){await this.ctx.storage.put(key,{state,time:Date.now()})}
}


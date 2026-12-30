import {boards,eligible,rank} from './match.mjs';
import {suitable} from './suitability.mjs';
export async function scan(batch,request=fetch,options){
 const rows=[],failed=[];
 for(const board of batch){
  if(!boards.includes(board))throw Error('Unknown board');
  try{
   const base='https://boards-api.greenhouse.io/v1/boards/'+board+'/jobs';
   const res=await request(base,{redirect:'error'});
   if(!res.ok)throw Error();
   for(const job of (await res.json()).jobs){
    if(!eligible(board,job,options))continue;
    const detail=await request(base+'/'+job.id,{redirect:'error'});
    if(!detail.ok){failed.push(board);continue}
    const full=await detail.json();
    if(full.id!==job.id||full.title!==job.title||!suitable(full))continue;
    const row=rank(board,full,options);
    if(row)rows.push(row);
   }
  }catch{failed.push(board)}
 }
 rows.sort((a,b)=>(b.updatedAt||'').localeCompare(a.updatedAt||'')||b.score-a.score);
 return {rows,failed};
}

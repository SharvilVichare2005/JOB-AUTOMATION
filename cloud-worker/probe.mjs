import smoke from './smoke.mjs';
export default {async scheduled(event,env){
 if(Date.now()>Date.parse('2026-12-17T05:10:00Z'))return;
 const res=await smoke.fetch(new Request('https://example.invalid',{method:'POST',body:'71482635'}),env);
 const data=await res.json();
 console.log(data);
 if(data.receipt!=='Mock receipt')throw Error('Synthetic test failed');
}}

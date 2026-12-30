import assert from 'node:assert/strict';
import {rank,fill,isTargetLocation,extractProcessClues} from './match.mjs';
const sample={id:123,title:'AI Intern',location:{name:'Pune'},content:'Python RAG LangGraph take-home assessment',updated_at:'2026-12-28T10:00:00Z'};
const j=rank('stripe',sample);
assert.equal(j.score,3);
assert.equal(j.updatedAt,'2026-12-28');
assert.deepEqual(j.processClues,['assessment']);
for(const patch of [
  {id:7723230003},
  {title:'Senior AI Engineer'},
  {content:'Python'},
  {location:{name:'London'}},
  {location:{name:'Remote - United States'}},
])assert(!rank('stripe',{...sample,...patch}));
assert(isTargetLocation('Mumbai, India'));
assert(isTargetLocation('Remote - India'));
assert(isTargetLocation('Home based - Worldwide'));
assert(!isTargetLocation('Remote, Poland'));
assert.deepEqual(extractProcessClues('Shortlisted from CV, online assessment, then telephonic HR call'),['assessment','cv_shortlist','hr_phone']);
assert(!rank('unknown',sample));
const fields={phone:'existing'};
let text=j.title;
const page={url:()=>j.url,locator:k=>({innerText:()=>text,count:()=>1,isVisible:()=>true,inputValue:()=>fields[k.split('#')[1]],fill:v=>fields[k.split('#')[1]]=v})};
const data={email:'test@example.com',first_name:'Test',last_name:'Example',phone:'dummy'};
for(let i=0;i<5;i++)assert.equal(await fill(page,j,data),'review required');
assert.deepEqual(fields,{...data,phone:'existing'});
text+=' Security code';
assert.equal(await fill(page,j,data),'verification required');
console.log('Mock form and eligibility checks passed');

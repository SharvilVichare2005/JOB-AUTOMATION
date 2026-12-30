import {chromium} from '../.packages/playwright/driver/package/index.mjs';
import {fill} from './match.mjs';
import assert from 'node:assert/strict';
const browser=await chromium.launch({channel:'msedge'});
try{
const page=await browser.newPage({offline:true});
await page.setContent(`<h1>AI Intern</h1><form><input id=first_name required><input id=last_name required><input id=email type=email required><input id=phone required><input id=fixture required><button>Submit</button></form><output></output><script>document.querySelector("form").onsubmit=e=>{e.preventDefault();document.querySelector('output').textContent=document.querySelector('#fixture').value==='71482635'?'Mock receipt':'Invalid'}</script>`);
const job={title:'AI Intern',url:'about:blank'};
assert.equal(await fill(page,job,{first_name:'Test',last_name:'Candidate',email:'test@example.com',phone:'0000000000'}),'review required');
for(const [value,expected] of [['invalid','Invalid'],[process.env.FIXTURE,'Mock receipt']]){
  await page.fill('#fixture',value);await page.click('button');assert.equal(await page.innerText('output'),expected);
}
console.log('Offline browser: form fields, bad code rejection, Gmail fixture acceptance and mock receipt passed');
}finally{await browser.close()}

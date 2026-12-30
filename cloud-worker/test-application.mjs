import {chromium} from '../.packages/playwright/driver/package/index.mjs';
import {submitReviewed} from './application.mjs';
import assert from 'node:assert/strict';
const browser=await chromium.launch({channel:'msedge'});
try{
 const page=await browser.newPage({offline:true});
 const job={board:'stripe',id:123,title:'AI Intern',url:'https://job-boards.greenhouse.io/embed/job_app?for=stripe&token=123'};
 const dummy={profile:{first_name:'Test',last_name:'Example',email:'test@example.com',phone:'0000000000'},file:{name:'test.pdf',mimeType:'application/pdf',buffer:Buffer.from('%PDF-1.4')}};
 let outcome;
 await page.route('**/*',r=>r.fulfill({contentType:'text/html',body:`<h1>AI Intern</h1><form onsubmit="event.preventDefault();document.body.innerText='${outcome}'"><input required id=first_name><input required id=last_name><input required id=email><input required id=phone><input id=resume required type=file onchange="document.querySelector('p').textContent=this.files[0].name"><p></p><button>Submit application</button></form>`}));
 for(const [msg,allowed,status] of [['Application received',true,'confirmed'],['Verification code',true,'verification required'],['Application received',false,'duplicate or unapproved']]){
  outcome=msg;await page.goto(job.url);
  assert.equal(await submitReviewed(page,job,dummy,async()=>allowed),status);
 }
 console.log('Offline dummy upload, confirmation, verification stop and duplicate tests passed');
}finally{await browser.close()}

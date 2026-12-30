import {launch} from '@cloudflare/playwright';
import {fill} from './match.mjs';
export default {async fetch(req,env){
 if(req.method!=='POST')return new Response('POST only',{status:405});
 const value=await req.text();
 if(!/^\d{8}$/.test(value))return new Response('Invalid fixture',{status:400});
 const browser=await launch(env.BROWSER);
 try{
  const page=await browser.newPage();
  await page.setContent(`<h1>AI Intern</h1><form><input id=first_name required><input id=last_name required><input id=email type=email required><input id=phone required><input id=fixture required><button>Submit</button></form><output></output><script>document.querySelector('form').onsubmit=e=>{e.preventDefault();document.querySelector('output').textContent=document.querySelector('#fixture').value==='71482635'?'Mock receipt':'Invalid'}</script>`);
  const result=await fill(page,{title:'AI Intern',url:'about:blank'},{first_name:'Test',last_name:'Example',email:'test@example.com',phone:'0000000000'});
  await page.fill('#fixture',value);await page.click('button');
  return Response.json({result,receipt:await page.innerText('output')});
 }finally{await browser.close()}
}};

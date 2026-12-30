export const boards = "enterpret stripe rubrik groww databricks cloudflare deliveroo zscaler twilio coinbase coursera reddit gitlab airbnb towerresearchcapital gleanwork scaleai harnessinc netskope togetherai anthropic yugabyte elastic newrelic datadog mongodb hackerrank zoominfo okta samsara alphasense cloudsek dunnhumby duolingo fivetran fourkites freshprints instawork flexport jumio mixpanel roku singleStore sumologic thetradedesk toast truecaller zenoti".split(" ");
export function eligible(board, job) {
  if (!boards.includes(board) || !/^\d+$/.test(String(job.id)) || String(job.id)==="7723230003") return;
  const t=job.title, location=job.location?.name||"";
  if (!/\b(india|bengaluru|bangalore|hyderabad|mumbai|pune|delhi|gurugram|chennai|noida|worldwide)\b/i.test(location)) return;
  if (!/\b(ai|ml|aiml|machine learning|genai|computer vision|deep learning|llms?|nlp|artificial intelligence)\b/i.test(t)) return;
  if (!/\b(intern(ship)?|new grad|graduate|junior|entry.level|fresher|trainee|associate|engineer i)\b/i.test(t)) return;
  if (/\b(senior|sr|ii|iii|lead|principal|sales|manager|staff|marketing|phd)\b/i.test(t)) return;
  return true;
}
export function rank(board, job) {
  if(!eligible(board,job))return;
  const t=job.title;
  const desc=(job.content||"").replace(/&lt;.*?&gt;|<[^>]*>/g," ");
  if (/\b([2-9]|\d\d)\+? years? (of )?(professional |relevant |industry )?experience/i.test(desc)) return;
  const hits=(desc.match(/\b(python|tensorflow|opencv|keras|yolo|rag|langgraph|fastapi|llms?|computer vision|machine learning|deep learning|postgresql|docker)\b/gi)||[]).map(x=>x.toLowerCase());
  const score=new Set(hits).size;
  if(score>=3) return {board,id:job.id,title:t,score,url:'https://job-boards.greenhouse.io/embed/job_app?for='+board+'&token='+job.id};
}
export async function fill(page,job,profile) {
  if(page.url()!==job.url) return 'redirect';
  const text=await page.locator('body').innerText();
  if(!text.includes(job.title))return 'title mismatch';
  if(/verify (you|your)|security code|verification code|captcha|one.time pass/i.test(text))return 'verification required';
  for(const key of ['first_name','last_name','email','phone']){
    const f=page.locator('input#'+key);
    if(await f.count()===1 && await f.isVisible() && !await f.inputValue() && profile[key]){
      if(page.url()!==job.url)return 'redirect';
      await f.fill(profile[key]);
    }
  }
  return 'review required';
}




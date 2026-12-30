const recipient = 'sharvilvichare2704@gmail.com';
const zone = 'Asia/Kolkata';
const companies = 'enterpret stripe rubrik groww databricks cloudflare deliveroo zscaler twilio coinbase coursera reddit gitlab airbnb'.split(' ');

function install() {
  const previous = ScriptApp.getProjectTriggers().filter(t => t.getHandlerFunction()==='digest');
  ScriptApp.newTrigger('digest').timeBased().inTimezone(zone).atHour(9).nearMinute(0).everyDays(1).create();
  previous.forEach(t=>ScriptApp.deleteTrigger(t));
}

function rank(company,j) {
  const t=j.title, l=j.location.name;
  if (String(j.id)==='7723230003' || !/^https:\/\//.test(j.absolute_url)) return;
  if (!/\b(india|bengaluru|bangalore|pune|mumbai|hyderabad|chennai|noida|delhi|gurugram|gurgaon|worldwide)\b/i.test(l)) return;
  if (!/\b(ai|ml|aiml|genai|machine learning|computer vision|deep learning|llms?|artificial intelligence|nlp)\b/i.test(t)) return;
  if (/\b(senior|sr|lead|staff|principal|manager|director|sales|marketing|ii|iii|iv|architect)\b/i.test(t)) return;
  const desc=(j.content||'').replace(/&lt;.*?&gt;|<[^>]*>|&nbsp;/gi,' ').replace(/\s+/g,' ');
  const intern=/\bintern(ship)?\b/i.test(t);
  const junior=/\b(graduate|new grad|junior|entry.level|fresher|trainee|associate|i|1)\b/i.test(t);
  if (!intern && !/engineer|scientist|developer/i.test(t)) return;
  if (/\b([3-9]|\d{2})\+? years? (of )?(relevant |industry |professional |work )?experience/i.test(desc)) return;
  const hits=['Python','TensorFlow','OpenCV','Keras','YOLO','RAG','LangGraph','FastAPI','LLM','computer vision','machine learning','deep learning','PostgreSQL','Docker'].filter(s=>new RegExp('\\b'+s+'s?\\b','i').test(t+' '+desc));
  if(hits.length<2) return;
  return {key:company+':'+j.id,score:hits.length+(intern?10:junior?7:0),text:[company+' | '+t,l,hits.join(', '),intern||junior?'Check start date and 2027 eligibility':'Check required experience',j.absolute_url].join('\n')};
}

function digest() {
  const lock=LockService.getScriptLock();
  if(!lock.tryLock(5000)) return;
  try {
    const props=PropertiesService.getScriptProperties();
    const today=Utilities.formatDate(new Date(),zone,'yyyy-MM-dd');
    if(props.getProperty('sent')===today) return;
    const seen=JSON.parse(props.getProperty('seen')||'[]'), rows=[], failed=[];
    for(const company of companies){
      try {
        const result=UrlFetchApp.fetch('https://boards-api.greenhouse.io/v1/boards/'+company+'/jobs?content=true',{muteHttpExceptions:true});
        for(const job of JSON.parse(result.getContentText()).jobs){
          const r=rank(company,job);
          if(r && !seen.includes(r.key)) rows.push(r);
        }
      }catch(e){failed.push(company);}
    }
    const best=rows.sort((a,b)=>b.score-a.score).slice(0,10);
    const body=['AI/ML shortlist for '+today,'Recommendations only. No applications submitted.',...best.map(r=>r.text),
      best.length<5?'Fewer than five new matches found.':'',
      failed.length?'Unavailable boards: '+failed.join(', '):'All boards checked.'].filter(Boolean).join('\n\n');
    MailApp.sendEmail(recipient,'AI/ML openings | '+today+' | '+best.length+' new',body);
    props.setProperties({sent:today,seen:JSON.stringify(seen.concat(best.map(r=>r.key)).slice(-200))});
  }finally{lock.releaseLock();}
}

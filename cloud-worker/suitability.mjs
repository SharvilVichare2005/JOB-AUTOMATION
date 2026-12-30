export function suitable(job){
 const text=(job.content||'').replace(/&lt;.*?&gt;|<[^>]*>|&nbsp;/gi,' ').replace(/\s+/g,' ');
 if(!/\b(intern(ship)?|junior|graduate|entry.level|fresher|trainee|engineer i)\b/i.test(job.title))return false;
 if(!/\b(engineer|research|scientist|developer|intern(ship)?)\b/i.test(job.title))return false;
 if(/\b(sales|product management|marketing|phd|postdoctoral|mba|graduate student|master.s)\b/i.test(job.title+' '+text))return false;
 if(/\b[1-9]\d*(?:\s*[-–+]\s*\d*)?\s*(?:years?|yrs?)\b|graduat\w*.{0,30}202[0-6]|must have graduated|production experience required/i.test(text))return false;
 return /\b(python|tensorflow|opencv|langgraph|yolo|rag)\b/i.test(text);
}


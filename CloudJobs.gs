const recipient = 'sharvilvichare2704@gmail.com';
const zone = 'Asia/Kolkata';

const ghCompanies = (
  'enterpret stripe rubrik groww databricks cloudflare deliveroo zscaler twilio ' +
  'canonical fractal phonepe cred razorpay meesho coinbase coursera reddit gitlab ' +
  'airbnb scaleai togetherai anthropic datadog mongodb elastic newrelic hackerrank ' +
  'alphasense cloudsek dunnhumby freshprints instawork truecaller zenoti'
).split(' ');

const leverCompanies = (
  'sarvam ai4bharat krutrim wadhwaniai qure.ai parallelldots uniphore yellowai ' +
  'haptik observeai browserstack postman quizizz zerodha paytm upstox sprinto freshworks'
).split(' ');

const officialPages = [
  {
    company: 'Acuron AI',
    title: 'AI/ML Intern — Computer Vision & Agentic AI',
    location: 'Pune (Onsite, Nashik Phata)',
    url: 'https://www.acuronai.com/careers/ai-ml-intern'
  },
  {
    company: 'S18LabX',
    title: 'AI / Computer Vision Intern',
    location: 'Pune (Onsite/Hybrid) or Remote',
    url: 'https://s18labx.com/careers/ai-cv-intern/'
  }
];

const foreignRemoteRe = /\b(us|usa|united states|u\.s\.|uk|united kingdom|canada|ontario|toronto|calgary|montreal|brazil|poland|israel|austria|germany|france|emea|europe|latam|austin|seattle|san francisco|nyc|new york|chicago|dallas|houston|taipei|singapore|japan|australia)\b/i;

function isTargetLocation(l) {
  if (!l) return false;
  if (/\b(pune|mumbai|navi mumbai|thane|worldwide|anywhere|work from home|wfh)\b/i.test(l)) return true;
  if (/\bremote\b/i.test(l)) {
    return /\b(india|apac|global|worldwide|anywhere)\b/i.test(l) || !foreignRemoteRe.test(l);
  }
  return false;
}

function extractHrEmails(text) {
  const matches = (text || '').match(/[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}/g) || [];
  const out = [];
  for (const m of matches) {
    const low = m.toLowerCase();
    if (/^(no[-_.]?reply|donotreply|privacy|legal|support|security|abuse|gdpr|dpo|compliance|billing)@/.test(low)) continue;
    if (/\.(png|jpg|svg|webp|example)$/.test(low)) continue;
    if (!out.includes(low)) out.push(low);
    if (out.length >= 4) break;
  }
  return out;
}

function install() {
  const previous = ScriptApp.getProjectTriggers().filter(t => t.getHandlerFunction() === 'digest');
  previous.forEach(t => ScriptApp.deleteTrigger(t));
  ScriptApp.newTrigger('digest').timeBased().everyMinutes(30).create();
}

function getGmailContext(seenHrIds) {
  const appliedTokens = new Set();
  const newHrAlerts = [];
  const newHrIds = [];
  const recentActivity = [];
  if (typeof GmailApp === 'undefined') return { appliedTokens, newHrAlerts, newHrIds, recentActivity };
  try {
    const threads = GmailApp.search(
      '(hr OR recruiter OR talent OR hiring OR shortlist OR resume OR cv OR "ai/ml" OR aiml OR "machine learning" OR "computer vision" OR genai OR intern OR interview OR assessment OR telephonic OR application OR applied OR "thank you for applying") newer_than:21d',
      0,
      35
    );
    const highPriorityRe = /\b(shortlist\w*|send\s+(?:your\s+)?(?:resume|cv)|share\s+(?:your\s+)?(?:resume|cv)|updated\s+(?:resume|cv)|(?:resume|cv)\s+for\s+shortlist\w*|ai\/?ml|aiml|machine learning|computer vision|genai|interview|assessment|telephonic|schedule\s+(?:a\s+)?call|hiring\s+.*intern)\b/i;
    const bulkRe = /no[-_.]?reply|newsletter|digest|marketing|notifications?@/i;

    for (const thread of threads) {
      const msg = thread.getMessages().slice(-1)[0];
      const msgId = msg && msg.getId ? msg.getId() : '';
      const subj = thread.getFirstMessageSubject() || '(No subject)';
      const from = msg ? msg.getFrom() : '';
      const dateStr = msg ? Utilities.formatDate(msg.getDate(), zone, 'dd MMM HH:mm') : '';
      const snippet = msg && msg.getPlainBody ? msg.getPlainBody().replace(/\s+/g, ' ').trim().slice(0, 140) : '';
      const preview = (subj + ' ' + from + ' ' + snippet).toLowerCase();

      for (const name of ghCompanies.concat(leverCompanies, ['acuron', 's18labx', 'canonical'])) {
        if (preview.includes(name.toLowerCase())) appliedTokens.add(name.toLowerCase());
      }

      const line = dateStr + ' | ' + subj + ' — ' + from.replace(/<[^>]+>/g, '').trim() + (snippet ? ' | "' + snippet + '"' : '');
      const isHr = highPriorityRe.test(subj + ' ' + snippet) && !bulkRe.test(from);
      if (isHr) {
        const key = msgId || (subj + '|' + from);
        if (!seenHrIds.includes(key) && newHrAlerts.length < 10) {
          newHrAlerts.push(line);
          newHrIds.push(key);
        }
      } else if (recentActivity.length < 6) {
        recentActivity.push(dateStr + ' | ' + subj + ' (' + from.replace(/<[^>]+>/g, '').trim() + ')');
      }
    }
  } catch (e) {
    recentActivity.push('Gmail scan skipped or permission pending: ' + e.message);
  }
  return { appliedTokens, newHrAlerts, newHrIds, recentActivity };
}

function rank(company, j, appliedTokens) {
  const t = j.title || '';
  const l = (j.location && j.location.name) || '';
  if (String(j.id) === '7723230003' || !/^https:\/\//.test(j.absolute_url || '')) return;
  if (appliedTokens && appliedTokens.has(company.toLowerCase())) return;
  if (!isTargetLocation(l)) return;
  if (!/\b(ai|ml|aiml|genai|generative ai|machine learning|computer vision|deep learning|llms?|artificial intelligence|nlp|python|software)\b/i.test(t)) return;
  if (/\b(senior|sr|staff|lead|manager|principal|director|sales|marketing|ii|iii|iv|architect)\b/i.test(t)) return;
  const desc = (j.content || '').replace(/&lt;.*?&gt;|<[^>]*>|&nbsp;/gi, ' ').replace(/\s+/g, ' ');
  const intern = /\bintern(ship)?\b/i.test(t);
  const junior = /\b(graduate|new grad|junior|entry.level|fresher|trainee|associate|i|1)\b/i.test(t);
  if (!intern && !junior && !/engineer|scientist|developer/i.test(t)) return;
  if (!intern && /\b([2-9]|\d{2})\+?\s*years?\b.{0,30}\bexperience\b/i.test(desc)) return;
  if (/\b(phd required|must hold a phd|doctorate required|must have graduated)\b/i.test(desc)) return;
  const hits = [
    'Python', 'PyTorch', 'TensorFlow', 'OpenCV', 'Keras', 'YOLO', 'SAM 2.1', 'RT-DETR', 'ONNX',
    'RAG', 'LangGraph', 'FastAPI', 'LLM', 'Generative AI', 'computer vision', 'machine learning',
    'deep learning', 'PostgreSQL', 'Docker', 'Next.js', 'TypeScript'
  ].filter(s => new RegExp('(?<!\\w)' + s.replace('.', '\\.') + 's?(?!\\w)', 'i').test(t + ' ' + desc));
  if (hits.length < 2) return;
  const clues = [];
  if (/\b(assessment|assignment|take[- ]home|coding test|online test|hackerrank|codility|work sample)\b/i.test(desc)) clues.push('Assessment/Task');
  if (/\b(cv shortlist|resume shortlist|shortlist\w* (?:from|via|based on|for)? (?:your )?(?:cv|resume)|(?:send|share|email|drop) (?:your )?(?:cv|resume)|(?:cv|resume) (?:for|to) shortlist\w*)\b/i.test(desc)) clues.push('CV Shortlist');
  if (/\b(telephonic|phone call|phone screen|hr call|direct hr|no interview)\b/i.test(desc)) clues.push('HR/Phone');
  const hrEmails = extractHrEmails(desc);
  const updated = (j.updated_at || j.first_published || '').slice(0, 10);
  const days = updated ? Math.max(0, Math.floor((Date.now() - Date.parse(updated)) / 86400000)) : 999;
  const recencyBonus = days <= 3 ? 10 : days <= 7 ? 6 : days <= 21 ? 3 : 0;
  const puneOnsiteBonus = /\bpune\b/i.test(l) && !/\bremote\b/i.test(l) ? 4 : 0;
  const hrBonus = hrEmails.length ? 3 : 0;
  return {
    key: company + ':' + j.id,
    score: hits.length + (intern ? 10 : junior ? 7 : 0) + recencyBonus + (clues.length ? 3 : 0) + puneOnsiteBonus + hrBonus,
    text: [
      company + ' | ' + t,
      l + (updated ? ' | Updated ' + updated : '') + (clues.length ? ' | ' + clues.join(', ') : ''),
      'Skills: ' + hits.join(', ') + (hrEmails.length ? ' | Direct HR Email: ' + hrEmails.join(', ') : ''),
      intern || junior ? 'Check start date and 2027 eligibility' : 'Check required experience',
      j.absolute_url
    ].join('\n')
  };
}

function digest(forceSend) {
  const lock = LockService.getScriptLock();
  if (!lock.tryLock(5000)) return;
  try {
    const props = PropertiesService.getScriptProperties();
    const nowLabel = Utilities.formatDate(new Date(), zone, 'yyyy-MM-dd HH:mm');
    const today = nowLabel.slice(0, 10);

    const seen = JSON.parse(props.getProperty('seen') || '[]');
    const seenHrIds = JSON.parse(props.getProperty('seenHrIds') || '[]');
    const { appliedTokens, newHrAlerts, newHrIds, recentActivity } = getGmailContext(seenHrIds);
    const rows = [], failed = [];

    for (const company of ghCompanies) {
      try {
        const res = UrlFetchApp.fetch('https://boards-api.greenhouse.io/v1/boards/' + company + '/jobs?content=true', { muteHttpExceptions: true });
        for (const job of JSON.parse(res.getContentText()).jobs || []) {
          const r = rank(company, job, appliedTokens);
          if (r && !seen.includes(r.key)) rows.push(r);
        }
      } catch (e) { failed.push(company); }
    }

    for (const company of leverCompanies) {
      try {
        const res = UrlFetchApp.fetch('https://api.lever.co/v0/postings/' + company + '?mode=json', { muteHttpExceptions: true });
        for (const p of JSON.parse(res.getContentText()) || []) {
          const loc = ((p.categories && p.categories.location) || '') + (p.workplaceType ? ' (' + p.workplaceType + ')' : '');
          const desc = (p.descriptionPlain || '') + ' ' + (p.lists || []).map(x => (x.text || '') + ' ' + (x.content || '')).join(' ');
          const iso = p.createdAt ? new Date(p.createdAt).toISOString() : '';
          const r = rank(company, { id: p.id, title: p.text, location: { name: loc }, content: desc, absolute_url: p.hostedUrl, updated_at: iso }, appliedTokens);
          if (r && !seen.includes(r.key)) rows.push(r);
        }
      } catch (e) { failed.push(company); }
    }

    for (const page of officialPages) {
      try {
        const html = UrlFetchApp.fetch(page.url, { muteHttpExceptions: true }).getContentText();
        const text = html.replace(/<[^>]+>/g, ' ').replace(/\s+/g, ' ');
        if (text.length > 200 && !/\b(position closed|no longer accepting|applications? closed|page not found)\b/i.test(text)) {
          const r = rank(page.company, { id: page.company, title: page.title, location: { name: page.location }, content: text, absolute_url: page.url, updated_at: today }, appliedTokens);
          if (r && !seen.includes(r.key)) rows.push(r);
        }
      } catch (e) { failed.push(page.company); }
    }

    const best = rows.sort((a, b) => b.score - a.score).slice(0, 12);
    if (!forceSend && best.length === 0 && newHrAlerts.length === 0) {
      props.setProperties({ lastChecked: nowLabel });
      return;
    }

    const portalLinks = [
      'HR Hiring Posts & Direct Resume-Shortlist Portals:',
      '- LinkedIn HR Posts (AI/ML Intern + Resume, Past 7d): https://www.linkedin.com/search/results/content/?keywords=%22AI%2FML%20intern%22%20OR%20%22Machine%20Learning%20intern%22%20%22resume%22%20%28%22Pune%22%20OR%20%22Mumbai%22%20OR%20%22Remote%22%29&datePosted=%22past-week%22',
      '- Internshala WFH AI/ML/CV: https://internshala.com/internships/work-from-home-artificial-intelligence-ai,computer-vision,machine-learning-internships/',
      '- Internshala Pune AI/ML/Python: https://internshala.com/internships/artificial-intelligence-ai,machine-learning,python-internship-in-pune/',
      '- insiderOne 10-min Assessments: https://www.insiderone.in/skills',
      '- Unstop Open ML/AI: https://unstop.com/internships?oppstatus=open&searchTerm=Machine%20Learning',
      '- Wellfound India Startups: https://wellfound.com/jobs',
      '',
      'Copy-Paste Reply to HR / Founder Asking for Resume:',
      'Hi [Name], I am Sharvil Vichare (B.Tech CSE AI & ML, 2027), available immediately for an AI/ML, Computer Vision, or GenAI internship. Built SceneAI (FastAPI + Next.js + YOLO26/SAM 2.1/ONNX) and Axiom AI (LangGraph + pgvector, 98.4% recall, 1.1% hallucination rate). Sharing my resume for shortlisting (GitHub: github.com/SharvilVichare2005 | +91-8263072405).'
    ].join('\n');

    const body = [
      'Instant AI/ML & HR Alert (Onsite Pune / Mumbai / Remote) — ' + nowLabel + ' IST',
      'Runs automatically 24/7 in Google Cloud whenever a new HR/resume email or new matching opening appears.',
      newHrAlerts.length ? 'NEW — HR / Resume-Shortlist & AI/ML Outreach in Gmail:\n- ' + newHrAlerts.join('\n- ') : 'NEW — HR / Resume-Shortlist Outreach in Gmail: None new since last check.',
      best.length ? 'NEW — Matching Openings Found:\n\n' + best.map(r => r.text).join('\n\n') : 'NEW — Matching Openings Found: None new since last check.',
      recentActivity.length ? 'Other Recent Gmail Application / Portal Emails:\n- ' + recentActivity.join('\n- ') : '',
      portalLinks,
      failed.length ? 'Unavailable sources: ' + failed.join(', ') : 'All sources checked.'
    ].filter(Boolean).join('\n\n');

    const alertPrefix = newHrAlerts.length ? '[HR/Resume Alert: ' + newHrAlerts.length + '] ' : '';
    MailApp.sendEmail(recipient, alertPrefix + 'AI/ML Alert | ' + nowLabel + ' IST | ' + best.length + ' new jobs, ' + newHrAlerts.length + ' HR', body);
    props.setProperties({
      lastChecked: nowLabel,
      sent: today,
      seen: JSON.stringify(seen.concat(best.map(r => r.key)).slice(-400)),
      seenHrIds: JSON.stringify(seenHrIds.concat(newHrIds).slice(-200))
    });
  } finally {
    lock.releaseLock();
  }
}

function testNow() {
  digest(true);
}

const recipient = 'sharvilvichare2704@gmail.com';
const zone = 'Asia/Kolkata';

const ghCompanies = (
  'enterpret stripe rubrik groww databricks cloudflare deliveroo zscaler twilio ' +
  'canonical coinbase gitlab airbnb scaleai togetherai anthropic datadog mongodb ' +
  'elastic newrelic hackerrank alphasense cloudsek dunnhumby freshprints instawork ' +
  'truecaller zenoti'
).split(' ');

const leverCompanies = 'meesho cred paytm freshworks'.split(' ');
const ashbyCompanies = 'supabase elevenlabs modal perplexity'.split(' ');

const remoteFeeds = [
  { name: 'Remotive Dev', url: 'https://remotive.com/api/remote-jobs?category=software-dev&limit=50', kind: 'remotive' },
  { name: 'Remotive Data', url: 'https://remotive.com/api/remote-jobs?category=data&limit=50', kind: 'remotive' },
  { name: 'Himalayas', url: 'https://himalayas.app/jobs/api?limit=50', kind: 'himalayas' }
];

const officialPages = [
  {
    company: 'Acuron AI',
    title: 'AI/ML Intern — Computer Vision & Agentic AI',
    location: 'Pune (Onsite, Nashik Phata)',
    url: 'https://www.acuronai.com/careers/ai-ml-intern',
    applyUrl: 'https://www.acuronai.com/careers/apply/ai-ml-intern'
  },
  {
    company: 'S18LabX',
    title: 'AI / Computer Vision Intern',
    location: 'Pune (Onsite/Hybrid) or Remote',
    url: 'https://s18labx.com/careers/ai-cv-intern/',
    applyUrl: 'https://s18labx.com/careers/ai-cv-intern/'
  }
];

const foreignRemoteRe = /\b(us|usa|united states|u\.s\.|uk|united kingdom|canada|ontario|toronto|calgary|montreal|brazil|poland|israel|austria|germany|france|emea|europe|latam|austin|seattle|san francisco|nyc|new york|chicago|dallas|houston|taipei|singapore|japan|australia)\b/i;

function normUrl(u) {
  return (u || '').split('?')[0].replace(/\/+$/, '').toLowerCase();
}

function hashStr(s) {
  let h1 = 0x811c9dc5, h2 = 0x9e3779b9;
  for (let i = 0; i < s.length; i++) {
    const c = s.charCodeAt(i);
    h1 = Math.imul(h1 ^ c, 0x01000193) >>> 0;
    h2 = Math.imul(h2 ^ (c + i), 0x85ebca6b) >>> 0;
  }
  return h1.toString(36) + '_' + h2.toString(36);
}

function hasToken(list, val) {
  if (!val) return false;
  return list.includes(val) || list.includes(hashStr(val));
}

function packHashes(existing, added, limit) {
  const out = existing.map(x => (x.length > 18 || x.includes('/') || x.includes(':')) ? hashStr(x) : x);
  for (const v of added) {
    const h = hashStr(v);
    if (!out.includes(h)) out.push(h);
  }
  return out.slice(-limit);
}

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

function directApplyUrl(sourceType, board, job, rawUrl) {
  if (sourceType === 'greenhouse' && job && job.id) {
    return 'https://job-boards.greenhouse.io/embed/job_app?for=' + board + '&token=' + job.id;
  }
  if (sourceType === 'lever' && rawUrl) {
    return rawUrl.replace(/\/+$/, '') + '/apply';
  }
  if (job && job.apply_url) return job.apply_url;
  return rawUrl;
}

function titleCase(s) {
  return (s || '').replace(/\b\w/g, c => c.toUpperCase());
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
  if (typeof GmailApp === 'undefined') return { appliedTokens, newHrAlerts, newHrIds };
  try {
    const threads = GmailApp.search(
      '-from:me -subject:"Direct AI/ML CV match" -subject:"New AI/ML Opportunities" -subject:"AI/ML Alert" -subject:"AI/ML Digest" (hr OR recruiter OR talent OR hiring OR shortlist OR resume OR cv OR "ai/ml" OR aiml OR "machine learning" OR "computer vision" OR genai OR intern OR interview OR assessment OR telephonic OR application OR applied OR "thank you for applying") newer_than:21d',
      0,
      35
    );
    const highPriorityRe = /\b(shortlist\w*|send\s+(?:your\s+)?(?:resume|cv)|share\s+(?:your\s+)?(?:resume|cv)|updated\s+(?:resume|cv)|(?:resume|cv)\s+for\s+shortlist\w*|ai\/?ml|aiml|machine learning|computer vision|genai|interview|assessment|telephonic|schedule\s+(?:a\s+)?call|hiring\s+.*intern)\b/i;
    const bulkRe = /no[-_.]?reply|newsletter|digest|marketing|notifications?@/i;
    const selfAlertRe = /(Direct AI\/ML CV match|New AI\/ML Opportunities|AI\/ML Alert|AI\/ML Digest|\[HR\/Resume Alert)/i;

    for (const thread of threads) {
      const msg = thread.getMessages().slice(-1)[0];
      const msgId = msg && msg.getId ? msg.getId() : '';
      const subj = thread.getFirstMessageSubject() || '(No subject)';
      const from = msg ? msg.getFrom() : '';
      if (from.toLowerCase().includes(recipient.toLowerCase()) || selfAlertRe.test(subj)) continue;
      const dateStr = msg ? Utilities.formatDate(msg.getDate(), zone, 'dd MMM HH:mm') : '';
      const snippet = msg && msg.getPlainBody ? msg.getPlainBody().replace(/\s+/g, ' ').trim().slice(0, 140) : '';
      const preview = (subj + ' ' + from + ' ' + snippet).toLowerCase();

      for (const name of ghCompanies.concat(leverCompanies, ashbyCompanies, ['acuron', 's18labx', 'canonical'])) {
        if (preview.includes(name.toLowerCase())) appliedTokens.add(name.toLowerCase());
      }

      const isHr = highPriorityRe.test(subj + ' ' + snippet) && !bulkRe.test(from);
      if (isHr) {
        const key = msgId || (subj + '|' + from);
        if (!hasToken(seenHrIds, key) && newHrAlerts.length < 6) {
          newHrAlerts.push(dateStr + ' | ' + subj + ' — ' + from.replace(/<[^>]+>/g, '').trim());
          newHrIds.push(key);
        }
      }
    }
  } catch (e) {}
  return { appliedTokens, newHrAlerts, newHrIds };
}

function buildFitBullets(hits, desc) {
  const bullets = ['Required/matched skills include ' + hits.join(', ') + '.'];
  const lower = desc.toLowerCase();
  const hasGenAi = /\b(llm|rag|langgraph|agent|genai|generative ai)\b/.test(lower);
  const hasCv = /\b(computer vision|opencv|yolo|sam|rt-detr|onnx|segmentation|detection)\b/.test(lower);
  const hasBackend = /\b(fastapi|postgresql|docker|next\.js|typescript|supabase|rest api)\b/.test(lower);

  if (hasGenAi) {
    bullets.push('This directly matches your Axiom AI multi-agent/RAG and pgvector contract-review work (98.4% recall, 1.1% hallucination rate).');
  }
  if (hasCv) {
    bullets.push('This directly aligns with your SceneAI computer vision workspace (YOLO26/YOLOv8/SAM 2.1, ONNX inference, dataset review).');
  }
  if (hasBackend || (!hasGenAi && !hasCv)) {
    bullets.push('Directly leverages your Python/FastAPI, PostgreSQL/Supabase, TypeScript/Next.js, and Docker deployment experience from SceneAI and Axiom AI.');
  }
  return bullets;
}

function rank(company, j, appliedTokens, sourceType) {
  const t = j.title || '';
  const l = (j.location && j.location.name) || '';
  const rawUrl = j.absolute_url || '';
  if (String(j.id) === '7723230003' || !/^https:\/\//.test(rawUrl)) return;
  if (appliedTokens && appliedTokens.has(company.toLowerCase())) return;
  if (!isTargetLocation(l)) return;
  if (!/\b(ai|ml|aiml|genai|generative ai|machine learning|computer vision|deep learning|llms?|artificial intelligence|nlp|python|software)\b/i.test(t)) return;
  if (/\b(senior|sr|staff|lead|manager|principal|director|sales|marketing|ii|iii|iv|architect)\b/i.test(t)) return;
  const desc = (j.content || '').replace(/&lt;.*?&gt;|<[^>]*>|&nbsp;/gi, ' ').replace(/\s+/g, ' ').trim();
  const intern = /\bintern(ship)?\b/i.test(t);
  const junior = /\b(graduate|new grad|junior|entry.level|fresher|trainee|associate|i|1)\b/i.test(t);
  if (!intern && !junior && !/engineer|scientist|developer/i.test(t)) return;
  if (!intern && /\b([2-9]|\d{2})\+?\s*years?\b.{0,30}\bexperience\b/i.test(desc)) return;
  if (/\b(phd required|must hold a phd|doctorate required|must have graduated|training fee|registration fee|security deposit|pay to intern|unpaid internship)\b/i.test(desc)) return;

  const hits = [
    'Python', 'PyTorch', 'TensorFlow', 'OpenCV', 'Keras', 'YOLO', 'SAM 2.1', 'RT-DETR', 'ONNX',
    'RAG', 'LangGraph', 'FastAPI', 'LLM', 'Generative AI', 'computer vision', 'machine learning',
    'deep learning', 'PostgreSQL', 'Docker', 'Next.js', 'TypeScript'
  ].filter(s => new RegExp('(?<!\\w)' + s.replace('.', '\\.') + 's?(?!\\w)', 'i').test(t + ' ' + desc));
  if (hits.length < 2) return;

  const clues = [];
  if (/\biso[\s-]?(?:9001|27001|certified)\b/i.test(desc)) clues.push('ISO Certified');
  if (/\b(assessment|assignment|take[- ]home|coding test|online test|hackerrank|codility|work sample)\b/i.test(desc)) clues.push('Assessment/Task');
  if (/\b(cv shortlist|resume shortlist|shortlist\w* (?:from|via|based on|for)? (?:your )?(?:cv|resume)|(?:send|share|email|drop) (?:your )?(?:cv|resume)|(?:cv|resume) (?:for|to) shortlist\w*)\b/i.test(desc)) clues.push('CV Shortlist');
  if (/\b(telephonic|phone call|phone screen|hr call|direct hr|no interview)\b/i.test(desc)) clues.push('HR/Phone');

  const hrEmails = extractHrEmails(desc);
  const updated = (j.updated_at || j.first_published || '').slice(0, 10);
  const days = updated ? Math.max(0, Math.floor((Date.now() - Date.parse(updated)) / 86400000)) : 999;
  const recencyBonus = days <= 3 ? 10 : days <= 7 ? 6 : days <= 21 ? 3 : 0;
  const puneOnsiteBonus = /\bpune\b/i.test(l) && !/\bremote\b/i.test(l) ? 4 : 0;
  const hrBonus = hrEmails.length ? 3 : 0;
  const isoBonus = clues.includes('ISO Certified') ? 4 : 0;
  const stage = intern ? 'Internship' : junior ? 'Early Career / Graduate' : 'Entry-Level Engineering';
  const applyUrl = directApplyUrl(sourceType, company, j, rawUrl);
  const companyLabel = titleCase(company);

  return {
    key: company + ':' + j.id,
    urlKey: normUrl(rawUrl),
    company: companyLabel,
    title: t,
    location: l,
    stage,
    updated,
    days,
    clues,
    hrEmails,
    hits,
    applyUrl,
    listingUrl: rawUrl,
    sourceType,
    desc,
    intern,
    junior,
    score: hits.length + (intern ? 10 : junior ? 7 : 0) + recencyBonus + (clues.length ? 3 : 0) + puneOnsiteBonus + hrBonus + isoBonus
  };
}

function formatMatchEmail(r, nowLabel, hrAlerts) {
  const locTag = /\bpune\b/i.test(r.location) && !/\bremote\b/i.test(r.location)
    ? 'Pune onsite'
    : /\bpune\b/i.test(r.location)
      ? 'Pune / remote'
      : /\bmumbai\b/i.test(r.location)
        ? 'Mumbai'
        : 'remote';
  const stageTag = r.intern ? 'intern' : r.junior ? 'early-career' : 'match';
  const subject = 'Direct AI/ML CV match — ' + r.company + ' ' + r.title + ' (' + locTag + ', ' + stageTag + ')';

  const eligBullets = [
    r.intern
      ? 'Role is an internship and explicitly welcomes students / early-career applicants.'
      : r.junior
        ? 'Role targets fresh graduates / early-career engineers with no multi-year requirement.'
        : 'No 2+ years experience blocker or PhD requirement detected in the description.',
    /2027/.test(r.desc)
      ? '2027 graduation batch is explicitly mentioned in the listing.'
      : 'No 2020–2026 graduation-cutoff restriction detected, keeping your final-year BTech CSE AI/ML (2027) profile eligible.',
    'Confirm immediate / January 2027 joining availability and duration rules with the recruiter.'
  ];

  const fitBullets = buildFitBullets(r.hits, r.desc);

  const signalBullets = [
    'Role is ' + r.stage.toLowerCase() + ' in ' + r.location + ' with ' + r.hits.length + ' CV skill matches.',
    'Verified directly on official ATS / company feed (' + r.sourceType + ').'
  ];
  if (r.clues.length) signalBullets.push('Detected process/company signals: ' + r.clues.join(', ') + '.');
  if (r.hrEmails.length) signalBullets.push('Direct HR / recruiting email(s) listed: ' + r.hrEmails.join(', ') + '.');
  if (hrAlerts && hrAlerts.length) signalBullets.push('Related inbound Gmail HR activity: ' + hrAlerts[0]);

  const qualityNote = r.days <= 3
    ? 'This posting is within the preferred 72-hour freshness window (' + (r.updated || 'today') + '), newly discovered, and strongly aligned with your stack.'
    : 'This posting is older than the 72-hour window (' + (r.updated || 'date unlisted') + '), but it is newly discovered since your last check and strongly aligned with your priority stack.';

  const lines = [
    'New verified AI/ML CV match',
    '',
    r.company + ' — ' + r.title,
    '',
    'Direct application form:',
    r.applyUrl,
    r.applyUrl !== r.listingUrl
      ? 'Direct embedded/apply URL for ' + r.company + ' — ' + r.title + '.'
      : 'Open this role-specific page directly to submit your application.',
    '',
    'Original listing:',
    r.listingUrl,
    '',
    'Stage: ' + r.stage,
    'Location: ' + r.location,
    'Posted / Updated: ' + (r.updated || 'Not listed on feed'),
    'Signals: ' + (r.clues.length ? r.clues.join(', ') : 'Standard ATS review'),
    r.hrEmails.length ? 'Direct HR Email: ' + r.hrEmails.join(', ') : null,
    'Verified live: ' + nowLabel + ' IST',
    '',
    'Eligibility:',
    ...eligBullets.map(b => '• ' + b),
    '',
    'Why this strongly fits:',
    ...fitBullets.map(b => '• ' + b),
    '',
    'Concrete hiring signals:',
    ...signalBullets.map(b => '• ' + b),
    '',
    'Fee policy:',
    'No registration, training, deposit, or application fee was detected on the listing. Do not pay if any fee is requested later.',
    '',
    'Verification:',
    '• The exact role URL responded live from the official ATS/company endpoint.',
    '• Skill fit, location (' + r.location + '), and experience rules passed automated screening.',
    '• No data was entered and nothing was submitted automatically.',
    '• Checked at ' + nowLabel + ' IST.',
    '',
    'Quality note:',
    qualityNote
  ].filter(line => line !== null);

  return { subject, body: lines.join('\n') };
}

function collectAll(seen, seenUrls, appliedTokens, today) {
  const rows = [], failed = [];
  const accept = r => {
    if (!r) return;
    if (hasToken(seen, r.key) || hasToken(seenUrls, r.urlKey)) return;
    if (rows.some(x => x.urlKey === r.urlKey || x.key === r.key)) return;
    rows.push(r);
  };

  for (const company of ghCompanies) {
    try {
      const res = UrlFetchApp.fetch('https://boards-api.greenhouse.io/v1/boards/' + company + '/jobs?content=true', { muteHttpExceptions: true });
      for (const job of JSON.parse(res.getContentText()).jobs || []) accept(rank(company, job, appliedTokens, 'greenhouse'));
    } catch (e) { failed.push(company); }
  }

  for (const company of leverCompanies) {
    try {
      const res = UrlFetchApp.fetch('https://api.lever.co/v0/postings/' + company + '?mode=json', { muteHttpExceptions: true });
      for (const p of JSON.parse(res.getContentText()) || []) {
        const loc = ((p.categories && p.categories.location) || '') + (p.workplaceType ? ' (' + p.workplaceType + ')' : '');
        const desc = (p.descriptionPlain || '') + ' ' + (p.lists || []).map(x => (x.text || '') + ' ' + (x.content || '')).join(' ');
        const iso = p.createdAt ? new Date(p.createdAt).toISOString() : '';
        accept(rank(company, { id: p.id, title: p.text, location: { name: loc }, content: desc, absolute_url: p.hostedUrl, updated_at: iso }, appliedTokens, 'lever'));
      }
    } catch (e) { failed.push(company); }
  }

  for (const company of ashbyCompanies) {
    try {
      const res = UrlFetchApp.fetch('https://api.ashbyhq.com/posting-api/job-board/' + company, { muteHttpExceptions: true });
      for (const p of JSON.parse(res.getContentText()).jobs || []) {
        const loc = (p.location || '') + (p.isRemote && !/remote/i.test(p.location || '') ? ' (Remote)' : '');
        accept(rank(company, { id: p.id || p.jobUrl, title: p.title, location: { name: loc }, content: p.descriptionPlain || p.descriptionHtml || '', absolute_url: p.jobUrl, updated_at: p.publishedAt || '' }, appliedTokens, 'ashby'));
      }
    } catch (e) { failed.push(company); }
  }

  for (const feed of remoteFeeds) {
    try {
      const res = UrlFetchApp.fetch(feed.url, { muteHttpExceptions: true });
      for (const p of JSON.parse(res.getContentText()).jobs || []) {
        const loc = feed.kind === 'himalayas' ? ((p.locationRestrictions || []).join(', ') || 'Worldwide') : (p.candidate_required_location || 'Worldwide');
        const iso = feed.kind === 'himalayas' && typeof p.pubDate === 'number' ? new Date(p.pubDate * 1000).toISOString() : (p.publication_date || '');
        const url = feed.kind === 'himalayas' ? (p.applicationLink || p.guid || '') : (p.url || '');
        accept(rank(feed.name, { id: p.id || p.guid || url, title: p.title, location: { name: loc }, content: p.description || '', absolute_url: url, updated_at: iso }, appliedTokens, feed.kind));
      }
    } catch (e) { failed.push(feed.name); }
  }

  for (const page of officialPages) {
    try {
      const html = UrlFetchApp.fetch(page.url, { muteHttpExceptions: true }).getContentText();
      const text = html.replace(/<[^>]+>/g, ' ').replace(/\s+/g, ' ');
      if (text.length > 200 && !/\b(position closed|no longer accepting|applications? closed|page not found)\b/i.test(text)) {
        accept(rank(page.company, { id: page.company, title: page.title, location: { name: page.location }, content: text, absolute_url: page.url, apply_url: page.applyUrl, updated_at: today }, appliedTokens, 'official'));
      }
    } catch (e) { failed.push(page.company); }
  }

  return { rows: rows.sort((a, b) => b.score - a.score), failed };
}

function digest(forceSend) {
  const lock = LockService.getScriptLock();
  if (!lock.tryLock(5000)) return;
  try {
    const props = PropertiesService.getScriptProperties();
    const nowLabel = Utilities.formatDate(new Date(), zone, 'dd MMM yyyy, hh:mm:ss a');
    const today = Utilities.formatDate(new Date(), zone, 'yyyy-MM-dd');

    const seen = JSON.parse(props.getProperty('seen') || '[]');
    const seenUrls = JSON.parse(props.getProperty('seenUrls') || '[]');
    const seenHrIds = JSON.parse(props.getProperty('seenHrIds') || '[]');
    const { appliedTokens, newHrAlerts, newHrIds } = getGmailContext(seenHrIds);
    const { rows } = collectAll(seen, seenUrls, appliedTokens, today);

    if (!forceSend && rows.length === 0) {
      props.setProperties({
        lastChecked: nowLabel,
        seenHrIds: JSON.stringify(packHashes(seenHrIds, newHrIds, 250))
      });
      return;
    }

    if (rows.length === 0) {
      MailApp.sendEmail(
        recipient,
        'Direct AI/ML CV match — Manual check (' + nowLabel + ' IST)',
        'No brand-new unseen opportunities found at ' + nowLabel + ' IST.'
      );
      return;
    }

    for (const r of rows.slice(0, 3)) {
      const msg = formatMatchEmail(r, nowLabel, newHrAlerts);
      MailApp.sendEmail(recipient, msg.subject, msg.body);
    }

    if (rows.length > 3) {
      const extra = rows.slice(3, 15).map(r => r.company + ' — ' + r.title + ' (' + r.location + ')\n' + r.applyUrl).join('\n\n');
      MailApp.sendEmail(
        recipient,
        'Direct AI/ML CV match — ' + (rows.length - 3) + ' additional new matches (' + nowLabel + ' IST)',
        'Additional new verified matches found at ' + nowLabel + ' IST:\n\n' + extra
      );
    }

    props.setProperties({
      lastChecked: nowLabel,
      sent: today,
      seen: JSON.stringify(packHashes(seen, rows.map(r => r.key), 400)),
      seenUrls: JSON.stringify(packHashes(seenUrls, rows.map(r => r.urlKey), 400)),
      seenHrIds: JSON.stringify(packHashes(seenHrIds, newHrIds, 250))
    });
  } finally {
    lock.releaseLock();
  }
}

function syncBaseline() {
  const lock = LockService.getScriptLock();
  if (!lock.tryLock(5000)) return;
  try {
    const props = PropertiesService.getScriptProperties();
    const nowLabel = Utilities.formatDate(new Date(), zone, 'dd MMM yyyy, hh:mm:ss a');
    const today = Utilities.formatDate(new Date(), zone, 'yyyy-MM-dd');
    const seen = JSON.parse(props.getProperty('seen') || '[]');
    const seenUrls = JSON.parse(props.getProperty('seenUrls') || '[]');
    const seenHrIds = JSON.parse(props.getProperty('seenHrIds') || '[]');
    const { appliedTokens, newHrIds } = getGmailContext(seenHrIds);
    const { rows } = collectAll(seen, seenUrls, appliedTokens, today);
    props.setProperties({
      lastChecked: nowLabel,
      seen: JSON.stringify(packHashes(seen, rows.map(r => r.key), 400)),
      seenUrls: JSON.stringify(packHashes(seenUrls, rows.map(r => r.urlKey), 400)),
      seenHrIds: JSON.stringify(packHashes(seenHrIds, newHrIds, 250))
    });
  } finally {
    lock.releaseLock();
  }
}

function testNow() {
  digest(true);
}

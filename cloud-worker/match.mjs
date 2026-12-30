export const boards = "enterpret stripe rubrik groww databricks cloudflare deliveroo zscaler twilio coinbase coursera reddit gitlab airbnb canonical fractal phonepe cred razorpay meesho towerresearchcapital gleanwork scaleai harnessinc netskope togetherai anthropic yugabyte elastic newrelic datadog mongodb hackerrank zoominfo okta samsara alphasense cloudsek dunnhumby duolingo fivetran fourkites freshprints instawork flexport jumio mixpanel roku singleStore sumologic thetradedesk toast truecaller zenoti".split(" ");

const FOREIGN_REMOTE_RE = /\b(us|usa|united states|u\.s\.|uk|united kingdom|canada|ontario|toronto|calgary|montreal|brazil|poland|israel|austria|germany|france|emea|europe|latam|austin|seattle|san francisco|nyc|new york|chicago|dallas|houston|taipei|singapore)\b/i;

export function isTargetLocation(location, { allIndia = false } = {}) {
  if (!location) return false;
  if (/\b(pune|mumbai|navi mumbai|thane|worldwide|anywhere|work from home|wfh)\b/i.test(location)) return true;
  if (/\bremote\b/i.test(location)) {
    return /\b(india|apac|global|worldwide|anywhere)\b/i.test(location) || !FOREIGN_REMOTE_RE.test(location);
  }
  if (allIndia) {
    return /\b(india|bengaluru|bangalore|hyderabad|delhi|gurugram|chennai|noida)\b/i.test(location);
  }
  return false;
}

export function extractProcessClues(text) {
  const clues = [];
  if (/\b(assessment|assignment|take[- ]home|coding test|online test|hackerrank|codility|testgorilla|work sample)\b/i.test(text)) {
    clues.push('assessment');
  }
  if (/\b(cv shortlist|resume shortlist|shortlist(?:ed|ing)?\s+(?:from|via|based on)\s+(?:cv|resume)|portfolio review)\b/i.test(text)) {
    clues.push('cv_shortlist');
  }
  if (/\b(telephonic|phone call|phone screen|hr call|direct hr|no interview)\b/i.test(text)) {
    clues.push('hr_phone');
  }
  return clues;
}

export function eligible(board, job, options) {
  if (!boards.includes(board) || !/^\d+$/.test(String(job.id)) || String(job.id) === "7723230003") return;
  const t = job.title, location = job.location?.name || "";
  if (!isTargetLocation(location, options)) return;
  if (!/\b(ai|ml|aiml|machine learning|genai|generative ai|computer vision|deep learning|llms?|nlp|artificial intelligence|python|software)\b/i.test(t)) return;
  if (!/\b(intern(ship)?|new grad|graduate|junior|entry.level|fresher|trainee|associate|engineer i)\b/i.test(t)) return;
  if (/\b(senior|sr|ii|iii|lead|principal|sales|manager|staff|marketing|phd)\b/i.test(t)) return;
  return true;
}

export function rank(board, job, options) {
  if (!eligible(board, job, options)) return;
  const t = job.title;
  const desc = (job.content || "").replace(/&lt;.*?&gt;|<[^>]*>/g, " ");
  if (/\b([2-9]|\d\d)\+? years? (of )?(professional |relevant |industry |work )?experience/i.test(desc)) return;
  const hits = (desc.match(/\b(python|tensorflow|opencv|keras|yolo|rag|langgraph|fastapi|llms?|computer vision|machine learning|deep learning|postgresql|docker|sam|onnx|supabase|next\.js|typescript)\b/gi) || []).map(x => x.toLowerCase());
  const score = new Set(hits).size;
  if (score >= 3) {
    const updatedAt = (job.updated_at || job.first_published || "").slice(0, 10) || null;
    const processClues = extractProcessClues(desc);
    return {
      board,
      id: job.id,
      title: t,
      location: job.location?.name || "",
      updatedAt,
      processClues,
      score,
      url: 'https://job-boards.greenhouse.io/embed/job_app?for=' + board + '&token=' + job.id,
    };
  }
}

export async function fill(page, job, profile) {
  if (page.url() !== job.url) return 'redirect';
  const text = await page.locator('body').innerText();
  if (!text.includes(job.title)) return 'title mismatch';
  if (/verify (you|your)|security code|verification code|captcha|one.time pass/i.test(text)) return 'verification required';
  for (const key of ['first_name', 'last_name', 'email', 'phone']) {
    const f = page.locator('input#' + key);
    if (await f.count() === 1 && await f.isVisible() && !await f.inputValue() && profile[key]) {
      if (page.url() !== job.url) return 'redirect';
      await f.fill(profile[key]);
    }
  }
  return 'review required';
}

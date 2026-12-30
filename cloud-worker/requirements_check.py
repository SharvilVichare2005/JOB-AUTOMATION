import re,html
from check_live import jobs
for b,rs in jobs.items():
 for j in rs or []:
  if j['id'] in [7580532003,8878948002,8258587,8940982002,7847134003]:
   d=re.sub('<[^>]*>',' ',html.unescape(j['content']))
   print(b,j['title'],re.findall(r'.{0,35}(?:years|graduate|2027|PhD|minimum of).{0,62}',d,re.I)[:4])

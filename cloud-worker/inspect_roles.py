from check_live import jobs
import re,html
for b,ls in jobs.items():
 for j in ls or []:
  t=j['title']
  if re.search(r'India|Bangalore|Bengaluru|Hyderabad|Mumbai|Pune|Delhi|Gurugram|Chennai|Noida|Worldwide',j['location']['name'],re.I) and re.search(r'\b(?:AI|ML|Machine Learning|GenAI|computer vision|applied scientist|data scientist|intern|new grad)\b',t,re.I) and not re.search(r'Senior|manager|staff|principal|lead|director|sales|marketing',t,re.I):
   d=re.sub('<[^>]+>',' ',html.unescape(j['content']))
   print(b,j['id'],t,re.findall(r'.{0,10}\d\+? years.{0,24}',d,re.I)[:1])

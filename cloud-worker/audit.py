import re
from check_live import jobs
for b,rows in jobs.items():
 for j in rows or []:
  t=j['title']
  if re.search(r'India|Bangalore|Bengaluru|Mumbai|Pune|Hyderabad|Chennai|Gurugram|Delhi',j['location']['name'],re.I) and re.search(r'\bAI\b|\bML\b|machine learning|computer vision|intern\b|new grad|data scien',t,re.I) and not re.search(r'senior|staff|principal|lead|manager|director|architect|sales',t,re.I):
   print(b,t,j['id'])

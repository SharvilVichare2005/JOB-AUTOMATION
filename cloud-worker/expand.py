import concurrent.futures,json,urllib.request,re
sources={'lever':'sarvam ai4bharat meesho cred razorpay groww quizizz zerodha olacabs dunzo observeai uniphore yellowai haptik krutrim paytm upstox postman sprinto browserstack blueyonder mojocare wadhwaniai parallelldots scaleai velocitai ikrusher cognite freshworks clark ai21 qure.ai highlevel almabase confluent'.split(),'greenhouse':'symphonyai alphagrep towerresearchcapital gleantest gleanwork glean thoughtspot cohesion cohesity scaleai foursquare inshorts moglix phonepe slice cred chargebee harnessinc netskope plivo coursera ai2inc allenai zeta dream11 apolloio fractal rubric replit togetherai anthropic deepmind xai groq perplexityai notion nuro whatfix redis yugabyte rapid7 elastic newrelic datadog canonical mongodb cockroachlabs nvidia sentinelone grafanalabs remote hackerrank zoominfo okta samsara'.split()}
def pull(pair):
 k,b=pair
 try:
  url='https://api.lever.co/v0/postings/'+b+'?mode=json' if k=='lever' else 'https://boards-api.greenhouse.io/v1/boards/'+b+'/jobs'
  r=json.load(urllib.request.urlopen(url,timeout=9))
  rows=[(j['text'],j['categories'].get('location',''),j['hostedUrl']) for j in r] if k=='lever' else [(j['title'],j['location']['name'],j['absolute_url']) for j in r['jobs']]
  return [x for x in rows if re.search('India|Bengaluru|Bangalore|Pune|Hyderabad|Mumbai|Gurugram|Chennai|Noida|Delhi|Gurgaon',x[1],re.I)]
 except Exception:return []
pairs=[(k,b) for k in sources for b in sources[k]]
with concurrent.futures.ThreadPoolExecutor(10) as pool:
 for (k,b),rows in zip(pairs,pool.map(pull,pairs)):
  if rows:print(k,b,len(rows))
  for t,l,u in rows:
   if re.search('intern|graduate|junior|trainee|engineer I$',t,re.I) and re.search(r'\bAI\b|\bML\b|machine learning|data scien|computer vision|artificial intelligence|genai',t,re.I):print(t,l,u)

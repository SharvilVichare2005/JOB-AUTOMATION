import urllib.request,json,re,concurrent.futures
def check(b):
 try:
  base='https://boards-api.greenhouse.io/v1/boards/'+b
  jobs=json.load(urllib.request.urlopen(base+'/jobs',timeout=7))['jobs']
  india=[j for j in jobs if re.search(r'\b(India|Bengaluru|Pune|Hyderabad|Mumbai|Bangalore|Gurgaon|Gurugram|Chennai|Noida|Delhi)\b',j['location']['name'],re.I)]
  if india:
   print(b,json.load(urllib.request.urlopen(base,timeout=6))['name'],len(india),[j['title'] for j in india if re.search(r'intern\b|graduate|junior',j['title'],re.I)][:3])
 except Exception:pass
with concurrent.futures.ThreadPoolExecutor(8) as pool:
 list(pool.map(check,'alphasense courseracareers akamai arcesium axtria archer bayzat bazaarvoice block braze cloudsek clearscore cloudera criteo crowdstrike docusign dropbox duolingo dunnhumby exadel experian fivetran flexport fourkites freshprints gojek highspot hubspot impact inflection instawork intuit jumio kaleyra klaviyo lucidity medianet mixpanel moloco navan newtonschool nutanix opentable pagerduty paypal pinecone platformatio podiumn postgres prometheus quora redpanda rippling roku samsara saaslabs sentinelone servicenow sigmainc singleStore sixsense smartbear snyk soundhound spotify sprinklr squarespace sumologic targeting targetingtechnologies tekion thetradedesk thoughtworks toast tripadvisor truecaller unity varonis vercel vimeo walmart wayfair webflow wework wix workato zapier zenoti zomato'.split()))

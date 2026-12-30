import json, urllib.request, concurrent.futures, subprocess
boards=json.loads(subprocess.check_output(['node','--input-type=module','-e',"import {boards} from './match.mjs';console.log(JSON.stringify(boards))"]))
def get(board):
    try:
        with urllib.request.urlopen('https://boards-api.greenhouse.io/v1/boards/'+board+'/jobs?content=true',timeout=20) as r:
            return json.load(r)['jobs']
    except Exception:
        return None
with concurrent.futures.ThreadPoolExecutor(6) as pool:
    jobs=dict(zip(boards,pool.map(get,boards)))
print('Boards reached:',sum(v is not None for v in jobs.values()),'Listings:',sum(len(v or []) for v in jobs.values()))
subprocess.run(['node','--input-type=module','-e',"""import {rank} from './match.mjs';import fs from 'node:fs';const data=JSON.parse(fs.readFileSync(0,'utf8'));const matches=Object.entries(data).flatMap(([b,jobs])=>(jobs||[]).map(j=>rank(b,j)).filter(Boolean));console.log('Qualified:',matches.length,matches.slice(0,5).map(j=>j.title))"""],input=json.dumps(jobs).encode(),check=True)

"""Real BDIS growth transitions. Run against the isolated course fixture only."""
import sys,json,csv,subprocess,threading
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from urllib.request import Request,urlopen
from urllib.error import HTTPError
from datetime import datetime
phase=sys.argv[1]
assert phase in ('before','after')
state=Path('/tmp/bdis-perf-gr-labword-'+phase)
run=int(sys.argv[2])
conf=state/'data'/str(run)
assert (state/'mysql.sock').is_socket()
mysql=['mysql','--no-defaults','--socket='+str(state/'mysql.sock'),'-uroot','-BN','bdis_perf_gr']
def sql(s):
 return subprocess.check_output(mysql+['-e',s],text=True).strip()
assert sql("select count(*) from flyway_schema_history where success=1")=='78'
def call(path,token=None,body=None,method='PUT'):
 req=Request('http://127.0.0.1:18087/api/'+path,data=json.dumps(body or {}).encode(),headers={'Content-Type':'application/json'},method=method)
 if token:req.add_header('Authorization','Bearer '+token)
 try:
  with urlopen(req,timeout=20) as r:return r.status,json.load(r)
 except HTTPError as e:return e.code,json.load(e)
def fixture(i):
 return next(csv.reader((conf/f'user-{i}.csv').open()))
c,r,pw,_,species=fixture(1)
def login(u):
 status,b=call('auth/sessions',None,dict(username=u,password=pw),'POST')
 assert status==200,(status,b.get('code'))
 return b['data']['accessToken']
user,ra,rb=map(login,[c,r,fixture(2)[1]])
def create():
 batch=int(next(rows)[3][3:])
 status,b=call('growth-records',user,dict(batchId=batch,speciesId=int(species),plantHeight=24,remark='GR concurrency'),'POST')
 assert status==200,(status,b.get('code'))
 return int(b['data']['id'])
def op(i,a):
 actor={'submit':user,'approve':ra,'reject':rb}[a]
 s,b=call(f'growth-records/{i}/{a}',actor,{'comment':'check'} if a!='submit' else {})
 return [a,s,b.get('code')]
def snap(i):
 return sql(f"""SELECT review_status,
 (select group_concat(review_action order by id) from herb_growth_review_record where growth_record_id={i}),
 (select group_concat(event_type order by id) from herb_growth_trace_event where record_id={i})
 FROM herb_growth_record WHERE id={i}""").split('\t')
failed=0
def check(label,i,res,ok):
 global failed
 print(json.dumps(dict(time=datetime.now().astimezone().isoformat(),case=label,id=i,responses=res,db=snap(i),passed=ok)),flush=True)
 failed+=int(not ok)
rows=csv.reader((conf/'user-1.csv').open())
for bug in [10,11]:
 for attempt in range(3):
  i=create()
  if bug==10:assert op(i,'submit')[1]==200
  actions=['approve','reject'] if bug==10 else ['submit','submit']
  barrier=threading.Barrier(2)
  def worker(a):
   barrier.wait(timeout=5)
   return op(i,a)
  with ThreadPoolExecutor(2) as ex:res=list(ex.map(worker,actions))
  status,hist,events=snap(i)
  expected={'approved':('submit,approve','created,submitted,approved'),'rejected':('submit,reject','created,submitted,rejected'),'submitted':('submit','created,submitted')}
  ok=sorted((s,code) for _,s,code in res)==[(200,'SUCCESS'),(409,'CONFLICT')] and status in (['approved','rejected'] if bug==10 else ['submitted']) and (hist,events)==expected[status]
  check('#'+str(bug),i,res,ok)
i=create()
res=[op(i,a) for a in ['submit','submit','reject','submit','approve','approve']]
check('sequence',i,res,[r[1] for r in res]==[200,409,200,200,200,409] and snap(i)==['approved','submit,reject,resubmit,approve','created,submitted,rejected,resubmitted,approved'])
sys.exit(int(failed>0))


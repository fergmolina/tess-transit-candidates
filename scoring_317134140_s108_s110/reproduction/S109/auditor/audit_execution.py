"""Auditor orchestration only: one unchanged scorer invocation, no extra photometric analysis."""
from pathlib import Path
import datetime,hashlib,json,os,subprocess,sys,traceback,urllib.request
R=Path('/Users/fernando/Desktop/NASA');A=R/'results/reproduction_317134140_S109_auditor'
plan=json.loads((A/'audit_plan.json').read_text());tmp=Path(plan['temp_directory']);py=tmp/'venv/bin/python'
now=lambda:datetime.datetime.now(datetime.timezone.utc).isoformat()
def dump(path,x):
 with Path(path).open('x') as f:json.dump(x,f,indent=2);f.write('\n')
def ledger(x):
 with (A/'attempts.jsonl').open('a') as f:f.write(json.dumps(x)+'\n')
def run(label,cmd):
 logfile=A/(label+'.log');assert not logfile.exists(),f'Refusing repeated {label}'
 rec=dict(label=label,command=list(map(str,cmd)),start_utc=now(),status='started');dump(A/(label+'_start.json'),rec);ledger(rec)
 env=os.environ.copy();env.update(plan['run_plan']['safety_env'])
 with logfile.open('x') as f:
  f.write(json.dumps(rec)+'\n');f.flush()
  p=subprocess.run(list(map(str,cmd)),cwd=R,env=env,stdout=f,stderr=subprocess.STDOUT)
  rec.update(end_utc=now(),exit_code=p.returncode,status='completed');f.write('\n'+json.dumps(rec)+'\n')
 dump(A/(label+'_finish.json'),rec);ledger(rec);print(json.dumps(rec));return p.returncode
stage=sys.argv[1]
if stage=='env_create':sys.exit(run(stage,[plan['base_python'],'-B','-m','venv',tmp/'venv']))
if stage in ['env_install','env_install_retry']:
 sys.exit(run(stage,[py,'-I','-B','-m','pip','--disable-pip-version-check','--cache-dir',tmp/'pip_cache','install','--index-url','https://pypi.org/simple','--retries','0','--timeout','25','-r',A/'requirements_requested.txt']))
if stage in ['download1','download2']:
 n=int(stage[-1]);dl=plan['download_plan'];dest=A/('lc' if n==1 else 'lc_attempt2')/dl['filename'];dest.parent.mkdir(exist_ok=False)
 rec=dict(label=stage,attempt=n,start_utc=now(),url=dl['url'],destination=str(dest),status='started');dump(A/(stage+'_start.json'),rec);ledger(rec)
 try:
  req=urllib.request.Request(dl['url'],headers={'User-Agent':'Codex-S109-reproduction-audit'})
  with urllib.request.urlopen(req,timeout=45) as response:
   rec.update(http_status=response.status,final_url=response.url,headers=dict(response.headers.items()))
   with dest.open('xb') as f:
    while True:
     chunk=response.read(1024*1024)
     if not chunk:break
     f.write(chunk)
  rec.update(bytes=dest.stat().st_size,sha256=hashlib.sha256(dest.read_bytes()).hexdigest())
  rec['hash_matches_record']=rec['sha256']==dl['expected_sha256'];rec['size_matches_record']=rec['bytes']==dl['expected_size']
  if not rec['hash_matches_record'] or not rec['size_matches_record']:raise RuntimeError('Downloaded bytes do not match record; STOP')
  rec['status']='success';dump(A/'input_choice.json',{'file':str(dest),'source':'auditor independent MAST download','download_attempt':n,'sha256':rec['sha256'],'chosen_utc':now()})
 except Exception as e:
  rec.update(status='failed',exception=repr(e),traceback=traceback.format_exc())
  if dest.exists():rec.update(partial_bytes=dest.stat().st_size,partial_sha256=hashlib.sha256(dest.read_bytes()).hexdigest())
 finally:
  rec['end_utc']=now();dump(A/(stage+'.json'),rec);ledger(rec)
 print(json.dumps({k:v for k,v in rec.items() if k not in ['traceback','headers']},indent=2));sys.exit(0 if rec['status']=='success' else 1)
if stage=='inventory':
 code='import sys,platform,importlib.metadata,json;print(json.dumps(dict(python=platform.python_version(),executable=sys.executable,packages={d.metadata["Name"]:d.version for d in importlib.metadata.distributions()}),indent=2))'
 p=subprocess.run([str(py),'-I','-B','-c',code],capture_output=True,text=True,check=True);inv=json.loads(p.stdout)
 assert inv['python']==plan['python_version']
 assert all(inv['packages'][k]==v for k,v in plan['requirements'].items())
 dump(A/'environment_fresh.json',inv)
 p=subprocess.run([str(py),'-I','-B','-m','pip','freeze','--all','--disable-pip-version-check'],capture_output=True,text=True,check=True)
 with (A/'requirements_fresh.txt').open('x') as f:f.write(p.stdout)
 print(json.dumps(inv,indent=2));sys.exit(0)
if stage=='score':
 inv=json.loads((A/'environment_fresh.json').read_text());choice=json.loads((A/'input_choice.json').read_text());lc=Path(choice['file']);bad=[]
 for p,meta in plan['protected_inputs_before'].items():
  if hashlib.sha256((R/p).read_bytes()).hexdigest()!=meta['sha256']:bad.append(p)
 dump(A/'protected_inputs_before_score.json',{'checked_utc':now(),'mismatches':bad})
 assert not bad,bad
 assert hashlib.sha256(lc.read_bytes()).hexdigest()==plan['download_plan']['expected_sha256']
 assert not (A/'result_S109.json').exists()
 sys.exit(run('scorer',[py,'-I','-B',R/'scripts/prereg_spoc_317134140.py','--config',R/'configs/conformance/317134140_spoc_S109.json','--lc',lc,'--out',A/'result_S109.json']))
if stage=='validate':
 choice=json.loads((A/'input_choice.json').read_text());assert (A/'scorer_finish.json').exists()
 sys.exit(run('validator',[py,'-I','-B',R/'scripts/validate_nonclock_inputs.py','--lock',R/'configs/conformance/LOCK_2026-10-24_317134140.json','--stage','result','--config',R/'configs/conformance/317134140_spoc_S109.json','--selection',R/'results/selection_records/317134140/S109/sel_20261204T214453Z.json','--acquisition',R/'results/test_317134140/S109/acquisition_S109.json','--lc',choice['file'],'--result',A/'result_S109.json']))
raise SystemExit('unknown stage')

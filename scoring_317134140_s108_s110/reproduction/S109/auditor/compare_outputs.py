from pathlib import Path
import json,hashlib,datetime,stat
R=Path('/Users/fernando/Desktop/NASA');A=R/'results/reproduction_317134140_S109_auditor';O=R/'results/test_317134140/S109'
o=json.loads((O/'result_S109.json').read_text());a=json.loads((A/'result_S109.json').read_text())
def walk(x,p=''):
 if isinstance(x,dict):
  for k,v in x.items():yield from walk(v,p+'/'+k)
 elif isinstance(x,list) and x:
  for i,v in enumerate(x):yield from walk(v,p+'/'+str(i))
 else:yield p,x
ol=dict(walk(o));al=dict(walk(a));rows=[]
for p in sorted(set(ol)|set(al)):
 x,y=ol.get(p),al.get(p);r=dict(path=p,record_present=p in ol,reproduction_present=p in al,record=x,reproduction=y,equal=(p in ol and p in al and type(x)==type(y) and x==y))
 if type(x) in [int,float] and type(y) in [int,float]:r['difference']=y-x
 rows.append(r)
cs={'comparison_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'top_level_fields':len(o),'top_level_key_sets_equal':o.keys()==a.keys(),'top_level_comparison':{k:type(o.get(k))==type(a.get(k)) and o.get(k)==a.get(k) for k in sorted(set(o)|set(a))},'leaf_comparison':rows,'differing_leaves':[r for r in rows if not r['equal']],'byte_identical':(O/'result_S109.json').read_bytes()==(A/'result_S109.json').read_bytes(),'record_sha256':hashlib.sha256((O/'result_S109.json').read_bytes()).hexdigest(),'reproduction_sha256':hashlib.sha256((A/'result_S109.json').read_bytes()).hexdigest()}
with (A/'comparison.json').open('x') as f:json.dump(cs,f,indent=2);f.write('\n')
plan=json.loads((A/'audit_plan.json').read_text());after={};bad=[]
for p,old in plan['protected_inputs_before'].items():
 q=R/p;new={'sha256':hashlib.sha256(q.read_bytes()).hexdigest(),'size':q.stat().st_size,'mtime_ns':q.stat().st_mtime_ns,'mode':oct(stat.S_IMODE(q.stat().st_mode))};after[p]=new
 if new!=old:bad.append(p)
with (A/'protected_inputs_after.json').open('x') as f:json.dump({'checked_utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'files':after,'mismatches':bad},f,indent=2);f.write('\n')
print(json.dumps({k:v for k,v in cs.items() if k!='leaf_comparison'},indent=2));print('Leaves',len(rows),'equal',sum(r['equal'] for r in rows));print('Protected file changes',bad)
print((A/'scorer.log').read_text());print((A/'validator.log').read_text())

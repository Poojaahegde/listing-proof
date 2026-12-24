from pathlib import Path
import numpy as np, json,csv
D=Path(__file__).parent
rows=json.loads((D/'cases.json').read_text())
a=np.load(D/'features.npz')
y=np.array([r['label'] for r in rows])
def ix(split,layout='grouped'):
 return np.array([i for i,r in enumerate(rows) if r['split']==split and r['layout']==layout])
p,o=ix('paired'),ix('ordinary')
for i,j in zip(ix('test'),ix('test','mixed')):
 assert sorted(rows[i]['source'].splitlines())==sorted(rows[j]['source'].splitlines()) and rows[i]['claim']==rows[j]['claim']
for r in rows:
 target=next(w for w in r['claim'].split() if w in ['A','B','C'])
 fact=next(l for l in r['source'].splitlines() if l.startswith(target) and 'reference' not in l)
 assert r['label']==(2 if 'blue' in fact or 'capacity' in fact else 1 if any(t in fact for t in ['| no ','excluded','unavailable']) else 0)
assert np.array_equal(y[p],y[o])
print('training tokens',a['length'][p].sum(),a['length'][o].sum())
x=a['x'].astype(float)
x=x/np.linalg.norm(x,axis=1,keepdims=True)
z=a['z'].astype(float)
zero=np.zeros((x.shape[1],3))
result=[];pred={};weights={}
def fit(w,idx,steps,seed):
 rng=np.random.default_rng(seed)
 m=np.zeros_like(w);v=m.copy()
 for t in range(1,steps+1):
  b=rng.choice(idx,12,replace=False)
  l=z[b]+x[b]@w
  q=np.exp(l-l.max(axis=1,keepdims=True));q/=q.sum(axis=1,keepdims=True)
  g=x[b].T@(q-np.eye(3)[y[b]])/12
  m=.9*m+.1*g;v=.999*v+.001*g*g
  w=w-.025*(m/(1-.9**t))/(np.sqrt(v/(1-.999**t))+1e-8)
 return w
def score(name,w):
 pred[name]=(z+x@w).argmax(axis=1)
 weights[name]=w
 for split,layout in [('test','mixed'),('test','grouped'),('venue','grouped')]:
  b=ix(split,layout)
  for family in ['all']+sorted({rows[i]['family'] for i in b}):
   j=[i for i in b if family=='all' or rows[i]['family']==family]
   t=y[j];v=pred[name][j]
   r=[name,split,layout,family,len(j),sum(t==v),sum((v==0)&(t!=0)),sum(v==0),sum((v==1)&(t==1))]
   result.append(r)
   if family=='all' and (name=='base' or layout=='grouped'):print(*r)
score('base',zero)
for seed in [11,22,33]:
 for arm in ['ordinary','paired']:
  w=fit(zero,ix(arm),120,seed)
  score(f'{arm}{seed}',w)
  score(f'{arm}{seed}_adapt',fit(w,ix('adapt'),40,seed+100))
with open(D/'metrics.csv','w') as f:
 c=csv.writer(f);c.writerow('run split layout family n correct false_approvals approvals contradictions_detected'.split());c.writerows(result)
with open(D/'predictions.csv','w') as f:
 c=csv.writer(f);c.writerow(['case_index','label',*pred]);c.writerows(zip(range(len(y)),y,*pred.values()))
np.savez_compressed(D/'heads.npz',**weights)

# Exploratory matched approval count and adaptation-only reference after inspecting primary results.
for seed in [11,22,33]:
 weights['venue_only'+str(seed)]=fit(zero,ix('adapt'),40,seed+100)
with open(D/'matched.csv','w') as f:
 c=csv.writer(f);c.writerow(['run','layout','false_in_top32','correct_argmax'])
 for name,w in weights.items():
  for layout in (['mixed','grouped'] if name=='base' else ['grouped']):
   b=ix('test',layout)
   l=z[b]+x[b]@w
   margin=l[:,0]-l[:,1:].max(axis=1)
   top=np.argsort(-margin+np.random.default_rng(51).uniform(0,1e-10,len(b)))[:32]
   out=[name,layout,sum(y[b[top]]!=0),sum(l.argmax(axis=1)==y[b])]
   print(*out);c.writerow(out)

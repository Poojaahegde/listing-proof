import json, random, time
from pathlib import Path
import numpy as np
D=Path(__file__).parent
rows=[]
def make(split,families,style):
 for i,pair in enumerate(families.split(',')):
  name,feature=pair.split('/')
  for j in range(4):
   for y in range(3):
    k=j if split!='ordinary' else j+4*y
    rng=random.Random(100*i+k)
    v=rng.sample(list('ABC'),3)
    # Three variants differ in whether a feature is present, absent or unspecified.
    facts=[]
    for a in 'ABC':
     state=v.index(a)
     entry=[feature+' included','no '+feature,'color blue'][state]
     if style==1: entry=['comes with '+feature,feature+' excluded','finish blue'][state]
     if style==2: entry=[feature+' available',feature+' unavailable','capacity 80'][state]
     facts.append([a+' | '+entry,a+' | reference '+str(rng.randrange(100,999))])
    rng.shuffle(facts)
    if j%2: facts=[f[::-1] for f in facts]
    target=v[y]
    claim=[f'{name} {target} includes {feature}.',f'The {target} version of the {name} comes with {feature}.',f'{name} room {target} offers {feature}.'][style]
    for layout in (['mixed','grouped'] if split=='test' else ['grouped']):
     lines=sum(facts,[]) if layout=='grouped' else [f[t] for t in range(2) for f in facts]
     rows.append(dict(split=split,family=name,case=j,label=y,layout=layout,source='\n'.join(lines),claim=claim))
train='phone/charger,watch/timer,radio/antenna,tablet/stylus,monitor/stand,router/cable'
make('test','tent/rainfly,kayak/paddle,violin/bow,desk/drawer,stroller/canopy,suitcase/lock,tripod/level,helmet/visor',1)
for arm in ['paired','ordinary']: make(arm,train,0)
make('adapt','gallery/projector,studio/microphone',2)
make('venue','theater/piano,museum/podium,library/whiteboard,hotel/screen',2)
(D/'cases.json').write_text(json.dumps(rows,indent=2))
if __name__=='__main__':
 import mlx.core as mx
 from mlx_lm import load
 from huggingface_hub import snapshot_download
 model,t=load(snapshot_download('mlx-community/Qwen2.5-3B-Instruct-4bit',revision='4f83f8f146fdf28b512a06562b671d7af4fab457',local_files_only=True))
 ids=[t.encode(str(i),add_special_tokens=False)[0] for i in range(3)]
 X=[];Z=[];lens=[]
 start=time.time()
 for i,r in enumerate(rows):
  prompt='Check the claim against the facts for the named variant only. Reply with one digit: 0 supported, 1 explicitly contradicted, 2 insufficient evidence.\n'+r['source']+'\nClaim: '+r['claim']
  tok=t.apply_chat_template([dict(role='user',content=prompt)],add_generation_prompt=True,tokenize=False)
  tokens=t.encode(tok,add_special_tokens=False);lens.append(len(tokens))
  h=model.model(mx.array([tokens]))[:,-1,:]
  logits=model.model.embed_tokens.as_linear(h) if model.args.tie_word_embeddings else model.lm_head(h)
  X.append(np.asarray(h[0].astype(mx.float32)));Z.append(np.asarray(logits[0,ids].astype(mx.float32)))
  if i%48==0:print(i,round(time.time()-start),flush=True)
 np.savez_compressed(D/'features.npz',x=X,z=Z,length=lens)


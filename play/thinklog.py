"""Turn the saved transcripts into readable logs. usage: thinklog.py STATE_DIR"""
import json,sys,os,glob
D=sys.argv[1]; O=D+'/thinking'; os.makedirs(O,exist_ok=True)
for i,r in enumerate(json.load(open(D+'/truth.json'))['rows']):
    c=r['code']; L=[f"# Lock {c}: what Opus 5.6 thought and did\n\nCopied word for word from the saved transcript. It saw only joint torques. Sensor tables are shortened here; the full ones are in ../log_{c}.jsonl. Some thinking blocks come out of the Claude program blank, so this is not every thought.\n"]; n=dict(think=0,empty=0,text=0,calls=0)
    F=sorted(f for f in glob.glob(f'{D}/agent_{c}/stream*.jsonl'))
    T=[]
    for k,f in enumerate(F):
        if k: L.append('\n---\n*Cut off here by the account usage limit, then resumed in the same conversation.*\n\n---\n')
        for l in open(f):
            if not l.strip(): continue
            m=json.loads(l)
            if m['type'] not in('assistant','user') or not isinstance(m['message']['content'],list): continue
            if m['message'].get('model')=='<synthetic>': continue      # a notice from the Claude program, not Opus
            for x in m['message']['content']:
                t=x['type']
                keep={k:v for k,v in x.items() if k in('type','text','thinking','name','input','content')}; T.append(dict(part=k+1,who='opus' if m['type']=='assistant' else 'machine',**keep))
                if t=='thinking':
                    if x.get('thinking','').strip(): n['think']+=1; L.append('**Thinking:**\n\n'+x['thinking'].strip()+'\n')
                    else: n['empty']+=1
                elif t=='redacted_thinking': n['empty']+=1
                elif t=='text' and m['type']=='assistant': n['text']+=1; L.append('**Says:** '+x['text'].strip()+'\n')
                elif t=='tool_use': n['calls']+=1; L.append(f"**Does:** `{x['name'].split('__')[-1]}` "+(x['input'].get('explanation') or json.dumps(x['input']))+'\n')
                elif t=='tool_result':
                    q=x['content']; q=q if isinstance(q,str) else ' '.join(y.get('text','') for y in q); q=json.loads(q)['result'] if q.startswith('{"result"') else q; w=q.split('\n'); L.append(f"**Gets back:** {w[0]}"+(f' ({len(w)-2} rows of torques)' if len(w)>2 else '')+'\n')
    z='\n'.join(json.dumps(x) for x in T); assert '@' not in z and '/home/' not in z and '/tmp/' not in z,'private detail'; open(f'{O}/transcript_{c}.jsonl','w').write(z+'\n')      # the whole exchange, full tables, no account or machine details
    s='\n'.join(L); assert '@' not in s,'possible email'; open(f'{O}/lock_{c}.md','w').write(s); print(c,n,len(s))

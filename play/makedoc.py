"""Build EVERYTHING.md: the story (doc_head.md) + the exact task text + all six thinking logs. Stops if a quote is not in the logs."""
import re,os,json
H=os.path.dirname(os.path.abspath(__file__)); R=H+'/..'; rd=lambda p:open(f'{R}/{p}').read()
t=rd('play/doc_head.md').replace('{{K5}}','78,396').replace('{{K6}}','751,140')
A=[('2','23b0c154','Lock A, test 2: opened on key 3'),('2','acecc4e0','Lock B, test 2: stayed shut'),('2','d24919ed','Lock C, test 2: stayed shut'),
   ('1','2ca2f635','Test 1: opened on key 1'),('1','96571a86','Test 1: opened on key 1'),('1','cdfc1721','Test 1: opened on key 2')]
logs={c:rd(f'results/blind{b}/thinking/lock_{c}.md') for b,c,_ in A}
n=lambda s:re.sub(r'\s+',' ',s).lower().rstrip('.'); every=n(' '.join(logs.values())+rd('play/resume.py').lower()); bad=[q for q in re.findall(r'\*"(.+?)"\*',t) if n(q) not in every]; assert not bad,bad
q=lambda s:'\n'.join('> '+l if l else '>' for l in s.strip().split('\n'))
t+='\n## 20. The exact task text Claude was given (test 2)\n\n'+q(rd('play/brief.md'))+'\n\nTest 1 used the same text with smaller numbers and without the friction, drift and shaft notes: `results/blind1/play_code/brief.md`.\n\n## 21. The exact tool descriptions (test 2)\n\n'
for nm,d in re.findall(r'def (\w+)\([^\n]*\)->str:\n    """(.+?)"""',rd('play/tools.py'),re.S): t+=f'- **`{nm}`**: {d}\n'
t+='\n## 22. What Claude thought and did, all six attempts\n\n**Thinking** is its private reasoning, **Says** is what it wrote out loud, **Does** is a tool call, **Gets back** is the reply. Several calls in a row were sent together. Positions and heights are in mm.\n'
for b,c,h in A:
    s=logs[c].split('\n',4)[4]; s=re.sub(r'\n\n(?=\*\*Gets back:\*\* push)','\n',s)
    t+=f'\n### {h} (`{c}`)\n\n'+s.strip()+'\n'
open(R+'/EVERYTHING.md','w').write(t); print(len(t),'characters,',len(t.split()),'words, quotes checked',len(re.findall(r'\*"(.+?)"\*',t)))

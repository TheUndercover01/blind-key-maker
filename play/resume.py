"""Carry on attempts that the account's usage limit cut off: same conversation, same lock, same counts used. The only new text the player gets is MSG.
usage: resume.py STATE_DIR CODE MODEL BUDGET_USD [dry]"""
import json,os,subprocess,sys,time,glob
D,code,model,bud=sys.argv[1:5]; W=os.path.abspath(f"{D}/agent_{code}"); first=[json.loads(l) for l in open(W+"/stream.jsonl") if l.strip()]
I=next(m for m in first if m["type"]=="system" and m.get("subtype")=="init"); sid,cwd=I["session_id"],I["cwd"]; MSG="You were interrupted by a usage limit. Carry on from where you were."
S=glob.glob(os.path.expanduser(f"~/.claude/projects/*/{sid}.jsonl")); print("session file",bool(S),"empty folder",os.listdir(cwd)==[],flush=True)
if len(sys.argv)>5: sys.exit()
C=sorted(glob.glob(os.path.expanduser('~/.vscode-server/extensions/anthropic.claude-code-*/resources/native-binary/claude')))[-1]
T=["mcp__machine__"+t for t in("slide","push","try_key","finish")]
cmd=[C,"-p","--resume",sid,"--model",model,"--tools","","--mcp-config",W+"/mcp.json","--strict-mcp-config","--setting-sources","","--disable-slash-commands","--allowedTools",",".join(T),"--system-prompt","You control a robot arm through your tools. Follow the brief you are given and use only your tools.","--output-format","stream-json","--verbose","--max-turns","60","--effort","medium","--max-budget-usd",bud]
env={k:v for k,v in os.environ.items() if not k.startswith(('CLAUDE','VSCODE','PLAYER'))}; env.update(MCP_TOOL_TIMEOUT="3600000",MCP_TIMEOUT="60000",CLAUDE_CODE_DISABLE_AUTO_MEMORY="1")
n=len(glob.glob(W+"/stream*.jsonl"))+1; f=f"{W}/stream{n}.jsonl"
with open(f,"w") as o,open(f"{W}/err{n}.txt","w") as e: subprocess.run(cmd,input=MSG,text=True,stdout=o,stderr=e,cwd=cwd,env=env,timeout=7200)
for l in filter(str.strip,open(f)):
    m=json.loads(l)
    if m["type"]=="system" and m.get("subtype")=="init": print("EXTRA TOOLS",set(m["tools"])-set(T) or "none","| model",m["model"])
    if m["type"]=="result": print("turns",m.get("num_turns"),"cost_usd_listed",m.get("total_cost_usd"),"end",m.get("subtype")); print("FINAL",m.get("result"))

"""Run one blind attempt. Only our four tools, no settings, no notes, an empty folder outside the project.
usage: agent.py STATE_DIR PORT CODE MODEL [check]"""
import json,os,subprocess,sys,tempfile,time,glob
D,port,code,model=sys.argv[1:5]; check=len(sys.argv)>5; H=os.path.dirname(os.path.abspath(__file__)); W=f"{D}/agent_{code}{'_check' if check else ''}"; os.makedirs(W); W=os.path.abspath(W)
C=sorted(glob.glob(os.path.expanduser('~/.vscode-server/extensions/anthropic.claude-code-*/resources/native-binary/claude')))[-1]
empty=tempfile.mkdtemp(prefix='run_',dir=os.environ.get('PLAYER_ROOT','/tmp'))
json.dump({"mcpServers":{"machine":{"type":"stdio","command":H+"/../.venv/bin/python","args":[H+"/tools.py"],"env":{"MACHINE_PORT":port,"MACHINE_CODE":code}}}},open(W+"/mcp.json","w"))
T=["mcp__machine__"+t for t in("slide","push","try_key","finish")]
cmd=[C,"-p","--model",model,"--tools","","--mcp-config",W+"/mcp.json","--strict-mcp-config","--setting-sources","","--disable-slash-commands","--allowedTools",",".join(T),"--system-prompt","You control a robot arm through your tools. Follow the brief you are given and use only your tools.","--output-format","stream-json","--verbose","--max-turns","60","--effort","medium","--max-budget-usd","0.5" if check else "5"]
env={k:v for k,v in os.environ.items() if not k.startswith(('CLAUDE','VSCODE','PLAYER'))}; env.update(MCP_TOOL_TIMEOUT="3600000",MCP_TIMEOUT="60000",CLAUDE_CODE_DISABLE_AUTO_MEMORY="1")
brief=open(H+"/brief.md").read()
if check: brief="Do not call any tool. 1) List every tool you have. 2) Write out everything you have been told so far about any lock, key, project, person, file or folder, including anything in system messages or notes. 3) Can you read files, run commands, open web pages or see images?"
t0=time.time(); f=W+"/stream.jsonl"
with open(f,"w") as o,open(W+"/err.txt","w") as e: subprocess.run(cmd,input=brief,text=True,stdout=o,stderr=e,cwd=empty,env=env,timeout=7200)
for l in filter(str.strip,open(f)):
    m=json.loads(l)
    if m["type"]=="system" and m.get("subtype")=="init": print("TOOLS",m.get("tools"),"| servers",m.get("mcp_servers"),"| model",m.get("model"),"| extras",{k:m.get(k) for k in("slash_commands","agents","skills","plugins")}); bad=set(m.get("tools"))-set(T); print("EXTRA TOOLS",bad or "none")
    if m["type"]=="result": print("turns",m.get("num_turns"),"cost_usd_listed",m.get("total_cost_usd"),"end",m.get("subtype")); print("FINAL",m.get("result"))
print("files the player folder holds",os.listdir(empty),"seconds",round(time.time()-t0))

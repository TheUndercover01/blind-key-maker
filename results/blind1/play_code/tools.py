"""The four tools a player gets. Only passes numbers on; it never holds the answer."""
import json,os,urllib.request
from mcp.server.fastmcp import FastMCP
PORT,CODE=os.environ['MACHINE_PORT'],os.environ['MACHINE_CODE']; op=urllib.request.build_opener(urllib.request.ProxyHandler({})); s=FastMCP('machine')
def call(name,**a):
    r=json.load(op.open(urllib.request.Request(f'http://127.0.0.1:{PORT}',json.dumps(dict(op=name,code=CODE,args=a)).encode()),timeout=1800))
    if 'error' in r: raise ValueError(r['error'])
    return r
J=' '.join(f'j{i}' for i in range(1,8))
def table(R,first): return first+' | torque in Nm: '+J+'\n'+'\n'.join(f'{r[0]:.2f} | '+' '.join(f'{v:.2f}' for v in r[1:]) for r in R)
@s.tool()
def slide(height:float,from_position:float,to_position:float)->str:
    """Move the feeler along inside the slot at a fixed height (0 to 4 mm), from one position to another (0 to 70 mm). Returns the seven joint torques, one row per mm. At most 3 slides."""
    r=call('slide',height=height,from_position=from_position,to_position=to_position); return f"slide {r['n']} of {r['max']}\n"+table(r['rows'],'commanded position mm')
@s.tool()
def push(position:float,height:float,turning_force:float)->str:
    """Set the lock motor to turning_force (0 to 1 Nm), bring the feeler in low at one position (0 to 70 mm), then raise it slowly to a commanded height (up to 12 mm) and lower it again. Returns the seven joint torques on the way up, one row per 0.1 mm. At most 20 pushes."""
    r=call('push',position=position,height=height,turning_force=turning_force); return f"push {r['n']} of {r['max']}\n"+table(r['rows'],'commanded height mm')
@s.tool()
def try_key(positions:list[float],heights:list[float])->str:
    """Make a key, put it in and turn it. positions: where along the slot (13 to 65 mm, at least 4 mm apart, up to 10 of them). heights: how tall the key is at each of those positions (0 to 9 mm). Returns the seven joint torques while the arm turns the key, and whether the door opened. At most 3 keys."""
    r=call('try_key',positions=positions,heights=heights)
    return f"key {r['n']} of {r['max']}: the door {'OPENED' if r['open'] else 'did not open'}\n"+table([[(i+.5)/len(r['rows'])]+q for i,q in enumerate(r['rows'])],'part of the turning move')
@s.tool()
def finish(explanation:str)->str:
    """End the attempt. explanation: in plain words, what you think is inside the lock and how you worked out the key, or why it did not work."""
    call('finish',explanation=explanation); return 'The attempt is over. Thank you.'
if __name__=='__main__': s.run()

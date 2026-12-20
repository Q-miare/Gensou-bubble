"""Real gates straddling routes. Stone approaches are scenery, never graph links."""
from craft import Kit,math,np
from scipy.spatial import cKDTree

def gateways(g,P,R,taken):
 g.group('Crossings / Walk-through torii','mansion')
 nodes=cKDTree([n['xy'] for n in P.values()])
 paths=cKDTree(np.vstack([r['path'][:,:2] for r in R]))
 for key in 'torii inari boundary barrier out torifune moonGate moriya'.split():
  if key not in P:continue
  options=[]
  for r in R:
   if key not in r['stops']:continue
   stride=r['q'];j=r['stops'].index(key)
   for i in [j-1,j]:
    if i<0 or i+1>=len(r['stops']):continue
    pts=r['path'][i*stride:(i+1)*stride+1]
    v=pts[-1,:2]-pts[0,:2];v/=np.linalg.norm(v)
    normal=np.array([v[1],-v[0]])
    f=.29 if key in ('moriya','inari') and i<j else .5
    q=np.array([np.interp(f,np.linspace(0,1,len(pts)),c) for c in pts.T])
    feet=q[:2]+np.array([-1.52,1.52])[:,None]*normal
    gap=min(paths.query(feet)[0])
    margin=min(np.hypot(*(feet-[x,y]).T).min()-rad for x,y,rad in taken)
    clearance=nodes.query(q[:2])[0]
    score=min(clearance,3)+min(margin,.6)+gap+(.9 if key=='torii' and 'hakurei' in r['stops'] else 0)
    options.append((score,q,v,feet,r['stops'][i:i+2]))
  score,q,v,feet,ids=max(options,key=lambda o:o[0])
  yaw=math.atan2(-v[0],v[1])
  a=Kit(g,*q,2.93,yaw)
  a.torii(key in ['moonGate','boundary'])
  for side,f in zip([-1,1],feet):
   a.cyl(side*.52,0,-.61,.103,.49,'3b3440',8)
   taken.append((*f,.54))
  p=P[key]
  p['gate']=dict(nodes=ids,center=[q[0],q[2],-q[1]],yaw=yaw)
  if not p['hub']:p['anchor']=[q[0],q[2]+1.8,-q[1],3.01]

def link(g,U,world,key,p,k,taken,roads):
 start=np.array(p['xy']);delta=np.array([k.x,k.y])-start
 D=np.linalg.norm(delta);v=delta/D
 reach=dict(firepit=.99,ship=.43,hakugyoku=.61,moon=.75,doors=.83,castle=.71,reactor=.69,temple=.695,palace=.64,scarlet=.74,yume=.855,hakurei=.54).get(key,.61)
 front=D-k.r*reach
 maxWidth=min(1.65,k.r*.25)
 g.group('District / Garden walks','mansion')
 rise=k.z+.037*k.r-p['z']
 n=max(2,math.ceil((front-.72)/.41),math.ceil(abs(rise)/.24))
 sections=np.linspace(.72,front,n+1)
 p['approach']=[]
 for j,(t1,t2) in enumerate(zip(sections,sections[1:])):
  q=start+v*((t1+t2)*.5)
  width=min(maxWidth,max(.3,1.92*(roads.query(q)[0]-.36)))
  h=U.height(world,*q)
  if not np.isfinite(h):h=p['z']
  height=max(h+.048,p['z']*.15+h*.85+.04,(1-(j+1)/n)*p['z']+((j+1)/n)*(k.z+.037*k.r))
  if roads.query(q)[0]<.88:height=min(height,p['z']+.025)
  base=min(height-.22,h-.28,k.z-.31)
  c='e3cfb4' if key not in ('firepit','palace','reactor','garden','doors') else '968081'
  b=Kit(g,*q,base,1,k.a)
  b.box(0,0,0,width,t2-t1+.003,height-base,'80614f',top=c)
  for side in [-1,1]:
   b.box(side*(width*.5-.045),0,height-base-.03,.089,t2-t1,.067,'997255')
  p['approach'].append([round(q[0],4),round(height,4),round(-q[1],4)])
  taken.append((*q,width*.49))
 if key in ('ship','castle','rainbow'):
  # These sites hover. End the walk at a landing, inside the clear garden.
  q=start+v*front
  b=Kit(g,*q,height,1,k.a)
  b.box(0,.34,-.72,2.64,1.83,.71,'775541',top='c69864')
  for j in range(8):b.box(0,.208*j-.41,-.01,2.68,.187,.05,'ca985b',top='dfbc8e')
  for side in (-1,1):
   for y in (-.39,1.07):
    b.cyl(1.23*side,y,-.61,.087,1.62,'684342',6)
    b.gem(1.23*side,y,1.1,.141,'ffe076')
   b.rod((1.23*side,-.39,.73),(1.23*side,1.07,.73),.053,'be8957')
  if key=='ship':
   for side in (-1,1):b.rod((1.23*side,1.07,.73),(1.55*side,k.r*.156,2.91*k.r/6.6),.057,'fde1a0')

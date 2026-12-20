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
 reach=dict(firepit=.98,ship=.43,hakugyoku=.59,moon=.75,doors=.83,castle=.71,reactor=.69,temple=.74,palace=.62,scarlet=.704,yume=.855,hakurei=.71,mari=.72,alice=.72,garden=.85,hole=.2,lift=.12).get(key,.61)
 front=max(.92,D-k.r*reach)
 width=min(1.54,k.r*.264)
 g.group('District / Garden walks','mansion')
 n=max(3,math.ceil((front-.62)/.39))
 t=np.linspace(0,1,n+1)
 axis=np.array([v[1],-v[0]])
 line=start+np.outer(.62+t*(front-.62),v)
 if front>6:
  sweep=np.outer(np.sin(math.pi*t)**2*min(1.51,front*.14),axis)
  line=max((line+sweep,line-sweep),key=lambda a:np.sum(np.minimum(roads.query(a)[0],3)))
 side=np.gradient(line,axis=0)[:,::-1]*[1,-1]
 side/=np.linalg.norm(side,axis=1)[:,None]
 gap=roads.query(line)[0]
 widths=np.clip(1.77*(gap-.27),.29,width)
 offsets=np.array([-.5,-.429,.429,.5])
 xy=line[:,None,:]+side[:,None,:]*widths[:,None,None]*offsets[None,:,None]
 heights=U.all(xy.reshape(-1,2)).reshape(n+1,-1)+.052
 # Run the flags just under the coloured stop, meeting the garden sill.
 if key=='garden':
  # The lake extends under the tile. Carry the approach across to the
  # actual foot of the wooded mound rather than losing it in the water.
  heights=np.maximum(heights,(p['z']-.036+t*(k.z+.063*k.r-p['z']+.036))[:,None])
 heights+=np.minimum(np.maximum(t-.72,0)/.28,1)[:,None]*np.clip(k.z+.012-heights[-1],-.04,.18)
 row=np.dstack([xy,heights])
 p['approach']=[]
 for j,q in enumerate(line):
  height=heights[j].mean()
  if key=='garden' and j%3==1:
   for f in [0,3]:
    g.cyl(*xy[j,f],height-.57,.052,.64,'5a4144',5)
  p['approach'].append([round(q[0],4),round(height,4),round(-q[1],4)])
  taken.append((*q,widths[j]*.51))
  if j==0:continue
  c=['dcc4a2','dbc4a8','e7d1b4','e4cba7'][j%4] if key not in ('firepit','palace','reactor','garden','doors') else '968081'
  for l in range(3):
   g.quad(row[j-1,l],row[j-1,l+1],row[j,l+1],row[j,l],c if l==1 else 'b29777')
  for l in [0,3]:
   a,b=row[j-1,l],row[j,l]
   g.quad(a,b,b-[0,0,.29],a-[0,0,.29],'89705b')
  if key in ('scarlet','hakugyoku') and j%5==0 and j<n-2:
   for sign in [-1,1]:
    f=q+side[j]*sign*(width*.5+.42)
    if roads.query(f)[0]<1.24 or np.linalg.norm(f-[k.x,k.y])<k.r*reach+.72:continue
    b=Kit(g,*f,U.height(world,*f))
    if j%10==0:
     from architecture import lamp
     lamp(b,0,0,0,.88)
    else:
     b.gem(0,0,.103,.44,'63753e',.36)
     b.gem(.16,-.11,.31,.147,'d84248' if key=='scarlet' else 'f9d4cb')
    taken.append((*f,.49))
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

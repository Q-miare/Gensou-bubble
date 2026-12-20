"""Miniatures cut from folded paper. Local +y = rear, unit circumscribed radius."""
from mesh import *
from random import Random
W='fff0c8';Y='ffce6c';G='df9938';R='c83827';DARK='5c3532';BLUE='254c5d';WOOD='995035'
INK='2a3443';RED='bc372b';GOLD='f2bc4b';SEA='197570';IV='fff1ca';WA='f2d599';S='613934';CORAL='eb7048';M='754534'
class Kit:
 def __init__(self,g,x,y,z,r=1,a=0):
  self.g=g;self.x=x;self.y=y;self.z=z;self.r=r;self.cs=cos(a)*r;self.sn=sin(a)*r;self.a=a
 def p(self,x,y,z):return self.x+x*self.cs-y*self.sn,self.y+x*self.sn+y*self.cs,self.z+z*self.r
 def at(self,x,y,z,r=1,a=0):return Kit(self.g,*self.p(x,y,z),self.r*r,self.a+a)
 def tri(self,a,b,c,col):self.g.tri(self.p(*a),self.p(*b),self.p(*c),col)
 def quad(self,a,b,c,d,col):self.g.quad(self.p(*a),self.p(*b),self.p(*c),self.p(*d),col)
 def box(self,x,y,z,w,d,h,c,a=0,top=None):self.g.box(*self.p(x,y,z),w*self.r,d*self.r,h*self.r,c,a+self.a,top)
 def cyl(self,x,y,z,r,h,c,n=8,t=None,top=None):self.g.cyl(*self.p(x,y,z),r*self.r,h*self.r,c,n,None if t==None else t*self.r,self.a,top)
 def cone(self,x,y,z,r,h,c,n=6,dx=0,dy=0):self.g.cone(*self.p(x,y,z),r*self.r,h*self.r,c,n,self.a,dx*self.cs-dy*self.sn,dx*self.sn+dy*self.cs)
 def rod(self,a,b,r,c,n=4,t=None):self.g.rod(self.p(*a),self.p(*b),r*self.r,c,n,None if t==None else t*self.r)
 def fold(self,pts,top,colors):self.g.folded([self.p(*p) for p in pts],self.p(*top),colors)
 def gem(self,x,y,z,r,c,h=None):
  h=h or r
  self.cyl(x,y,z-h*.61,r*.41,h*.61,tint(c,.86),6,r,False);self.cone(x,y,z,r,h*.69,c,6,r*.22,-r*.17)
 def stair(self,n=5,w=.68,y=-.89,h=.16):
  for j in range(n):self.box(0,y+j*.075,-.07,w,.085,.07+h*(j+1)/n,'af8666',top=IV)
 def roof(self,x,y,z,w,d,h,c,trim=WA,temple=0,detail=False):
  # two folded panels per side, rising tips and a contrasting strip on the paper edge
  def loop(z,w,d,k):return [self.p(x+i*w/2,y+j*d/2,z+k*abs(i*j)) for i,j in [(-1,-1),(0,-1),(1,-1),(1,0),(1,1),(0,1),(-1,1),(-1,0)]]
  a=loop(z,w,d,h*temple*.25);e=loop(z+.044,w,d,h*temple*.25)
  m=loop(z+h*.34,w*(.78-.15*temple),d*.59,h*.04*temple)
  b=loop(z+h,w*(.65-.16*temple),.038,0)
  self.g.rim(a,e,trim);self.g.rim(e,m,[tint(c,1.12 if i%2 else 1) for i in range(8)]);self.g.rim(m,b,tint(c,.91))
  self.g.cap(a[::-1],tint(c,.68));self.g.cap(b,c)
  self.box(x,y,z+h,w*(.7-.1*temple),.088,.061,tint(c,1.36))
  if temple or detail:
   for i in range(0,8,2):
    self.g.rod(e[i],m[i],.023*self.r,tint(c,1.35),4)
    self.g.rod(m[i],b[i],.023*self.r,tint(c,1.35),4)
   for sign in (-1,1):
    self.rod((x+sign*w*.24,y,z+h+.03),(x+sign*w*.34,y,z+h+.09*temple),.025,trim)
    if temple:self.gem(x+sign*w*.34,y,z+h+.09,.048,GOLD)
 def hut(self,c='405972',walls=IV,beams=S,banner=None,h=.61,detail=True,temple=False):
  self.box(0,0,-.12,1.35,1,.24,'946454',top='e8c888')
  self.box(0,0,.12,1.22,.84,h,walls)
  self.box(0,0,.08+h,1.32,.93,.065,beams)
  self.box(0,-.431,.13,.32,.045,h*.84,beams)
  for i in [-1,1]:
   self.box(.61*i,-.41,.1,.058,.085,h,beams)
   self.box(.4*i,-.43,.24,.24,.028,h*.43,'f2b455' if walls==IV else Y)
   if detail:
    self.box(i*.61,.41,.1,.063,.071,h,beams)
    self.box(.4*i,-.45,.24,.019,.025,h*.45,beams)
    self.box(.62*i,0,.26,.02,.38,h*.42,'d18b46')
    self.box(.632*i,0,.26,.02,.026,h*.42,beams)
  self.roof(0,0,h+.105,1.57,1.22,.47,c,WA if not temple else GOLD,float(temple),temple)
  if detail:
   # Folded eaves and latticed rear shutters also read from the low camera.
   for side in (-1,1):
    self.box(.271*side,.429,.17,.391,.043,h*.53,beams)
    self.box(.271*side,.458,.209,.353,.028,h*.394,WA)
    for xx in (-.109,0,.109):
     self.box(.271*side+xx,.481,.195,.021,.019,h*.441,beams)
   self.box(0,.516,.214+h*.53,1.12,.203,.058,c)
   for i in [-1,1]:
    self.rod((i*.78,.59,h+.162),(i*.508,.023,h+.601),.019,tint(c,1.28))
  if banner:
   self.box(0,-.57,.12+h*.85,1.31,.36,.05,beams)
   for i in range(5):
    self.box((i-2)*.25,-.725,.12+h*.51,.233,.034,h*.34,banner)
    self.box((i-2)*.25,-.748,.14+h*.57,.057,.017,h*.13,IV)
   for i in [-1,1]:self.cyl(i*.64,-.62,.32,.085,.198,'f54430',7,top=DARK)
 def torii(self,stone=False):
  c='a19788' if stone else RED
  for side in (-1,1):
   x=side*.52;self.cyl(x,0,-.13,.107,.33,INK,8);self.cyl(x,0,.2,.084,1.05,c,8,.069)
   self.cyl(x,0,1.13,.12,.09,tint(c,.82))
   self.rod((side*.73,0,1.31),(side*.98,0,1.374),.068,INK)
  self.box(0,0,.916,1.61,.101,.094,c);self.box(0,0,1.22,1.78,.19,.103,c)
  self.box(0,0,1.31,1.81,.212,.082,INK)
  self.box(0,-.074,.95,.182,.073,.322,GOLD);self.box(0,-.117,.97,.116,.02,.26,INK)
  for s in (-1,1):
   self.rod((s*.53,-.043,.928),(0,-.07,.8),.026,'d39746')
   for j in (1,2):
    x=s*.19*j;z=.78+j*.04
    self.quad((x,-.062,z),(x+.058,-.063,z),(x+.029,-.082,z-.138),(x-.028,-.082,z-.138),IV)
 def pagoda(self,n=3,roof=INK):
  self.box(0,0,-.17,1.29,1.29,.3,'a07967',top=IV)
  for j in range(n):
   w=1-j*.12;z=.13+j*.49
   self.box(0,0,z,w,w,.43,RED)
   for i in (-.3,0,.3):
    self.box(w*i,-.509*w,z+.044,w*.211,.02,.269,Y)
    self.box(.509*w,w*i,z+.044,.02,w*.211,.269,IV)
   self.roof(0,0,z+.361,w+.64,w+.52,.367,roof,GOLD,1)
  z=n*.49+.43
  self.cyl(0,0,z,.068,.48,GOLD,6,.012)
  for j in range(4):self.cyl(0,0,z+j*.097,.148-j*.023,.033,GOLD,7)
 def watch(self):
  for i in (-.37,.37):
   for j in (-.37,.37):self.box(i,j,-.18,.095,.095,1.57,M)
   self.rod((i,-.38,.05),(-i,-.38,1.14),.042,M)
  self.box(0,0,1.22,1.03,1.03,.12,DARK)
  self.box(0,0,1.34,.64,.64,.5,IV)
  self.box(0,-.325,1.38,.5,.033,.23,RED)
  self.roof(0,0,1.81,1.21,1.21,.44,BLUE)
  self.rod((.17,.18,1.96),(.17,.18,2.76),.03,INK)
 def mansion(self,c='693953'):
  self.box(0,0,-.12,1.36,1,.87,'c79176')
  self.roof(0,0,.74,1.47,1.14,.43,c)
  self.box(0,-.5,0,.36,.05,.62,DARK)
  for s in (-1,1):
   self.cyl(.57*s,-.4,0,.23,1.05,'a55052',7)
   self.cone(.57*s,-.4,1.05,.32,.67,c,7)
   for k in [0,1]:self.box(.57*s,-.62,.23+.44*k,.118,.048,.264,Y)
 def spire(self,c=BLUE):
  self.box(0,0,-.1,.83,.83,1.61,c)
  for j in range(5):
   self.box(0,0,.14+.245*j,.856,.856,.112,IV if j%3==0 else '83becc')
   self.box(0,-.437,.137+.245*j,.097,.018,.124,c)
  self.box(0,0,1.51,.58,.58,.21,tint(c,1.3));self.rod((.19,0,1.68),(.19,0,2.13),.022,c)
 def stall(self,c):
  self.box(0,0,-.12,1.21,.66,.49,WOOD,top=WA)
  for s in [-1,1]:self.box(.54*s,0,.35,.064,.065,.56,DARK)
  for j in range(5):
   x=(j-2)*.286;col=IV if j%2 else c
   self.quad((x-.146,-.54,.73),(x+.146,-.54,.73),(x+.146,0,1),(x-.146,0,1),col)
   self.quad((x-.146,0,1),(x+.146,0,1),(x+.146,.54,.73),(x-.146,.54,.73),col)
   self.box(x,-.531,.592,.286,.04,.14,col)
   self.gem(x*.8,-.18,.41,.094,G if j%2==0 else '80ac51')
 def portal(self,c=GOLD):
  self.box(0,0,-.12,1.63,.75,.28,INK)
  self.box(0,0,.13,1.05,.21,1.68,c)
  self.box(0,-.124,.205,.88,.08,1.47,'fff1ac')
  for i in [-1,1]:
   self.box(i*.52,0,.13,.085,.28,1.72,DARK)
   self.box(i*.71,-.214,.155,.56,.116,1.65,c,-i*.86)
  self.box(0,0,1.82,1.38,.32,.17,DARK)
  self.gem(0,0,2.03,.146,c)
 def dial(self,c=RED,wheel=False):
  for i in [-1,1]:
   self.rod((0,0,1),(.47*i,0,0),.061,c)
  if not wheel:self.disc(0,0,1,.684,IV)
  loop=[(.706*a,0,1+.706*b) for a,b in circle(12,0)]
  for j,p in enumerate(loop):
   self.rod(loop[j-1],p,.044,c)
   if wheel:
    self.rod(p,(0,0,1),.016,WA)
    self.box(p[0],0,p[2]-.14,.193,.18,.173,[RED,GOLD,SEA][j%3])
   else:self.rod((p[0]*.77,-.081,.23+p[2]*.77),(p[0]*.94,-.081,.06+p[2]*.94),.022,DARK)
  if not wheel:
   self.rod((0,-.085,1),(.205,-.09,1.37),.041,DARK);self.rod((0,-.085,1),(-.37,-.09,1),.039,DARK)
 def disc(self,x,y,z,r,c):
  self.rod((x,y+.07,z),(x,y-.07,z),r,c,16)
 def boulder(self,h,c='998b83'):
  self.cyl(0,0,-.23,.8,h*.7,c,6,.68,False);self.cone(0,0,h*.7-.23,.68,h*.4,c,6,-.27,.08)
 def stalk(self,x,y,h,c):
  self.cyl(x,y,-.19,.093,h+.18,c,5,.067,False)
  for j in range(4):
   z=h*(.21+.25*j)
   self.cyl(x,y,z,.095,.034,'dbcb64',5,top=False)
   if j<2:continue
   for k in range(5):
    a=(h+j)*4+k*1.31
    u,v=cos(a),sin(a)
    d=.62 if k%2 else .405
    mid=(x+.56*u*d,y+.56*v*d,z+.241)
    tip=(x+u*d,y+v*d,z+.187+.164*cos(1+k))
    for side in [-1,1]:
     fold=(mid[0]-.115*v*side,mid[1]+.115*u*side,mid[2]-.087)
     self.tri((x,y,z),fold,mid,'789c46' if side<0 else 'afc961')
     self.tri(mid,fold,tip,'7ea04f' if side<0 else 'bccf5a')
 def trunk(self,h,c,col2=None):
  self.cyl(0,0,-.12,.088,h*.87,S,5,.052,False)
  self.gem(.07,0,.89*h,.55*h,c,.51*h)
  self.gem(-.27*h,.02,.67*h,.333*h,col2 or tint(c,.86),.39*h)
  self.gem(.38*h,-.06,.63*h,.293*h,col2 or tint(c,.95),.351*h)
 def pine(self,h,c):
  self.cyl(0,0,-.15,.088,.38*h,M,4,top=False)
  for j in range(3):
   self.cone(0,0,(.18+j*.23)*h,(.335-.066*j)*h,h*(.54-j*.071),tint(c,.83+j*.129),5,.021,.035)
 def parasol(self,c):
  self.cyl(0,0,-.09,.043,.95,S,5)
  self.cone(0,0,.86,.657,.29,[IV,c]*6,12)
  self.cyl(0,0,1.11,.059,.117,DARK,5)
 def lantern(self):
  self.box(0,0,-.12,.54,.54,.25,INK)
  self.cyl(0,0,.13,.148,.51,BLUE,6);self.box(0,0,.64,.54,.54,.45,WA)
  for i in [-1,1]:self.box(.241*i,-.28,.64,.054,.052,.45,S)
  self.cone(0,0,1.09,.58,.34,INK,4);self.gem(0,0,1.45,.1,GOLD)
 def fence(self,x,y,z,w,c=RED):
  for j in range(6):self.box(x+(j/5-.5)*w,y,z,.045,.052,.289,c)
  for h in [.074,.236]:self.box(x,y,z+h,w+.08,.056,.041,c)
 def shinto(self):
  self.stair(4)
  self.at(0,.153,.09,.96).hut('35364b',IV,RED,None,.61,True,True)
  for i in [-1,1]:
   self.at(i*.66,-.48,.04,.27).lantern()
   self.rod((0,-.4,.48),(i*.64,-.4,.72),.026,G)
   for j in (1,2):
    x=i*j*.184
    self.quad((x,-.464,.54+j*.08),(x+.061,-.464,.54+j*.08),(x+.032,-.481,.375+j*.08),(x-.033,-.481,.375+j*.08),IV)
   self.rod((i*.41,.153,1.196),(i*.572,-.11,1.66),.034,GOLD)
   self.rod((i*.41,.153,1.196),(i*.572,.41,1.66),.034,GOLD)
 def stupa(self):
  for i in range(4):self.box(0,0,.131*i,.98-i*.16,.98-i*.16,.134,'a6a19b')
  self.cyl(0,0,.52,.243,.564,INK,8,.251)
  self.cone(0,0,1.08,.422,.413,'77657a',7)
  self.gem(0,0,1.55,.102,GOLD)
 def mountain(self,c,h,snow=False):
  lo=ring(0,0,-.42,1,7,.22)
  mid=ring(.071,.074,h*.45,.63,7,.22)
  hi=[(.16+.31*u,.15+.31*v,h*(.76+.067*cos(j*4))) for j,(u,v) in enumerate(circle(7,.22))]
  top=(.19,.24,h)
  def joins(a,b,k):
   for j in range(7):
    self.tri(a[j-1],a[j],b[j],tint(c,k*(.81 if j%2 else 1.01)))
    self.tri(a[j-1],b[j],b[j-1],tint(c,k*(1.01 if j%2 else .92)))
  joins(lo,mid,.85);joins(mid,hi,1.07)
  self.fold(hi,top,['fff3d9','fbdcbb','fff8ee'] if snow else [c,tint(c,1.12),tint(c,1.03)])
 def machiya2(self,roof_c='364955',wall_c=IV,banner_c=None,scale_h=1.0):
  # 二階建て商家・大町家（見た目密度を保ちつつ頂点効率良く造形）
  h1=.58*scale_h;h2=.46*scale_h
  self.box(0,0,-.12,1.38,1.04,.24,'8a5f4d',top='e6c585')
  self.box(0,0,.12,1.26,.88,h1,wall_c)
  self.box(0,-.455,.12,.42,.04,h1*.82,S)
  for s in (-1,1):
   self.box(.42*s,-.455,.22,.28,.03,h1*.52,'f6bf5a')
   self.box(.42*s,-.472,.22,.03,.02,h1*.52,S)
  self.box(0,-.52,.12+h1*.86,1.38,.30,.055,roof_c)
  if banner_c:
   self.box(0,-.64,.12+h1*.54,1.08,.028,h1*.30,banner_c)
   for j in (-1,0,1):self.box(j*.34,-.658,.14+h1*.58,.08,.016,h1*.12,IV)
  z2=.12+h1
  self.box(0,.03,z2,1.16,.80,h2,wall_c)
  self.box(0,.03,z2-.02,1.26,.88,.05,S)
  for s in (-1,1):
   self.box(.32*s,-.385,z2+.11,.30,.03,h2*.46,INK)
   self.box(.32*s,-.402,z2+.11,.028,.018,h2*.46,WA)
  self.roof(0,.03,z2+h2-.02,1.52,1.16,.44,roof_c,WA,0,False)
  for s in (-1,1):self.cyl(.58*s,-.56,.26,.07,.16,'f0432e',5,top=DARK)
 def kura(self,roof_c='34414f'):
  self.box(0,0,-.12,1.26,1.02,.24,'76696e',top='c9bfb8')
  self.box(0,0,.12,1.12,.86,.34,'575b66')
  self.box(0,0,.46,1.10,.84,.72,'faf3e0')
  self.box(0,-.43,.16,.34,.06,.56,'3b3338')
  self.box(0,-.43,.84,.24,.04,.22,INK)
  self.roof(0,0,1.16,1.42,1.12,.48,roof_c,WA,.35,False)
 def onsen_inn(self,roof_c='2d5973',floors=2):
  self.box(0,0,-.12,1.42,1.06,.24,'6c4648',top='cfa174')
  z=.12
  for fl in range(floors):
   sc=1.0-fl*.12;h=.56 if fl==0 else .48
   self.box(0,0,z,1.26*sc,.88*sc,h,'efd9ae' if fl==0 else 'f5e2ba')
   self.box(0,-.45*sc,z+.12,1.04*sc,.03,h*.48,'ffbf54' if fl%2==0 else 'f59a4a')
   if fl>0:
    self.box(0,-.50*sc,z,1.34*sc,.14,.05,RED)
    for lx in (-.42,.42):self.cyl(lx*sc,-.55*sc,z-.08,.07,.16,'eb3b28',5,top=GOLD)
   self.roof(0,0,z+h-.03,(1.56 if fl==0 else 1.48)*sc,1.16*sc,.34 if fl<floors-1 else .44,roof_c,GOLD if fl==floors-1 else WA,.5,False)
   z+=h+.14
 def skyscraper(self,col='3b3552',floors=5,accent='e04d34',win='ffd678'):
  h=min(2.65, .36*floors)
  self.box(0,0,-.12,1.18,1.02,.24,tint(col,.72))
  self.box(0,0,.12,1.04,.88,h*.68,col)
  self.box(0,.04,.12+h*.68,.84,.72,h*.32,tint(col,1.12))
  bands=min(floors, 5)
  for f in range(bands):
   zf=.20+f*(h*.90/bands)
   w=1.07 if zf<.12+h*.68 else .87
   d=.91 if zf<.12+h*.68 else .75
   yo=0 if zf<.12+h*.68 else .04
   self.box(0,yo,zf,w,d,.11,win if f%2==0 else '7ec6d4')
  self.box(.46,-.46,.22,.16,.07,h*.52,accent)
  self.box(-.12,.04,.12+h,.46,.38,.18,tint(col,1.25))
  self.rod((.16,.04,.12+h),(.16,.04,.12+h+.42),.028,accent)
 def lunar_hall(self,roof_c='4b849e',floors=2):
  self.box(0,0,-.12,1.38,1.06,.26,'c8cdd8',top='eef2f7')
  z=.14
  for fl in range(floors):
   sc=1.0-fl*.16;h=.52
   self.box(0,0,z,1.18*sc,.84*sc,h,'f6f7fa')
   for sx in (-.46,.46):
    self.cyl(sx*sc,-.44*sc,z,.052*sc,h,RED,5)
   self.roof(0,0,z+h-.02,1.54*sc,1.14*sc,.34 if fl<floors-1 else .44,roof_c,GOLD,.75,False)
   z+=h+.14
  self.gem(0,0,z+.32,.11,GOLD)

class Tangent:
 """Map small props from a level local frame onto a sloping support."""
 def __init__(self,g,q,grade):
  self.g=g;self.q=q;self.grade=grade
 def p(self,v):
  x,y,z=v
  return x,y,z+(x-self.q[0])*self.grade[0]+(y-self.q[1])*self.grade[1]
 def tri(self,a,b,c,col):self.g.tri(self.p(a),self.p(b),self.p(c),col)
 def quad(self,a,b,c,d,col):self.g.quad(self.p(a),self.p(b),self.p(c),self.p(d),col)
 box=Sheet.box
 cyl=Sheet.cyl
 cone=Sheet.cone
 rod=Sheet.rod
 cap=Sheet.cap
 rim=Sheet.rim
 block=Sheet.block
 folded=Sheet.folded

"""Building and street furniture. Local +Y is towards the back of the site."""
from craft import *
SLATE='394656';PLASTER='fce9c4';BARK='643932';CEDAR='984433';TILE='354959'
def slab(a,w,d,c='ccac80',z=0):
 a.box(0,0,z-1.76,w,d,1.76,'82634d',top=c)

def gable(a,w,d,h,rise,c,ends=None,hip=.1,sweep=.0):
 # creased tile sheets with deep soffits, capping ridge and returns
 x=w/2;y=d/2;m=x-hip*min(x,y);top=h+rise
 for s in (-1,1):
  l=(-x,s*y,h+sweep);r=(x,s*y,h+sweep);v=(0,s*y,h)
  p=(-m,0,top);q=(m,0,top)
  a.tri(l,v,p,c);a.tri(v,r,q,c);a.tri(p,v,q,tint(c,1.08))
  a.tri((s*x,y,h+sweep),(s*x,-y,h+sweep),(s*m,0,top),ends or tint(c,.81))
  a.box(0,s*y,h-.054,w,.052,.063,tint(c,.71))
 a.box(0,0,top-.045,m*2+.14,.109,.093,tint(c,1.31))

def wing(k,x,y,w,d,h,c=TILE,beam=BARK,wall=PLASTER,yaw=0,level=0,parapet=False):
 a=k.at(x,y,level,1,yaw)
 a.box(0,0,0,w+.19,d+.18,.145,'8a5945',top='d59c6a')
 a.box(0,0,.14,w*.96,d*.84,h-.14,wall)
 for s in (-1,1):
  a.box(0,s*d*.433,.29,w,.048,.084,beam)
  a.box(0,s*d*.436,h*.67,w,.043,.038,'ae7455')
  a.box(0,s*d*.442,h-.106,w+.11,.06,.095,beam)
  for i in range(max(2,round(w/.72))+1):
   a.box(w*(i/max(2,round(w/.72))-.5),s*d*.451,.13,.072,.081,h-.1,beam)
  if parapet:
   a.box(0,s*(d*.5+.072),.43,w+.11,.055,.067,RED)
   for j in range(7):a.box((j/6-.5)*w,s*(d*.5+.072),.135,.049,.059,.37,RED)
 gable(a,w+.58,d+.49,h+.04,max(.37,d*.32),c,hip=.56,sweep=.073)
 return a

def lamp(k,x,y,z,s=1):
 a=k.at(x,y,z,s)
 a.box(0,0,-.06,.27,.27,.145,'806e5b');a.cyl(0,0,.08,.087,.42,'a19985',6)
 a.box(0,0,.48,.34,.34,.075,'6d6558');a.box(0,0,.55,.22,.22,.21,'ffe491')
 a.cone(0,0,.76,.32,.205,'586162',4);a.gem(0,0,1,.059,WA)
def lantern(k,x,y,z,s=1,col='ed4330'):
 a=k.at(x,y,z,s)
 a.cyl(0,0,-.18,.097,.36,INK,6)
 a.cyl(0,0,-.148,.102,.083,col,7,.156,False)
 a.cyl(0,0,-.065,.156,.151,tint(col,1.15),7,.15,False)
 a.cyl(0,0,.086,.15,.063,col,7,.097)
def wall(a,p,q,h=.72,color='efe0bf',roof=SLATE):
 x,y=p;u,v=q;w=hypot(u-x,v-y)
 b=a.at((x+u)/2,(y+v)/2,0,1,math.atan2(v-y,u-x))
 b.box(0,0,-.185,w,.126,h+.185,color)
 gable(b,w+.06,.33,h,.127,roof)
 for s in [-1,1]:b.box(w*.47*s,0,-.05,.088,.147,h+.07,BARK)
def garden(k,w,d,h=.64,c='e4c598',roof=SLATE,gate=1.5):
 x=w/2;y=d/2
 wall(k,(-x,y),(x,y),h,c,roof)
 for s in [-1,1]:
  wall(k,(s*x,y),(s*x,-y),h,c,roof)
  wall(k,(s*x,-y),(s*gate/2,-y),h,c,roof)
def entry(k,w,h,c=SLATE):
 for s in [-1,1]:
  k.box(w*.43*s,0,-.14,.145,.19,h+.14,CEDAR)
  k.box(w*.43*s,0,-.05,.213,.25,.28,INK)
  k.box(w*.32*s,.075,.0,w*.207,.075,h*.81,'813d30',s*.46)
 k.box(0,0,h-.21,w+.11,.17,.21,CEDAR)
 gable(k,w+.62,.84,h,.37,c,hip=.48,sweep=.06)
def koi(k,x,y,w,d,z=.021):
 for j,col in enumerate(['96795b','7bbaaa','418895']):
  loop=[k.p(x+w*u*(1+.095*sin(i*2.8))*(1-j*.135),y+d*v*(1+.08*sin(i*2.8))*(1-j*.135),z+.012*j) for i,(u,v) in enumerate(circle(17,.2))]
  k.g.cap(loop,col)
 for j in range(4):
  u,v=circle(4,.24)[j];k.box(x+.51*u*w,y+.52*v*d,z+.044,.23*w,.032,.008,'bbe0c6')
def maple(k,x,y,h,col='d84828'):
 a=k.at(x,y,0,h)
 a.rod((0,0,-.07),(.06,0,.75),.065,'684137',5,.036)
 for i,(u,v) in enumerate(circle(5,.8)):
  a.rod((0,0,.37),(.26*u,.25*v,.71),.032,BARK,4,.014)
  a.gem(.24*u,.22*v,.72+.083*sin(i*4),.285,tint(col,.91+.06*i),.24)
 a.gem(.035,0,.94,.28,tint(col,1.15),.26)
def rope(k,w,h,f):
 for j in range(12):
  def at(t):return (w*(t-.5),0,h-4*f*t*(1-t))
  p=at(j/12);q=at((j+1)/12)
  k.rod(p,q,.036+(1-abs(j/6-1))*.045,'edbe67' if j%2 else 'c99448',6)
  if j%2:
   x,y,z=p
   k.quad((x,0,z),(x+.09,0,z),(x+.046,0,z-.17),(x-.052,0,z-.17),IV)
   k.quad((x-.05,0,z-.17),(x+.063,0,z-.17),(x+.12,0,z-.32),(x+.01,0,z-.32),IV)
def shrine(k):
 # S24 aerial plan, broad shallow gable, side veranda and a detached store
 from estates import estate
 estate(k,'hakurei','d3bb92')
 a=k.at(-.34,1.02,0)
 a.box(0,0,.05,3.81,3.2,.44,'674037',top='c88d63')
 a.box(0,0,.49,3.16,2.67,1.43,'fae5bb')
 for s in [-1,1]:
  for i in range(7):a.box((i-3)*.523,1.35*s,.49,.085,.128,1.5,BARK)
  for j in [-1,0,1]:a.box(s*1.61,j*1.29,.49,.095,.103,1.55,BARK)
  a.box(1.602*s,0,.71,.083,2.69,.1,WOOD)
  a.box(0,-1.399,1.12,3.21,.036,.06,'744038')
  for j in range(4):a.box((j+.38)*s*.216,-1.43,.49,.025,.04,1.21,WOOD)
  a.box(s*1.25,-1.5,.49,.12,.12,1.56,CEDAR)
  lantern(a,s*1.31,-1.67,1.5,1.07)
 a.box(0,0,1.88,3.96,3.58,.16,'773f34')
 from places import roof,karahafu
 roof(a,4.71,4.13,2.01,1.31,'79494c',.21)
 gable(a.at(0,-1.06,0,1,pi/2),1.94,1.89,2.34,.91,'71434b',BARK,0)
 karahafu(a.at(0,-1.86,0),2.7,.76,2.17,.53,'804048')
 for s in [-1,1]:
  maple(k,2.66*s,-2.28,2.98,'45844f')
  for i in range(6):k.box(-.34+s*.492,-3.44+.35*i,.02,.942,.32,.034,['aba6a0','bcb3aa','c6b9a5'][i%3])
 a.box(0,-1.98,1.86,2.21,.72,.132,'91402e')

 rope(a.at(0,-1.74,0),2.44,1.89,.22)
 a.rod((0,-1.83,.74),(0,-1.83,1.81),.035,GOLD)
 a.box(0,-1.65,.48,.98,.44,.38,'9e5834',top='59362d')
 for j in range(8):a.box((j-3.5)*.108,-1.65,.86,.044,.47,.025,'d99e63')
 for j in range(5):a.box(0,-2.31+j*.14,0,2.37,.145,.096*(j+1),'aba08d',top='ded1ad')
 for j in range(4):k.box(-.34,-3.16+j*.43,0,1.44,.411,.027,'c0ae91')
 for s in [-1,1]:lamp(k,s*1.27-.34,-2.27,0,1.1)

 for s in (-1,1):
  for j in range(4):
   k.box(1.48*s-.34,-2.11+j*.423,.04,.1,.1,.61,RED)
  k.box(1.48*s-.34,-1.49,.62,.112,1.47,.085,RED)
  k.box(1.48*s-.34,-1.49,.36,.077,1.47,.056,RED)
  for j in range(4):k.box(2.45*s-.34,-2.93+j*.24,.0,.47,.204,.065,'b39f84')
 k.at(2.59,1.76,.0,.84).kura()
 k.at(2.55,-.59,0,.48).hut('425665',IV,CEDAR,None,.71,True,True)
 maple(k,-2.82,2.31,3.74,'37735c')
 k.box(-2.7,-1.16,.0,.91,.46,.51,'897868',top='79bcbc')
 gable(k.at(-2.7,-1.16,0),1.45,.85,1.23,.43,'66524a')
 for s in [-1,1]:k.box(-2.7+.46*s,-1.16,0,.075,.09,1.25,BARK)

# Each string describes brush strokes across a 10 x 10 plaque.
GLYPHS={
'鈴':'03 20 43/14 44/06 46/25 29/07 18/47 38/09 49/54 70 94/73 84/55 95 87/67 89',
'奈':'13 93/50 43 05/53 95/26 86/08 98/58 59 49/28 09/78 99',
'庵':'50 61/09 12 92/24 94/61 45 25/64 95/36 86 88 38 36/57 59 99',
'酒':'00 11/03 14/09 16/30 90/43 49 99 93 43/50 55 46/70 75 95/47 97'}
def plaque(k,chars,w):
 k.box(0,0,0,w,.065,.34,'40272a')
 for i,char in enumerate(chars):
  a=k.at((i-(len(chars)-1)*.5)*w/len(chars),-.042,.174,.026)
  for stroke in GLYPHS[char].split('/'):
   pts=[(int(p[0])-4.5,4.5-int(p[1])) for p in stroke.split()]
   for (x,z),(u,v) in zip(pts,pts[1:]):
    if char=='庵':x,z,u,v=x+.16*z,z-.16*x,u+.16*v,v-.16*u
    l=hypot(u-x,v-z);dx=(z-v)*.47/l;dz=(u-x)*.47/l
    a.quad((x+dx,0,z+dz),(u+dx,0,v+dz),(u-dx,0,v-dz),(x-dx,0,z-dz),IV)
def shop(k,key):
 if key=='hieda':
  a=k.at(0,0,.02,.208)
  slab(a,7.5,6.45,'d1b871')
  garden(a,7.38,6.39,1.07,gate=1.67)
  wing(a,0,1.61,6,1.57,1.51,'445150')
  wing(a,-2.44,-.64,2.65,1.39,1.3,'526367',yaw=pi/2)
  wing(a,2.71,-.25,1.95,.9,.93,'445151',yaw=pi/2)
  koi(a,.34,-.85,1.59,1.01);maple(a,1.68,.07,2.14)
  entry(a.at(0,-3,0),1.86,1.18)
  return
 ispub=key=='pub'
 a=k.at(0,.1,.014,.51)
 slab(a,3,2.42)
 a.box(0,.16,0,2.67,1.71,2.0 if ispub else 1.35,'965638' if ispub else 'fff1d6')
 h=2.02 if ispub else 1.34
 gable(a,3.04,2.23,h,.66,'3b414c',hip=.0)
 for i in range(13):
  x=(i-6)*.203
  a.box(x,-.711,.06,.166,.052,1.03,('eed6a1' if i in range(4,9) else '533830'))
  if i%3==0:a.box(x,-.773,0,.061,.118,h,'622e24')
  if ispub:a.box(x,-.731,1.45,.126,.043,.41,'433239')
 a.box(0,-.8,.6,2.62,.045,.056,WOOD)
 if ispub:
  gable(a.at(0,-.862,0),2.93,.74,1.17,.23,'5a5351')
  lantern(a,1,-1,1,1.34)
  a.box(-1,-1.27,0,.59,.09,.89,'844e33')
  a.box(-1,-1.33,.05,.52,.045,.77,IV)
  # Spouting whale on the standing sign
  # Broad head, white belly, flukes and a fine jet above it
  a.quad((-1.219,-1.368,.36),(-1.096,-1.368,.275),(-.876,-1.368,.312),(-.788,-1.368,.414),BLUE)
  a.quad((-1.219,-1.368,.36),(-1.219,-1.368,.464),(-1.097,-1.368,.508),(-.788,-1.368,.414),BLUE)
  a.quad((-1.21,-1.369,.358),(-1.096,-1.369,.275),(-.876,-1.369,.312),(-1.056,-1.369,.311),'6c9394')
  a.disc(-1.152,-1.37,.408,.021,IV)
  a.tri((-.813,-1.37,.395),(-.89,-1.37,.46),(-.734,-1.37,.45),BLUE)
  for i in (-1,1):a.rod((-1.13,-1.36,.49),(-1.13+i*.078,-1.36,.645),.018,BLUE)
  plaque(a.at(0,-.95,1.46),'酒',.46)
  for s in [-1,1]:
   a.box(1.13*s,-1.11,.0,.41,.33,.064,'855035')
   a.box(1.11*s,-.774,.03,.081,.156,1.13,'392830')
  for j in range(9):a.box((j-4)*.302,-1.199,1.147,.05,.063,.049,'926347')
 else:
  plaque(a.at(0,-1.175,.945),'鈴奈庵',1.24)
  a.cyl(1.05,-1.03,.02,.216,.6,'925c39',7,.163)
  a.box(0,-.79,.0,2.74,.045,.19,'314756')
  for j in range(5):
   for side in [-1,1]:a.box(side*.8,-1,.13+j*.084,.33,.27,.078,[IV,RED,WA,'456868'][j%4])
 for j in [-1,0,1]:
  a.box(j*.293,-.964,.484,.273,.041,.435,'7d3126' if ispub else '403455')
  a.disc(j*.293,-.995,.691,.055,IV)

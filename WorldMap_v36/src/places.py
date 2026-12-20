"""Individual site plans in 7-unit plots. South is the public facade."""
from architecture import *

def roof(a,w,d,z,h,c,sweep=.36):
 # Swept hip, three folds, gilded ridge returns
 profiles=[]
 for t in (0,.22,.61,1):
  ring=[]
  for x,y in [(-1,-1),(-.65,-1),(0,-1),(.65,-1),(1,-1),(1,0),(1,1),(.65,1),(0,1),(-.65,1),(-1,1),(-1,0)]:
   ring.append(a.p(x*(w*.5-d*.39*t),y*(.5*d*(1-t)+.025),z+h*t**1.49+sweep*(abs(x*y)**3)*(1-.86*t)))
  if profiles:a.g.rim(profiles[-1],ring,c)
  else:
   a.g.rim([(u,v,j-.105*a.r) for u,v,j in ring],ring,tint(c,.65))
  profiles.append(ring)
 a.box(0,0,z+h-.01,w-.73*d,.135,.12,c)
 for s in (-1,1):
  x=s*(w-.73*d)/2
  a.rod((x,0,z+h),(x+.11*s,0,z+h+.21),.083,'e6ae59',5,.027)

def karahafu(a,w,d,z,h,c):
 for j in range(12):
  def arc(i):
   t=(i-6)/6
   return t*w*.5,z+h*(.9*math.exp(-6*t*t)+.18*t*t)
  x,b=arc(j);y,k=arc(j+1)
  a.quad((x,-d,b),(y,-d,k),(y,.14,k),(x,.14,b),c)
  a.quad((x,-d,b),(x,-d,b-.13),(y,-d,k-.13),(y,-d,k),GOLD if j in (4,5,6,7) else BARK)
  a.quad((x,-d+.08,b),(y,-d+.08,k),(y,-d+.08,z-.13),(x,-d+.08,z-.13),BARK)

def window(a,x,y,z,w,h,col='a9d8e5',frame=INK):
 a.box(x,y,z,w,.06,h,frame);a.disc(x,y,z+h,w/2,frame)
 a.box(x,y-.046,z+.044,w*.78,.048,h-.04,col);a.disc(x,y-.024,z+h,w*.39,col)
 a.box(x,y-.103,z,.044,.028,h+w*.41,frame)
 a.box(x,y-.103,z+h*.68,w,.03,.045,frame)

def main_hall(a,style):
 zen=style=='zenko';temple=style=='temple'
 c='403734' if zen else '414c69' if temple else '615260'
 if temple:
  a.box(-2.16,.72,.0,1.56,2.4,.53,'b5b2ab')
  for j in range(5):
   for i in range(4):
    b=a.at(-2.88+.19*i,-.24+j*.36,.45+.149*j)
    b.cyl(0,0,-.68,.083,.81,'767881',6)
    b.gem(0,0,.22,.092,RED)
 if zen:
  for j in [-1,1]:
   for i in range(4):lantern(a,1.14*j, -.91,1.08+i*.14,.65,IV)
 a.box(0,.69,.0,4.78,2.91,.76,'c3bcad' if temple else BARK)
 a.box(0,.74,.76,4.41,2.55,1.56,'e3cfae')
 for i in range(-5,6):
  a.box(.39*i,-.56,.78,.354,.08,1.47,'4c2e27' if abs(i)<3 else '99674d')
  for j in range(3):a.box(.39*i+.09*(j-1),-.617,1.21,.031,.04,.76,'392427')
 for i in [-1,1]:
  for j in (1,2):
   a.cyl(i*j*.96,-.86,.59,.117,1.83,'754334')
   a.cyl(i*j*.96,-.86,2.18,.171,.2,BARK,6)
  lamp(a,1.75*i,-2.13,.02,1.34)
 a.box(0,-.84,2.17,4.99,.24,.19,BARK)
 b=a.at(0,.61,0)
 roof(b,5.9,3.96,2.34,.92,c,.42)
 b=a.at(0,.48,.86 if zen else .08,1,pi/2)
 if zen:a.box(0,.58,2.66,4.04,2.66,.91,'492e2a')
 gable(b,3.6,3.12,2.66,1.38,c,BARK,.01,.08)
 if zen:roof(a.at(0,.57,0),5.15,3.48,3.51,.92,c)
 karahafu(a.at(0,-.85,0),2.74,.92,2.42,.53,c)
 for i in range(7):a.box(0,-2.43+.2*i,0,2.44,.23,.112*(i+1),'e7e5dc' if temple else '92563b')
 if temple:
  for s in (-1,1):
   for j in range(5):
    y=-2.65+j*.35
    a.box(s*1.42,y,.01,.035,.035,1.26+.1*j,WOOD)
    a.box(s*1.42+.109*s,y,.48+.1*j,.206,.035,.78,'bb163b')
    for i in range(4):a.box(s*1.53,y-.021,.61+.1*j+.13*i,.059,.012,.038,IV)
  for i in range(3):
   for j in range(5):
    a.cyl(-2.62+j*.21,1.73+i*.26,0,.091,.57+i*.22,'85767b')
    a.gem(-2.62+j*.21,1.73+i*.26,.61+i*.22,.119,RED)
  a.rod((0,-1.03,2.17),(0,-1.05,1.01),.027,IV)
  a.box(0,-1.16,.77,.98,.44,.29,BARK)
 else:
  for j in [-1,1]:
   a.box(.82*j,-1.148,1.59,1.65,.043,.52,'fff5e2')
   a.disc(.89*j,-1.18,1.84,.156,INK)
   lantern(a,1.17*j,-1.21,1.29,1,IV)
  a.cyl(0,-2.71,0,.29,.37,'695755',8,.49)
  a.cyl(0,-2.71,.36,.51,.13,'99704d',8,.49,INK)
  a.at(-2.46,-1.38,0,.91).pine(2.1,'486b45')

def cottage(a,alice):
 col='37446b' if alice else '37343e'
 plaster='fff9df' if alice else 'deb57d'
 a.box(0,0,0,4.64,2.8,2.19,plaster)
 a.box(0,0,.0,4.72,2.88,.21,'73615a')
 gable(a,5.13,3.39,2.19,1.43,col,plaster,.01)
 a.box(-1.44,.29,2.26,.48,.53,1.48,INK);a.box(-1.44,.29,3.71,.58,.64,.17,col)
 a.box(.09,-1.46,.15,.79,.14,1.46,BARK)
 a.box(.22,-1.538,.87,.095,.038,.095,GOLD)
 for s in (-1,1):a.box(s*.63,-2,.12,.084,.085,1.78,INK)
 a.stair(4,1.55,-2.33,.19)
 if alice:
  a.box(0,-1.81,1.89,4.31,.94,.117,INK)
  for x in [-1.37,1.38]:
   for s in [-1,1]:a.box(x+.44*s,-1.44,.49,.3,.08,1.04,'71362e')
   window(a,x,-1.46,.48,.56,.82)
  for z in [.29,2.09]:a.box(0,0,z,4.72,2.88,.096,INK)
  b=a.at(1.87,.76,0,1,pi/8)
  b.cyl(0,0,0,1.06,4.11,plaster,8)
  for j in range(8):
   c=b.at(0,0,0,1,pi/8+j*pi/4)
   c.box(.4,-.98,0,.074,.066,4.13,INK)
   for z in (.51,2.61):window(c,0,-.99,z,.43,.7,'5b7391')
  b.cyl(0,0,3.99,1.13,.14,INK,8);b.cone(0,0,4.13,1.28,.88,col,8)
 else:
  b=a.at(-1.04,-.66,0,1,pi/2)
  b.box(0,0,0,2.39,2.36,2.53,plaster)
  gable(b,2.77,2.61,2.53,1.36,col,plaster,0)
  gable(a.at(.12,-1.93,0,1,pi/2),1.02,1.72,1.91,.56,col,plaster,.02)
  for x,y,z in [(-1,-1.89,2.51),(-1.81,-1.9,.59),(-1.01,-1.9,.59),(.99,-1.46,.61),(1.83,-1.46,.61)]:
   window(a,x,y,z,.41,.71,'f9dc91')
  for x,y,z in [(-1,-1.98,3.73),(-2.19,-1.97,2.63),(.04,-1.96,2.53),(1.23,-1.55,2.31),(2.27,-1.58,2.34)]:
   for i in range(9):
    a.gem(x+.094*sin(i),y,z-i*.142,.121,'45633b' if i%3 else '75933c',.19)
  a.box(-2.27,-2.16,.12,.062,.067,.71,BARK);a.box(-2.27,-2.16,.81,.4,.25,.23,'ae543b')
  for j in range(9):
   x=1.75+.82*cos(2.8*j);y=-1.98+.38*sin(2.8*j)
   a.cyl(x,y,0,.058,.19,IV);a.cone(x,y,.19,.21,.19,RED if j%2 else 'f6b046')

def watchtower(a,steel):
 for j in range(4):
  b=a.at(0,0,0,1,j*pi/2)
  for i in range(6):
   def pt(j,s):
    r=1.45-.194*j if steel else .89-.04*j
    return r*s,-r,1.19*j
   b.rod(pt(i,1),pt(i+1,1),.086,INK if steel else WOOD)
   b.rod(pt(i,-1),pt(i,1),.065,INK if steel else WOOD)
   for s in [-1,1]:b.rod(pt(i,s),pt(i+1,-s),.048,'989695' if steel else BARK)
   if not steel and i:
    b.box(0,pt(i,1)[1]+.087,1.19*i,.99,.06,1.19,'713f2b')
    for m in range(5):b.box(.23*(m-2),pt(i,1)[1],1.19*i,.047,.07,1.19,'d59a66')
 if steel:
  a.box(0,0,3.6,2.31,2.31,.19,'79584a');a.disc(.13,-.91,5.16,.39,IV)
  for i in range(38):
   def vine(i):
    r=1.92-.035*i
    return r*cos(.28*i),r*sin(.28*i),.168*i
   a.rod(vine(i),vine(i+1),.124,'846045')
   if i%5==0:a.gem(*vine(i),.56,'47703c',.47)
 else:
  a.box(0,0,7.12,2.24,2.24,.13,BARK)
  for j in range(4):
   b=a.at(0,0,7.19,1,j*pi/2)
   b.box(.69,-.69,0,.11,.11,1.51,BARK)
   for i in range(9):b.box((i-4)*.18,-.69,0,.061,.067,.5,WOOD)
   b.box(0,-.69,.5,1.56,.09,.09,BARK)
  roof(a,2.15,2.15,8.61,.71,SLATE,.16);a.cone(0,0,10.56,.54,.19,IV,10)
 a.cyl(0,0,7.1,.057,1.94 if steel else 3.58,INK)

def kourin(a):
 a.box(-1.75,.54,0,1.79,2.45,2.73,'ffe5bd')
 gable(a.at(-1.75,.54,0,1,pi/2),2.71,2.05,2.71,.86,'584044',PLASTER,0)
 a.box(-1.75,.54,0,1.82,2.48,.77,'52363a')
 for i in range(5):
  for s in [-1,1]:a.rod((-2.58+i*.34,-.73,0),(-2.58+i*.34+.34*s,-.73,.73),.022,IV)
 a.box(-.21,.18,.0,1.61,1.8,1.55,WOOD)
 gable(a.at(-.21,.18,0),1.81,2.17,1.51,.52,'792e29')
 b=a.at(1.38,-.15,0)
 b.box(0,0,0,2.61,2.11,1.71,'d8905a')
 roof(b,3.15,2.7,1.66,.83,'aa392a',.29)
 window(b,0,-1.08,.14,.61,.81,'733934')
 for s in [-1,1]:window(b,s*.87,-1.1,.54,.27,.31,WA)
 GLYPHS.update({'香':'21 80/04 94/50 55/44 06/54 96/26 29 79 76 26/28 78','霖':'10 80/02 92 94/51 54/24 34/74 84/16 46/64 94/25 29/75 79/27 09/27 49/77 59/77 99','堂':'10 32/50 52/90 72/04 03 93 94/35 65 66 36 35/17 87/56 59/09 99'})
 plaque(b.at(0,-1.18,1.29,1.13),'香霖堂',1.64)
 b.stair(3,1,-1.58,.16)
 for i in range(15):
  a.box(-2.48+(i%5)*.294,-.72,1.14+.38*(i//5)+.18*sin(i),.234,.027,.32,[RED,IV,BLUE,GOLD][i%4],.05)
 for i in range(7):
  c=a.at(-2.45+.41*i,-1.18-.59*(i%2),0,1,.18*sin(i))
  c.box(0,0,0,.43,.32,.35,BARK);c.box(0,-.17,.056,.36,.043,.24,'82969a')
  c.rod((0,0,.35),(.19,0,.58),.014,INK)
 b.gem(.96,-1.61,.34,.31,BARK,.47);b.gem(.96,-1.72,.39,.24,IV)
 b.gem(.96,-1.61,.71,.27,BARK)
 for s in (-1,1):b.gem(.96+s*.124,-1.83,.72,.046,IV)
 b.cone(.96,-1.61,.91,.32,.12,'d8a650')
 b.box(1.32,-1.48,.0,.05,.06,1.36,INK);b.disc(1.32,-1.51,1.37,.21,RED);b.box(1.32,-1.59,1.34,.28,.025,.056,IV)

def stage(a):
 a.box(0,.56,0,3.42,1.81,2.39,'bd7844')
 a.box(0,-.84,.07,3.73,1.74,.55,'da9859')
 gable(a.at(0,.21,0,1,pi/2),3.01,4.31,2.54,1.83,'9a5535',BARK,.01)
 for s in (-1,1):
  a.rod((.41*s,.16,4.78),(-.31*s,.16,3.99),.079,WOOD)
  for i in range(6):a.box(s*(1.88+.194*i),-.51,0,.199,.29,1.7,[RED,INK,SEA][i%3])
  for i in range(4):a.disc(s*(.29+.49*i),-1.34,3.99-i*.43,.133,'ebfbfc')
 for i in range(18):a.box((i-8.5)*.2,-1.736,0,.201,.061,.58,[RED,INK,SEA][i%3])
 for i in range(7):
  x=.22*i-.77;z=1.33+.18*sin(i)
  a.rod((-.64,-.41,.62),(x,-.41,z),.059,WOOD)
  a.gem(x,-.43,z+.21,.33,'356842',.27)

def imperial(a,key):
 gold=key=='shinsen';c='deb23d' if gold else '355470';p='37616c' if gold else 'bd4031'
 if key=='villa':
  a.box(0,0,0,4.22,3.27,2.86,PLASTER)
  for h in [.83,1.81,2.83]:
   if h<2.8:a.box(0,0,h,4.69,3.69,.091,INK)
   for j in [-1,1]:
    a.box(j*2.05,0,h-.92,.1,3.36,.97,'faeacf')
    a.box(j*2.09,-1.64,0,.093,.112,2.89,INK)
   a.disc(1.04,-1.65,h-.43,.39,BARK);a.disc(1.04,-1.69,h-.43,.329,IV)
   a.box(0,-1.75,h,4.54,.09,.054,INK)
  roof(a,5.44,4.45,2.93,1.12,SLATE)
  a.box(-.77,-1.816,.0,1.36,.14,.95,WOOD)
  for x in [-1.37,-.77,-.17]:
   a.box(x,-1.911,0,.039,.054,.9,GOLD)
   lantern(a,x,-1.981,1.24,.58)
  for z in (.88,1.89):
   a.box(0,-1.81,z+.27,4.61,.061,.047,INK)
   for i in range(12):a.box((i-5.5)*.404,-1.81,z,.041,.041,.29,INK)
  return
 a.box(0,.68,0,3.57,2.09,1.98,p if gold else IV)
 for j in range(7):a.box((j-3)*.48,-.41,.18,.37,.09,1.31,'19384b' if gold else '7b4534')
 for j in range(7):
  a.box((j-3)*.48,-.467,.38,.25,.08,.62,'71433e')
  a.box((j-3)*.48,-.47,1.21,.32,.08,.16,'79ada9')
 for z in (1.46,2.28):
  a.box(0,.71,z-.29,2.87,1.64,.43,BARK)
  roof(a.at(0,.71,0),4.59-(z-1)*.44,2.81,z,.85,c,.48)
 for s in (-1,1):
  b=a.at(s*2.48,.41,.0)
  b.box(0,0,0,1.02,1.31,2.76,p)
  for h in [1.22,2.01,2.79]:roof(b,1.49,1.59,h,.52,c,.26)
  b.cone(0,0,3.29,.18,.58,INK)
  for i in range(5):
   x=s*(i*.36+.14)
   a.box(x,-.58,0,.092,.121,1.47,'a9472f' if gold else p)
   a.box(x,-.598,1.22,.143,.135,.112,GOLD)
  for z in [.29,1.33,2.12]:
   b.box(0,-.67,z,.87,.078,.13,'619b8d')
   b.box(0,-.701,z+.16,.61,.089,.36,'274756')
  for j in (1,2):lantern(a,s*.77*j,-.72,1.08,.67,'f29038')
 for i in range(7):a.box(0,-1.78+.17*i,0,3,.19,.051*(i+1),'c6c5c3')
 if not gold:
  a.box(0,-1.83,.0,5.27,.53,1.28,'f3e9dd')
  for x in [-1.44,0,1.44]:a.box(x,-2.12,.0,1.17 if not x else .66,.085,.97,BARK)
  roof(a.at(0,-1.8,0),5.49,1.33,1.3,.49,c,.21)
  for x in [-1,1]:a.at(2.06*x,-1.21,0,.82).pine(1.71,'285547')

def steam(a,x,y,z):
 for i in range(5):
  a.gem(x+.17*sin(2*i),y,z+.39*i,.2+.05*i,'e6d8ca' if i<3 else 'f8e6cd',.47)

def bath(a):
 for j in range(3):
  b=a.at((j-1)*1.71,1.03,0,1)
  h=[2.67,3.68,2.13][j]
  b.box(0,0,0,1.61,1.59,h,BARK)
  for i in range(int(h/.62)):
   for k in range(5):b.box(.27*(k-2),-.813,.23+.62*i,.191,.05,.29,'ffb43d' if (k+i)%6 else '9e5140')
  gable(b,1.77,1.78,h,.58,'34446c')
  if j!=1:b.cyl(0,.19,h,.19,.99,'605153');steam(b,0,.19,h+1.17)
 koi(a,0,-1.19,2.59,1.28,.035)
 for i,(x,y) in enumerate(circle(24,0)):a.gem(x*2.43,-1.18+y*1.21,.21,.36,'706264',.32+.15*sin(i))
 for x in [-1.53,1.28]:steam(a,x,-1.11,.48)

def palace(a):
 # The forecourt opens onto the three recessed arches. A second, narrower
 # gallery and a steep hipped dormer roof rise behind the parapet.
 ash,stone,light,slate='846177','bd8582','f4c690','403451'
 def pointed(b,x,y,z,w,h,c):
  b.box(x,y,z,w,.044,h,c)
  b.tri((x-w/2,y-.023,z+h),(x+w/2,y-.023,z+h),(x,y-.023,z+h+w*.54),c)
 def glass(b,x,z,w,h):
  pointed(b,x,-1.187,z,w+.075,h,light)
  pointed(b,x,-1.219,z+.019,w,h,'2c2542')
  for j in range(3):
   b.box(x,-1.246,z+.05+j*.285*h,w*.74,.02,.23*h,['406998','865d97','39a7a5'][j])
  b.box(x,-1.27,z,.022,.023,h+.03,light)
 def parapet(b,w,h):
  b.box(0,0,h-.071,w+.09,2.43,.1,light)
  b.box(0,0,h+.14,w+.07,2.4,.041,stone)
  for x in np.linspace(-w*.48,w*.48,max(5,round(w/.104))):
   b.box(x,-1.18,h,.038,.053,.145,ash)
 from estates import estate
 estate(a,'palace','e1b294')
 for i in range(-2,3):
  b=a.at(i*1.06,abs(i)*.14,0)
  h=[3.12,3.12,2.64][abs(i)]
  b.box(0,0,.022,1.065,2.32,h,stone)
  pointed(b,0,-1.177,.05,.905,.82,light)
  pointed(b,0,-1.216,.05,.799,.79,ash)
  for side in (-1,1):
   b.box(side*.104,-1.257,.043,.182,.052,.533,'382539')
   b.box(side*.49,-1.216,0,.068,.13,h,light)
  parapet(b,1.055,1.337)
  parapet(b,1.055,h)
  if i:
   for x in [-.303,0,.303] if abs(i)==2 else [-.19,.19]:
    glass(b,x,1.592,.169,.75 if abs(i)==2 else .97)
   if abs(i)==1:b.disc(0,-1.29,2.826,.121,slate)
  else:
   for r,y,c in [(.492,-1.255,light),(.452,-1.267,slate),(.418,-1.28,'875575')]:
    ring=[(r*x,y,2.29+r*z) for x,z in circle(8,pi/8)]
    for j,p in enumerate(ring):b.tri((0,y,2.29),ring[j-1],p,c)
   for j in range(16):
    t=j*pi/8
    b.quad(*[(r*cos(t+d),-1.293,2.29+r*sin(t+d)) for r,d in [(.26,0),(.32,.155),(.382,0),(.32,-.155)]],['efa862','83cdf0'][j%2])
   for side in (-1,1):
    for pts in [[(0,-.12),(.186,-.081),(.266,.074),(.184,.257)],[(0,-.12),(.184,.257),(.086,.014),(0,-.024)],[(0,.025),(.12,-.238),(0,-.188),(0,-.12)]]:
     b.quad(*[(side*x,-1.315,2.29+z) for x,z in pts],IV)
   b.disc(0,-1.327,2.35,.081,IV)
 a.roof(0,.26,3.17,3.21,2.31,.842,slate)
 a.box(0,-.594,3.18,.5,.62,.56,ash)
 a.tri((-.25,-.913,3.74),(.25,-.913,3.74),(0,-.913,3.967),light)
 glass(a.at(0,.31,0),0,3.236,.195,.426)
 a.cyl(0,.23,3.895,.041,.71,GOLD,6,.009)
 for i in range(5):a.box(0,-1.47-i*.18,-.26,1.58,.22,.38-i*.044,ash,top='eed1af')
 for side in [-1,1]:
  for j in range(3):a.at(side*(2.12+.17*j),-1.12-j*.59,0,.69).pine(1.59-j*.18,'383855')

def tech(a,shaft):
 if shaft:
  a.cyl(0,0,0,2.61,.33,'787d83',20,top='b2ae9e')
  a.cyl(0,0,.32,.81,5.63,'938f8c',14,.71)
  for i in range(7):a.cyl(0,0,.43+.91*i,.82-.013*i,.084,'554951',14)
  for x,y in circle(4,.17):a.rod((x*2.58,y*2.58,.31),(x*.74,y*.74,5.67),.034,INK)
  a.box(0,-1.08,.33,1.92,.82,.74,'c9c4ad');a.box(0,-1.09,1.08,2.08,.91,.093,'6f7475')
  for x in [-.66,0,.66]:a.box(x,-1.499,.43,.35,.054,.48,INK)
 else:
  a.box(0,0,0,4.3,2.02,3.72,'144953')
  for i in range(3):
   b=a.at((i-1)*1.31,-1.06,.17)
   b.box(0,0,.0,1.19,.067,2.46,'24646a')
   for j in range(6):
    b.box((j%2-.5)*.18,-.049,.13+j*.392,.92,.042,.058,'25ffee')
    b.box((j%2-.5)*.92,-.049,.13+j*.392,.062,.045,.39,'25ffee')
  for i in range(15):a.box(.26*(i-7),-1.04,2.86,.048,.092,.79,'4befe7')
  for s in [-1,1]:a.cyl(2.12*s,-1,0,.18,2.05,INK);a.box(0,s*1.69,.04,4.5,.26,.21,SEA)

def school(a):
 a.box(0,0,.0,4.6,3.53,.027,'dbb880')
 for j in range(2):
  b=a.at(0,1.68,0) if not j else a.at(2.08,-.42,0,.76,-pi/2)
  b.box(0,0,0,4.36,1.03,1.97,'f2ddb6')
  b.box(0,0,1.97,4.5,1.12,.12,'887c78')
  for i in range(3):
   for m in range(10):b.box(.414*(m-4.5),-.53,.22+.61*i,.316,.051,.34,'4b7382')
 for i in range(2):
  line=[(1.48*x-.24,.86*y-.26,.043) for x,y in circle(28,0)]
  for j in range(28):a.rod(line[j-1],line[j],.026,IV)
  a.box(0,-.28,.032,.039,1.69,.024,IV)
  b=a.at((i-.5)*2.01,-.31,.03)
  b.box(0,0,.39,.053,.65,.043,IV)
  for y in [-.32,.32]:b.box(0,y,0,.042,.043,.4,IV)
  a.box(0,-1.55-i*.14,.03,3.63,.037,.017,IV)
 for i in range(3):a.at(-2.28,i-.88,0,.59).trunk(1.72,'638a39')

def special(k,key):
 a=k.at(0,0,.035,1/3.52)
 if key in ['temple','zenko']:main_hall(a,key)
 elif key in ['shinsen','villa','watatsuki']:imperial(a,key)
 elif key in ['mari','alice']:cottage(a,key=='alice')
 elif key in ['signal','fire']:watchtower(a,key=='signal')
 elif key=='kourin':kourin(a)
 elif key=='stage':stage(a)
 elif key=='school2':school(a)
 elif key=='onsen':bath(a)
 elif key=='palace':palace(a)
 elif key=='reactor':tech(a,False)
 elif key=='ice':
  a.cyl(0,0,-.47,2.84,.52,'a8c5d6',18,top='efffff')
  for i in range(4):
   r=1.74*math.cos(i*.34);n=14-2*i
   for x,y in circle(n,pi/n*(i%2)):
    if y<-.88 and i<2:continue
    a.at(x*r,y*r,.04+.43*i,1,math.atan2(-x,y)).box(0,0,0,r*6.12/n,.53,.414,'c8ecfa',top='f1ffff')
  a.cyl(0,0,1.76,.92,.27,'dff5ff',10,.63)
  a.box(0,-1.6,.06,1.07,.29,.66,'2b536e');a.disc(0,-1.62,.72,.535,'2b536e')
  for h,r in [(.33,.39),(.91,.27)]:a.gem(1.91,-1.47,h,r,'f6ffff')
 elif key=='tengu':
  for i in range(3):
   b=a.at((1-i)*1.8,i*.94-.94,.91+i*.56,.74)
   for s in [-1,1]:
    b.box(s*1.03,0,-2.83,.12,.15,2.87,BARK)
    b.rod((s*1.03,0,0),(-s*1.03,0,-1.65),.051,WOOD)
   b.box(0,-.55,-.13,2.33,1.23,.13,WOOD)
   for s in [-1,1]:b.box(.92*s,-1.01,-2.41,.11,.11,2.46,BARK)
   wing(b,0,0,2.21,1.47,1.42,parapet=True)
   for j in range(6):b.box(-.13,-1.99+j*.18,-.94,.88,.21,.158*(j+1),'7a5344')
 elif key=='casino':
  wing(a,0,.31,4.77,2.24,1.39,'816e5c',BARK,'e3d0aa')
  a.box(0,-1,.07,4.62,.61,.23,WOOD)
  for i in range(8):a.gem(2.29*cos(i*.84),1.91*sin(i*.84),.15,.41,'978777',.38)
 elif key=='grave':
  a.box(0,0,.0,5.04,4.25,.056,'485057')
  for i in range(4):
   for j in range(4):
    b=a.at((i-1.5)*1.22,(j-1.5)*1.01,.053)
    b.box(0,0,0,.69,.59,.23,'676579');b.box(0,0,.23,.38,.33,.77,'575564',top='aba2a7')
  maple(a,-1.96,1.49,2.89,'eba5b1')
 else:return False
 land='afad66' if key in ['mari','alice','casino','tengu','signal','villa'] else 'd5b17b'
 if key=='ice':land='bde2ea'
 if key=='grave':land='484953'
 if key in ('reactor','palace','onsen'):land='70525a'
 if key in ('temple','villa','alice','zenko','mari','watatsuki','shinsen'):
  from estates import estate
  estate(a,dict(mari='alice',zenko='temple',shinsen='temple',watatsuki='villa').get(key,key),land)
 elif key!='palace':k.box(0,0,-.95,1.57,1.33,.988,'87614f',top=land)
 if key in ['temple','zenko','alice','casino','mari','kourin','shinsen','villa','watatsuki','palace']:
  for j in range(5):
   a.box(.057*sin(j),-2.17-.26*j,-.39-.081*j,1.24-.09*j,.29,.435+.061*j,'9e7654',top='cbb596')
 if key in ['alice','mari','kourin','villa','grave','tengu','temple','casino']:
  for j in [-1,1]:
   a.at(2.19*j,1.53,.0,.94).pine(2.45 if key!='casino' else 1.42,'385942')
   for i in range(4):
    a.gem((2.38-.14*sin(i))*j,-1.95+i*.31,.12,.291,'677631' if i%2 else '53743a',.45)
    if key in ['alice','mari']:a.gem((2.38-.14*sin(i))*j,-1.95+i*.31,.38,.094,'ffd578')
 if key=='kourin':
  for j in range(2):
   a.box(-1.63+j*.27,-2.21,0,.43,.39,.44,WOOD)
   a.box(-1.63+j*.27,-2.21,.45,.29,.24,.32,'91714b')
 return True
